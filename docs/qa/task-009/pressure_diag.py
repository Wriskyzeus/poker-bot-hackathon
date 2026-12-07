"""TASK-009 Phase A: where does committed V3.4 lose chips to `pressure`? Existing standard-blind logs only (TASK-006/007/gate).
Everything here is OBSERVED public behaviour and realised chips unless a line says otherwise. No hidden cards are used."""
import glob, json, os, collections, sys
OPP = sys.argv[1] if len(sys.argv) > 1 else "pressure"
files = []
for pat in ("/tmp/t006/results/*_standard_%s/logs/*.jsonl", "/tmp/t007/results/*_standard_%s/logs/*.jsonl", "/tmp/gate/results/standard_%s/logs/*.jsonl"):
    files += sorted(glob.glob(pat % OPP))
A = {"raise": "R", "all_in": "J", "call": "C", "fold": "F", "check": "X"}
def sb_bucket(e): return "<=15bb" if e <= 15 else "15-30bb" if e <= 30 else "30-60bb" if e <= 60 else ">60bb"
line = collections.defaultdict(lambda: [0, 0.0, 0.0]); bystack = collections.defaultdict(lambda: [0, 0.0, 0.0])
f3 = collections.Counter(); f4 = collections.Counter(); opp3 = collections.Counter(); h_vs3 = collections.defaultdict(collections.Counter)
h3_res = collections.defaultdict(lambda: [0, 0.0]); probe = collections.defaultdict(collections.Counter); cbet = collections.Counter()
open_by_size = collections.defaultdict(collections.Counter); hero_open = collections.defaultdict(collections.Counter); examples = collections.defaultdict(list)
nhands = 0; tot_bb = 0.0; tot_chips = 0
for f in files:
    st = {}; hands = collections.defaultdict(list); en = {}
    for l in open(f):
        r = json.loads(l)
        if r["type"] == "hand_start": st[r["hand"]] = r
        elif r["type"] == "decision": hands[r["hand"]].append(r)
        elif r["type"] == "hand_end": en[r["hand"]] = r
    for hn, h in st.items():
        if hn not in en: continue
        hero = [b for b in h["hole"] if b.startswith("uo_monte")][0]
        bb = h["blinds"]["bb"]; chips = en[hn]["deltas"][hero]; net = chips / bb
        eff = min(h["stacks"].values()) / bb; pos = "SB" if h["seats"][hero] == h["sb"] else "BB"
        nhands += 1; tot_bb += net; tot_chips += chips
        ds = hands.get(hn, []); pre = [d for d in ds if d["street"] == "preflop"]
        toks = " ".join(("H" if d["bot"] == hero else "O") + A[d["applied"]["action"]] for d in pre) or "(blinds all-in)"
        saw_flop = any(d["street"] != "preflop" for d in ds)
        key = (pos, toks + (" ->flop" if saw_flop else ""))
        for k in (key, (pos, "ALL")):
            line[k][0] += 1; line[k][1] += net; line[k][2] += chips
        b = bystack[(pos, sb_bucket(eff))]; b[0] += 1; b[1] += net; b[2] += chips
        # --- preflop frequencies (non all-in, eff >= 20bb)
        if eff >= 20 and pre:
            seq = [("H" if d["bot"] == hero else "O", d["applied"]["action"], d) for d in pre]
            if pos == "SB" and seq[0][0] == "H":
                hero_open[sb_bucket(eff)][seq[0][1]] += 1
                if seq[0][1] == "raise" and len(seq) > 1:
                    opp3[seq[1][1]] += 1                                     # pressure's reply to hero's open
                    if seq[1][1] == "raise" and len(seq) > 2:
                        ratio = round(seq[1][2]["reply"].get("amount", 0) / max(1, seq[0][2]["reply"].get("amount", 1)), 1)
                        h_vs3[ratio][seq[2][1]] += 1
                        r3 = h3_res[("hero " + seq[2][1] + " vs 3bet")]; r3[0] += 1; r3[1] += net
                        if seq[2][1] in ("raise", "all_in") and len(seq) > 3: f4[seq[3][1]] += 1
            if pos == "BB" and seq[0][0] == "O" and seq[0][1] == "raise" and len(seq) > 1:
                size = round(seq[0][2]["reply"].get("amount", 0) / bb, 1)
                open_by_size[size][seq[1][1]] += 1
                r3 = h3_res[("hero %s vs open" % seq[1][1])]; r3[0] += 1; r3[1] += net
                if seq[1][1] == "raise":
                    if len(seq) > 2:
                        f3[seq[2][1]] += 1                                   # pressure's reply to hero's 3-bet
                        if len(examples["3bet"]) < 3: examples["3bet"].append((os.path.basename(f), hn, round(eff), toks, round(net, 1)))
        # --- postflop: pressure c-bets and gives up; what does hero do when checked to?
        post = [d for d in ds if d["street"] != "preflop"]
        for i, d in enumerate(post):
            s = d["state"]
            if d["bot"] != hero:
                if s["amount_owed"] == 0: cbet[(d["street"], "bet" if d["applied"]["action"] in ("raise", "all_in") else "check")] += 1
                continue
            if s["amount_owed"] == 0:
                opp_checked = any(e["street"] == d["street"] and e["seat"] != s["seat_to_act"] and e["action"] == "check" for e in s["action_log"])
                k = (d["street"], "after opp check" if opp_checked else "hero first to act")
                a = d["applied"]["action"]
                if a in ("raise", "all_in"):
                    nxt = post[i + 1] if i + 1 < len(post) else None
                    if nxt is not None and nxt["bot"] != hero and nxt["street"] == d["street"]:
                        probe[k]["bet_opp_" + ("fold" if nxt["applied"]["action"] == "fold" else "continue")] += 1
                    else: probe[k]["bet_other"] += 1
                else: probe[k]["check"] += 1
print("=== V3.4 vs %s, standard blinds, %d matches, %d hands. Hero total %+.0f bb = %+.3f bb/hand (chips %+d)" % (OPP, len(files), nhands, tot_bb, tot_bb / nhands, tot_chips))
print("\n-- by position and effective stack at hand start (n, bb/hand, total bb, total chips)")
for k in sorted(bystack): v = bystack[k]; print("  %-3s %-8s n=%5d  %+6.3f bb/hand  %+8.0f bb  %+9d chips" % (k[0], k[1], v[0], v[1] / v[0], v[1], v[2]))
print("\n-- preflop lines with the largest total impact (H=hero V3.4, O=opponent; R raise, J all-in, C call, F fold, X check)")
rows = sorted(((k, v) for k, v in line.items()), key=lambda kv: kv[1][1])
for k, v in rows[:9] + rows[-7:]: print("  %-3s %-34s n=%5d  %+7.2f bb/hand  %+8.0f bb" % (k[0], k[1], v[0], v[1] / v[0], v[1]))
if OPP == "pressure" or True:
    n = sum(opp3.values()); print("\n-- opponent's reply to hero's SB open (eff>=20bb): n=%d  %s" % (n, {k: "%d (%.0f%%)" % (v, 100 * v / n) for k, v in opp3.items()}))
    for r, c in sorted(h_vs3.items()):
        m = sum(c.values())
        if m >= 30: print("   hero facing 3-bet of %.1fx its open: n=%d %s" % (r, m, {k: "%.0f%%" % (100 * v / m) for k, v in c.items()}))
    n = sum(f4.values()); print("   opponent's reply to hero's 4-bet/jam: n=%d %s" % (n, dict(f4)))
    print("-- hero in BB facing an open (eff>=20bb), by open size")
    for sz, c in sorted(open_by_size.items()):
        m = sum(c.values())
        if m >= 40: print("   open %.1fx: n=%d fold %.0f%% call %.0f%% 3-bet %.0f%% jam %.0f%%" % (sz, m, 100 * c["fold"] / m, 100 * c["call"] / m, 100 * c["raise"] / m, 100 * c["all_in"] / m))
    n = sum(f3.values()); print("   opponent's reply to hero's (non-all-in) 3-bet: n=%d %s" % (n, {k: "%d (%.0f%%)" % (v, 100 * v / max(1, n)) for k, v in f3.items()}))
    print("-- realised whole-hand result by hero's preflop choice (NOT a like-for-like EV comparison: different hands)")
    for k, v in sorted(h3_res.items()): print("   %-26s n=%5d  %+6.2f bb/hand" % (k, v[0], v[1] / v[0]))
    print("-- hero SB first action by stack:", {k: dict(v) for k, v in hero_open.items()})
    print("-- opponent postflop when able to bet first/after check:", dict(cbet))
    print("-- hero postflop with no bet to face (check vs bet; and what the opponent did facing the bet)")
    for k in sorted(probe):
        c = probe[k]; n = sum(c.values()); bets = n - c["check"]; fo = c["bet_opp_fold"]; co = c["bet_opp_continue"]
        print("   %-6s %-18s n=%5d hero bets %4.1f%%  | opp folds to those bets %s" % (k[0], k[1], n, 100 * bets / n, "%.0f%% (%d/%d)" % (100 * fo / max(1, fo + co), fo, fo + co)))
    print("examples 3bet:", examples["3bet"])
