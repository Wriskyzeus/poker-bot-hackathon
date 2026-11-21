"""TASK-010: controlled replay. For EVERY spot in existing logs where the opponent checked to V3.4 postflop (not only the spots
where V3.4 chose to bet), ask the opponent's own decide() what it does against a bet of several sizes. This removes the selection
effect of V3.4 betting mostly strong hands. Offline QA only: it runs the practice opponent's code on its own state."""
import glob, json, collections, importlib.util, sys, eval7
REPO = "/home/claude/review/repo"
def load(name, tag):
    path = "%s/benchmarks/opponents/%s/bot.py" % (REPO, name)
    spec = importlib.util.spec_from_file_location("opp_%s_%s" % (name, tag), path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def texture(board):
    suits = collections.Counter(c[1] for c in board); vals = sorted("23456789TJQKA".index(c[0]) for c in board)
    paired = len(set(vals)) < len(vals); mono = max(suits.values()) >= 3; conn = sum(1 for a, b in zip(vals, vals[1:]) if 0 < b - a <= 2) >= 2
    return "paired" if paired else "3+suited" if mono else "connected" if conn else "dry"
def hero_class(hole, board):
    ht = eval7.handtype(eval7.evaluate([eval7.Card(c) for c in hole + board]))
    return "no pair" if ht == "High Card" else "one pair" if ht == "Pair" else "two pair+"
SIZES = (0.33, 0.5, 0.75, 1.0)
out = {}
for OPP in sys.argv[1:]:
    files = []
    for pat in ("/tmp/t006/results/*_standard_%s/logs/*.jsonl", "/tmp/t007/results/*_standard_%s/logs/*.jsonl", "/tmp/gate/results/standard_%s/logs/*.jsonl"):
        files += sorted(glob.glob(pat % OPP))
    mod = load(OPP, "r")
    T = collections.defaultdict(collections.Counter); observed = collections.Counter(); nspots = 0; hero_bet_mix = collections.Counter(); all_mix = collections.Counter()
    for f in files:
        st = {}
        for l in open(f):
            r = json.loads(l)
            if r["type"] == "hand_start": st[r["hand"]] = r; continue
            if r["type"] != "decision" or not r["bot"].startswith("uo_monte") or r["street"] == "preflop": continue
            s = r["state"]
            if s["amount_owed"] != 0: continue
            me = s["seat_to_act"]
            if not any(e["street"] == s["street"] and e["seat"] != me and e["action"] == "check" for e in s["action_log"]): continue
            h = st[r["hand"]]; hero = r["bot"]; vil = [b for b in h["hole"] if b != hero][0]
            o = [p for p in s["players"] if p["seat"] != me][0]; bb = s["blinds"]["bb"]
            if o["stack"] <= 0 or s["your_stack"] <= 0: continue
            nspots += 1
            eff = min(s["your_stack"], o["stack"]) / bb
            hc = hero_class(h["hole"][hero], s["community_cards"]); all_mix[hc] += 1
            did_bet = r["applied"]["action"] in ("raise", "all_in")
            if did_bet: hero_bet_mix[hc] += 1
            for frac in SIZES:
                b = max(bb, int(s["pot"] * frac)); b = min(b, s["your_stack"], o["stack"])
                ns = {"type": "action_request", "hand_id": s["hand_id"], "street": s["street"], "seat_to_act": o["seat"], "your_bot_id": vil,
                      "pot": s["pot"] + b, "community_cards": s["community_cards"], "current_bet": b, "min_raise_to": 2 * b, "amount_owed": b,
                      "can_check": False, "your_cards": h["hole"][vil], "your_stack": o["stack"], "your_bet_this_street": 0,
                      "players": [dict(p, stack=p["stack"] - b, bet_this_street=b, hole_cards=None) if p["seat"] == me else dict(p, hole_cards=None) for p in s["players"]],
                      "action_log": s["action_log"] + [{"seat": me, "bot_id": hero, "action": "raise", "amount": b, "street": s["street"]}],
                      "hand_num": s["hand_num"], "blinds": s["blinds"], "button_seat": s["button_seat"], "sb_seat": s["sb_seat"], "bb_seat": s["bb_seat"], "match_action_log": []}
                a = mod.decide(ns)["action"]; a = "fold" if a == "fold" else "call" if a == "call" else "raise"
                for key in (("size", frac), ("street@0.5", s["street"]) if frac == 0.5 else None, ("texture@0.5", texture(s["community_cards"])) if frac == 0.5 else None,
                            ("stack@0.5", "<=20bb" if eff <= 20 else "20-50bb" if eff <= 50 else ">50bb") if frac == 0.5 else None,
                            ("V3.4 hand@0.5", hc) if frac == 0.5 else None, ("V3.4 actually bet@0.5", "yes" if did_bet else "no (checked back)") if frac == 0.5 else None):
                    if key: T[key][a] += 1
    print("\n=== %s: %d checked-to spots replayed (all of them, V3.4's hand irrelevant to the opponent)" % (OPP, nspots))
    print("    V3.4 hand mix in ALL spots: %s | in spots where V3.4 actually bet: %s" % (
        {k: "%.0f%%" % (100 * v / max(1, sum(all_mix.values()))) for k, v in sorted(all_mix.items())}, {k: "%.0f%%" % (100 * v / max(1, sum(hero_bet_mix.values()))) for k, v in sorted(hero_bet_mix.items())}))
    res = {}
    for k in sorted(T, key=lambda x: (x[0], str(x[1]))):
        c = T[k]; n = sum(c.values())
        print("    %-22s %-18s n=%5d  fold %5.1f%%  call %5.1f%%  raise %5.1f%%" % (k[0], k[1], n, 100 * c["fold"] / n, 100 * c["call"] / n, 100 * c["raise"] / n))
        res["%s|%s" % k] = dict(n=n, fold=c["fold"] / n, call=c["call"] / n, raise_=c["raise"] / n)
    out[OPP] = res
json.dump(out, open("/tmp/t010/replay_probe.json", "w"), indent=1)
