"""Realised EV of each V3.4 flop CALL decision = final stack - stack just before the call (all later play by both bots included; folding instead = 0 from that point)."""
import glob, json, os, collections, random
agg = collections.defaultdict(list)
for d in sorted(glob.glob("/tmp/t006/results/*_standard_*/")):
    opp = os.path.basename(d.rstrip("/")).split("_", 2)[2]
    for f in sorted(glob.glob(d + "logs/*.jsonl")):
        start = {}; ds = collections.defaultdict(list); end = {}
        for l in open(f):
            r = json.loads(l)
            if r["type"] == "hand_start": start[r["hand"]] = (r["stacks"], r["blinds"]["bb"])
            elif r["type"] == "decision": ds[r["hand"]].append(r)
            elif r["type"] == "hand_end": end[r["hand"]] = r["deltas"]
        for hn in end:
            stacks, bbv = start[hn]
            hero = [b for b in stacks if b.startswith("uo_monte_v34")][0]
            final = stacks[hero] + end[hn][hero]
            for x in ds[hn]:
                if x["bot"] == hero and x["street"] == "flop" and x["state"]["amount_owed"] > 0 and x["applied"]["action"] == "call":
                    ev = (final - x["state"]["your_stack"]) / bbv
                    agg[opp].append(ev); agg["ALL"].append(ev)
                    later = any(y["bot"] == hero and y["street"] in ("turn", "river") and y["applied"]["action"] == "fold" for y in ds[hn])
                    agg["ALL|later_fold" if later else "ALL|no_later_fold"].append(ev)
rnd = random.Random(1)
print("%-20s %5s %9s %20s" % ("group", "n", "mean bb", "95% bootstrap CI"))
for k, v in sorted(agg.items()):
    m = sum(v) / len(v); bs = sorted(sum(rnd.choice(v) for _ in v) / len(v) for _ in range(400))
    print("%-20s %5d %9.2f   [%.2f, %.2f]" % (k, len(v), m, bs[10], bs[389]))
