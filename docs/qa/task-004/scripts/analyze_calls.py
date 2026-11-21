import glob, json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze_hands as A

def has_draw(hole, board):
    allc = hole + board
    suits = collections.Counter(c[1] for c in allc)
    if any(n == 4 and any(c[1] == s for c in hole) for s, n in suits.items()):
        return True
    vals = {A.RANKS.index(c[0]) + 2 for c in allc} if hasattr(A, "RANKS") else {"23456789TJQKA".index(c[0]) + 2 for c in allc}
    hv = {"23456789TJQKA".index(c[0]) + 2 for c in hole}
    if 14 in vals: vals.add(1)
    if 14 in hv: hv.add(1)
    for lo in range(1, 11):
        w = set(range(lo, lo + 5))
        if len(vals & w) >= 4 and (hv & w):
            return True
    return False

def bucket(hole, board):
    s = A.STRENGTH(hole, board)
    if s == 0: return "no pair + draw" if has_draw(hole, board) else "no pair, no draw"
    return {1: "weak pair", 2: "top pair/overpair", 3: "two pair", 4: "trips+/str/flush"}[s]

out = {}
for opp in ("overfolder", "trapper"):
    for block in ("dev", "hold"):
        t = collections.defaultdict(lambda: [0, 0, 0, 0, 0])   # n, hero_later_folded, won, lost, net
        bleed = [0, 0]
        for d in sorted(glob.glob(f"results/{block}_*_{opp}")):
            for path in sorted(glob.glob(d + "/logs/*.jsonl")):
                hands, me = A.parse(path)
                if not me: continue
                order = next(iter(hands.values()))["start"]["order"]
                hero = next(n for n in order if n.startswith("uo_monte"))
                o = next(n for n in order if n != hero)
                for hn, h in hands.items():
                    if not h["end"]: continue
                    delta = h["end"]["deltas"][hero]; hole = h["start"]["hole"][hero]
                    for i, dd in enumerate(h["dec"]):
                        if dd["bot"] != hero or dd["street"] not in ("flop", "turn"): continue
                        st = dd["state"]; a, amt = A.act(dd)
                        if a != "call" or st["amount_owed"] <= 0: continue
                        b = bucket(hole, st["community_cards"])
                        later_fold = any(x["bot"] == hero and A.act(x)[0] == "fold" for x in h["dec"][i + 1:])
                        r = t[(dd["street"], b)]
                        r[0] += 1; r[1] += later_fold; r[2] += delta > 0; r[3] += delta < 0; r[4] += delta
                        if later_fold: bleed[0] += 1; bleed[1] += amt
        out[f"{block}_{opp}"] = (dict(t), bleed)
for k, (t, bleed) in out.items():
    print("==", k, f"| calls later folded: {bleed[0]} costing {bleed[1]} chips in the calls themselves")
    for (s, b), r in sorted(t.items()):
        if r[0] >= 8: print(f"  {s:5s} {b:20s} calls {r[0]:4d} folded-later {r[1]:4d} won {r[2]:4d} lost {r[3]:4d} hand-net {r[4]:+8d}")
