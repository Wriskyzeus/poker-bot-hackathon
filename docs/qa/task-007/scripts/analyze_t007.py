"""TASK-007: extra weakness hunt vs rangebot (and the TASK-006 bots on fresh seeds). Hero = uo_monte_v34. Offline labels only."""
import glob, json, os, collections, sys
R = "/tmp/t007/results"
def runs(setting="standard", opps=None):
    for d in sorted(glob.glob(R + "/*_%s_*/" % setting)):
        block, st, opp = os.path.basename(d.rstrip("/")).split("_", 2)
        if opps and opp not in opps: continue
        for f in sorted(glob.glob(d + "logs/*.jsonl")): yield block, opp, f
def mdf(open_x, ante):
    pb = 2*ante + 1.5; add = open_x - 0.5; return pb/(pb+add)
bb_vs_open = collections.defaultdict(collections.Counter); limp = collections.Counter(); cr = collections.Counter(); sb_vs_3b = collections.defaultdict(collections.Counter)
river_size = collections.defaultdict(collections.Counter); first_in = collections.Counter(); net_by = collections.defaultdict(lambda:[0.0,0])
for block, opp, f in runs(opps=["rangebot"]):
    hands = collections.defaultdict(list); start = {}; end = {}
    for l in open(f):
        r = json.loads(l)
        if r["type"] == "hand_start": start[r["hand"]] = r
        elif r["type"] == "decision": hands[r["hand"]].append(r)
        elif r["type"] == "hand_end": end[r["hand"]] = r
    for hn, ds in hands.items():
        st = start[hn]; hero = [b for b in st["hole"] if b.startswith("uo_monte_v34")][0]; bbv = st["blinds"]["bb"]
        for i, x in enumerate(ds):
            if x["bot"] != hero: continue
            s = x["state"]; a = x["applied"]["action"]
            nr = sum(1 for e in s["action_log"] if e["street"] == "preflop" and e["action"] in ("raise", "all_in"))
            if x["street"] == "preflop":
                is_sb = s["seat_to_act"] == s["sb_seat"]
                if not is_sb and nr == 1 and s["current_bet"] > bbv:
                    size = s["current_bet"] / bbv; k = "2.0x" if size < 2.2 else "2.5x" if size < 2.8 else "3.0x+"
                    bb_vs_open[(k, "ante" if st["blinds"]["ante"] else "noante")][a] += 1
                if not is_sb and nr == 0 and s["current_bet"] == bbv and not s["can_check"]: pass
                if not is_sb and nr == 0 and s["can_check"]: limp["BB option after limp: " + a] += 1
                if is_sb and nr == 2: 
                    sb_vs_3b[round(s["current_bet"] / max(1, [e for e in s["action_log"] if e["action"] in ("raise",)][0]["amount"]), 1)][a] += 1
            if x["street"] == "river" and s["amount_owed"] > 0:
                frac = s["amount_owed"] / max(1, s["pot"] - s["amount_owed"]); k = "<=0.45" if frac <= .45 else "0.45-0.9" if frac <= .9 else ">0.9"
                river_size[k][a] += 1
            # V3.4 bet then opponent raised (check-raise or raise) -> response
            if a in ("raise",) and x["street"] != "preflop" and i + 2 < len(ds) + 0:
                nxt = [y for y in ds[i+1:] if y["street"] == x["street"]]
                if len(nxt) >= 2 and nxt[0]["bot"] != hero and nxt[0]["applied"]["action"] in ("raise", "all_in") and nxt[1]["bot"] == hero:
                    cr[(x["street"], nxt[1]["applied"]["action"])] += 1
print("V3.4 in BB vs rangebot opens (rangebot mixes 2.0x/2.5x/3.0x): action counts + defend%, vs exact MDF")
for k, c in sorted(bb_vs_open.items()):
    n = sum(c.values()); d = (c["call"] + c["raise"] + c["all_in"]) / n; x = {"2.0x": 2.0, "2.5x": 2.5, "3.0x+": 3.0}[k[0]]
    print("  %-5s %-7s n=%4d fold %.0f%% defend %.0f%% | exact MDF %.0f%%" % (k[0], k[1], n, 100*c["fold"]/n, 100*d, 100*mdf(x, 0.1 if k[1]=="ante" else 0)))
print("BB option after rangebot limp:", {k: v for k, v in limp.items()})
print("V3.4 faces a raise after its own post-flop bet (street, response):", dict(cr))
print("V3.4 facing river bets by size:", {k: dict(v) for k, v in river_size.items()})
print("V3.4 SB facing re-raise (ratio of 3-bet to open): ", {k: dict(v) for k, v in sorted(sb_vs_3b.items())})
