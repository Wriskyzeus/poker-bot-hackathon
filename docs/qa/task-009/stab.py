"""Missed 'bet when checked to' value vs an opponent. Uses only public actions + realised chips. Counterfactual = (pot won if the
bet gets a fold at the OBSERVED fold rate) minus what hero actually realised from that decision point by checking. First spot per hand only."""
import glob, json, collections, sys, random
rnd = random.Random(5)
for OPP in sys.argv[1:]:
    files = []
    for pat in ("/tmp/t006/results/*_standard_%s/logs/*.jsonl", "/tmp/t007/results/*_standard_%s/logs/*.jsonl", "/tmp/gate/results/standard_%s/logs/*.jsonl"):
        files += sorted(glob.glob(pat % OPP))
    obs = collections.Counter(); rows = []; sizes = []
    for f in files:
        st = {}; hands = collections.defaultdict(list); en = {}
        for l in open(f):
            r = json.loads(l)
            if r["type"] == "hand_start": st[r["hand"]] = r
            elif r["type"] == "decision": hands[r["hand"]].append(r)
            elif r["type"] == "hand_end": en[r["hand"]] = r
        for hn, ds in hands.items():
            if hn not in en: continue
            h = st[hn]; hero = [b for b in h["hole"] if b.startswith("uo_monte")][0]; bb = h["blinds"]["bb"]
            final = h["stacks"][hero] + en[hn]["deltas"][hero]; done = False
            post = [d for d in ds if d["street"] != "preflop"]
            for i, d in enumerate(post):
                s = d["state"]
                if d["bot"] != hero or s["amount_owed"] != 0: continue
                if not any(e["street"] == d["street"] and e["seat"] != s["seat_to_act"] and e["action"] == "check" for e in s["action_log"]): continue
                a = d["applied"]["action"]
                if a in ("raise", "all_in"):
                    nxt = post[i + 1] if i + 1 < len(post) else None
                    if nxt is not None and nxt["bot"] != hero and nxt["street"] == d["street"]:
                        obs["fold" if nxt["applied"]["action"] == "fold" else "continue"] += 1
                        sizes.append((d["reply"].get("amount", 0) - s["your_bet_this_street"]) / max(1, s["pot"]))
                elif not done:
                    done = True
                    rows.append((s["pot"] / bb, (final - s["your_stack"]) / bb, d["street"], f))
    fr = obs["fold"] / max(1, obs["fold"] + obs["continue"])
    n = len(rows); pot = sum(r[0] for r in rows) / max(1, n); real = sum(r[1] for r in rows) / max(1, n)
    # conservative counterfactual: bet half pot; fold -> +pot; continue -> assume the whole bet is lost (worst case)
    gains = [fr * r[0] - (1 - fr) * 0.5 * r[0] - r[1] for r in rows]
    by = collections.defaultdict(list)
    for g, r in zip(gains, rows): by[r[3]].append(g)
    keys = list(by); bs = sorted(sum(sum(by[rnd.choice(keys)]) for _ in keys) for _ in range(500))
    hands_total = sum(1 for f in files for l in open(f) if '"hand_start"' in l)
    print("%-12s hero bets after opp check: n=%4d, opp folded %5.1f%% (median bet %.2f pot) | hero CHECKED back in %5d hands (first spot/hand): avg pot %.1f bb, hero realised %+.2f bb from there | est. gain if bet instead (worst-case when called): %+.2f bb/spot, total %+.0f bb [95%% CI %+.0f, %+.0f] = %+.3f bb per hand played" % (
        OPP, obs["fold"] + obs["continue"], 100 * fr, sorted(sizes)[len(sizes) // 2] if sizes else 0, n, pot, real, sum(gains) / max(1, n), sum(gains), bs[12], bs[487], sum(gains) / hands_total))
