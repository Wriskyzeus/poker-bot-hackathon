"""Were V3.4's flop calls priced correctly? Equity of V3.4's hand vs the bettor's ACTUAL hand (offline hindsight label, exact enough with MC runouts)
compared with the pot-odds price. Assumes 100% equity realisation (checks down), so it OVERSTATES call value when V3.4 later folds."""
import glob, json, os, random, collections, eval7
rnd = random.Random(7)
def eq(h, v, board, n=200):
    used = set(h + v + board)
    deck = [eval7.Card(r + s) for r in "23456789TJQKA" for s in "cdhs" if r + s not in used]
    hh = [eval7.Card(c) for c in h]; vv = [eval7.Card(c) for c in v]; bd = [eval7.Card(c) for c in board]
    w = 0.0
    for _ in range(n):
        rest = rnd.sample(deck, 5 - len(bd))
        a = eval7.evaluate(hh + bd + rest); b = eval7.evaluate(vv + bd + rest)
        w += 1.0 if a > b else 0.5 if a == b else 0.0
    return w / n
agg = collections.defaultdict(lambda: [0, 0.0, 0.0, 0.0, 0])   # key -> n, eq, req, ev_bb, later_fold
for d in sorted(glob.glob("/tmp/t006/results/*_standard_*/")):
    opp = os.path.basename(d.rstrip("/")).split("_", 2)[2]
    for f in sorted(glob.glob(d + "logs/*.jsonl")):
        hole = {}; 
        decs = collections.defaultdict(list)
        for l in open(f):
            r = json.loads(l)
            if r["type"] == "hand_start": hole[r["hand"]] = (r["hole"], r["blinds"]["bb"])
            elif r["type"] == "decision": decs[r["hand"]].append(r)
        for hn, ds in decs.items():
            hs, bbv = hole[hn]
            hero = [b for b in hs if b.startswith("uo_monte_v34")][0]; vil = [b for b in hs if b != hero][0]
            hero_ds = [x for x in ds if x["bot"] == hero]
            for x in hero_ds:
                s = x["state"]
                if x["street"] == "flop" and s["amount_owed"] > 0 and x["applied"]["action"] == "call":
                    P, O = s["pot"], s["amount_owed"]
                    e = eq(hs[hero], hs[vil], s["community_cards"], 120)
                    req = O / (P + O)
                    later = any(y["street"] in ("turn", "river") and y["applied"]["action"] == "fold" for y in hero_ds)
                    ev = (e * (P + O) - O) / bbv
                    for k in (opp, "ALL", "ALL|later_fold" if later else "ALL|no_later_fold"):
                        a = agg[k]; a[0] += 1; a[1] += e; a[2] += req; a[3] += ev; a[4] += later
print("%-22s %5s %8s %8s %14s %10s" % ("opp", "calls", "equity", "price", "EV(call) bb", "laterfold"))
res = {}
for k, a in sorted(agg.items()):
    print("%-22s %5d %7.1f%% %7.1f%% %14.2f %9.0f%%" % (k, a[0], 100*a[1]/a[0], 100*a[2]/a[0], a[3]/a[0], 100*a[4]/a[0]))
    res[k] = dict(n=a[0], equity=a[1]/a[0], price=a[2]/a[0], ev_bb=a[3]/a[0], later_fold=a[4]/a[0])
json.dump(res, open("/tmp/t007/flopcall_equity.json", "w"), indent=1)
