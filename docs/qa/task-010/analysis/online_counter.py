"""TASK-010: can a bot count check->bet->fold from the PUBLIC match_action_log alone? Reference counter (QA code, not strategy)
validated against full-log ground truth. match_action_log is rebuilt from the JSONL exactly as pokercore/table.py builds it:
posts, every applied action (folds included), and 'show' entries; the bot sees only the last 200 entries."""
import glob, json, collections, sys
WINDOW = 200
POSTS = ("ante", "small_blind", "big_blind")
def scan_hand(entries, hero_seat, c):
    """entries: one completed hand's public entries in order."""
    acts = [e for e in entries if e["action"] not in POSTS and e["action"] != "show"]
    for i, e in enumerate(acts):
        if e["street"] == "preflop" or e["seat"] == hero_seat or e["action"] != "check": continue
        nxt = acts[i + 1] if i + 1 < len(acts) else None
        if nxt is None or nxt["seat"] != hero_seat or nxt["street"] != e["street"]: continue
        c["opportunity"] += 1
        if nxt["action"] in ("raise", "all_in"):
            c["stab"] += 1
            rep = acts[i + 2] if i + 2 < len(acts) else None
            if rep is not None and rep["seat"] != hero_seat and rep["street"] == e["street"]:
                c["reply_" + ("fold" if rep["action"] == "fold" else "call" if rep["action"] == "call" else "raise")] += 1
            else: c["reply_unknown"] += 1
class Counter:
    def __init__(self): self.done = -1; self.c = collections.Counter(); self.skipped = 0
    def update(self, window, current_hand, hero_seat):
        by = collections.OrderedDict()
        for e in window: by.setdefault(e["hand_num"], []).append(e)
        for h, entries in by.items():
            if h <= self.done or h >= current_hand: continue
            if entries[0]["action"] not in POSTS: self.skipped += 1            # hand cut by the 200-entry window: do not guess
            else: scan_hand(entries, hero_seat, self.c)
            self.done = h
tot_on = collections.Counter(); tot_truth = collections.Counter(); skipped = 0; per_hand = []; win_hands = []; nm = 0
for OPP in sys.argv[1:]:
    for f in sorted(glob.glob("/tmp/t007/results/*_standard_%s/logs/*.jsonl" % OPP))[:40]:
        nm += 1; log = []; cnt = Counter(); hero_seat = None; last_hand = -1; full = collections.OrderedDict()
        for l in open(f):
            r = json.loads(l); t = r["type"]
            if t == "post": log.append({"hand_num": r["hand"], "seat": r["seat"], "action": {"sb": "small_blind", "bb": "big_blind"}.get(r["kind"], r["kind"]), "street": "preflop"})
            elif t == "decision":
                if r["bot"].startswith("uo_monte"):
                    hero_seat = r["seat"]; w = log[-WINDOW:]; cnt.update(w, r["hand"], hero_seat)
                    win_hands.append(len(set(e["hand_num"] for e in w)))
                log.append({"hand_num": r["hand"], "seat": r["seat"], "action": r["applied"]["action"], "street": r["street"]})
            elif t == "showdown":
                for b in r["reveal"]: log.append({"hand_num": r["hand"], "seat": None, "action": "show", "street": "showdown"})
            if "hand" in r: last_hand = max(last_hand, r["hand"])
        for e in log: full.setdefault(e["hand_num"], []).append(e)
        truth = collections.Counter()
        for h, entries in full.items():
            per_hand.append(len(entries))
            if h <= cnt.done: scan_hand(entries, hero_seat, truth)               # hands the online counter had the chance to finish
        tot_on += cnt.c; tot_truth += truth; skipped += cnt.skipped
print("matches", nm, "| online counts", dict(tot_on)); print("ground truth for the same completed hands", dict(tot_truth))
print("online == truth:", tot_on == tot_truth, "| hands skipped because cut by the 200-entry window:", skipped)
print("public entries per hand: mean %.1f, max %d | hands visible in a 200-entry window: median %d, min %d" % (sum(per_hand) / len(per_hand), max(per_hand), sorted(win_hands)[len(win_hands) // 2], min(win_hands)))
