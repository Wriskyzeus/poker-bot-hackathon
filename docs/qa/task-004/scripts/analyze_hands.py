#!/usr/bin/env python3
"""Offline, observational analysis of kept play.py event logs (TASK-CLAUDE-004).

Reads logs written by `paired_eval.py --keep-logs`. The engine's debug log contains both
players' hole cards, which is fine for OFFLINE analysis of finished matches (the bots never
see it). Everything here is observed-path accounting, NOT counterfactual expected value.

usage: analyze_hands.py LOGDIR [LOGDIR ...] > report.json
"""
import collections
import glob
import importlib.util
import json
import os
import statistics
import sys

OPP_DIR = os.path.join(os.environ.get("REPO_ROOT", "."), "benchmarks", "opponents")   # run from the repo root or set REPO_ROOT


def _load(name):
    spec = importlib.util.spec_from_file_location("m_" + name, f"{OPP_DIR}/{name}/bot.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


STRENGTH = _load("overfolder").made_strength       # identical helper in both toy bots
POSTFLOP = ("flop", "turn", "river")


def parse(path):
    hands, match_end = {}, None
    for line in open(path):
        e = json.loads(line)
        t = e.get("type")
        if t == "hand_start":
            hands[e["hand"]] = {"start": e, "dec": [], "show": None, "end": None}
        elif t == "decision":
            hands[e["hand"]]["dec"].append(e)
        elif t == "showdown":
            hands[e["hand"]]["show"] = e
        elif t == "hand_end":
            hands[e["hand"]]["end"] = e
        elif t == "match_end":
            match_end = e
    return hands, match_end


def act(d):
    a = d.get("applied") or {}
    return a.get("action"), a.get("amount", 0)


def fmt_hand(h, hero, opp):
    s = h["start"]
    parts = [f"hole {hero}={'/'.join(s['hole'][hero])} {opp}={'/'.join(s['hole'][opp])}"]
    street = None
    for d in h["dec"]:
        if d["street"] != street:
            street = d["street"]
            board = " ".join(d["state"]["community_cards"])
            parts.append(f"[{street} {board}]".replace("[preflop ]", "[preflop]"))
        who = "HERO" if d["bot"] == hero else "OPP"
        action, amount = act(d)
        parts.append(f"{who} {action}" + (f" {amount}" if action in ("raise", "all_in", "call") else ""))
    if h["show"]:
        parts.append(f"showdown: {h['show']['ranks']}")
    parts.append(f"hero net {h['end']['deltas'][hero]:+d}")
    return " | ".join(parts)


def analyze(logdir):
    out = collections.defaultdict(float)
    thinks, examples = [], collections.defaultdict(list)
    freecheck = collections.Counter()
    bets = collections.Counter()
    tuples_missed = []
    raised_back = []
    big_losses = []
    river_calls_lost = []
    seats_checked = 0
    for path in sorted(glob.glob(os.path.join(logdir, "logs", "*.jsonl"))):
        hands, match_end = parse(path)
        if not match_end:
            continue
        seats_checked += 1
        order = next(iter(hands.values()))["start"]["order"]
        hero = next(n for n in order if n.startswith("uo_monte"))
        opp = next(n for n in order if n != hero)
        for res in match_end["results"]:
            if res["bot"] == hero:
                out["hero_avg_think_ms_sum"] += res["avg_think_ms"]
                out["hero_max_think_ms"] = max(out["hero_max_think_ms"], res["max_think_ms"])
        for hn, h in sorted(hands.items()):
            if not h["end"]:
                continue
            delta = h["end"]["deltas"][hero]
            out["hands"] += 1
            out["hero_net_chips"] += delta
            showdown = h["show"] is not None
            key = ("showdown" if showdown else "fold") + ("_won" if delta > 0 else "_lost" if delta < 0 else "_even")
            out[key + "_hands"] += 1
            out[key + "_chips"] += delta
            hole = h["start"]["hole"]
            last_bet_by = {}                       # street -> index of hero's bet decision
            for i, d in enumerate(h["dec"]):
                if d["street"] not in POSTFLOP:
                    continue
                st = d["state"]
                board = st["community_cards"]
                action, amount = act(d)
                if d["bot"] == hero:
                    thinks.append(d["think_ms"])
                    hero_s = STRENGTH(hole[hero], board)
                    opp_s = STRENGTH(hole[opp], board)
                    if st["can_check"] and d["street"] in ("flop", "turn"):
                        label = "bet" if action in ("raise", "all_in") else "check"
                        freecheck[(d["street"], label)] += 1
                        if label == "check" and opp_s < 3 and not any(p["is_folded"] for p in st["players"]):
                            tuples_missed.append({"street": d["street"], "pot": st["pot"], "hero_s": hero_s, "opp_s": opp_s,
                                                  "hand": hn, "log": os.path.basename(path)})
                    if action in ("raise", "all_in"):
                        bets[(d["street"], "bet" if st["can_check"] else "raise")] += 1
                        nxt = next((x for x in h["dec"][i + 1:] if x["street"] == d["street"] and x["bot"] == opp), None)
                        if nxt:
                            na, _ = act(nxt)
                            bets[(d["street"], "opp_response_" + na)] += 1
                            if na in ("raise", "all_in"):
                                back = next((x for x in h["dec"][h["dec"].index(nxt) + 1:] if x["bot"] == hero and x["street"] == d["street"]), None)
                                raised_back.append({"street": d["street"], "hero_s": hero_s, "opp_s": opp_s,
                                                    "hero_reply": act(back)[0] if back else "none", "net": delta,
                                                    "text": fmt_hand(h, hero, opp), "log": os.path.basename(path), "hand": hn})
                    if d["street"] == "river" and action == "call" and showdown and delta < 0:
                        river_calls_lost.append({"net": delta, "hero_s": hero_s, "opp_s": opp_s,
                                                 "text": fmt_hand(h, hero, opp), "log": os.path.basename(path), "hand": hn})
            if delta < 0:
                big_losses.append((delta, fmt_hand(h, hero, opp), os.path.basename(path), hn))
    big_losses.sort()
    n = max(1, out["hands"])
    summary = {
        "logs_read": seats_checked, "hands": int(out["hands"]),
        "hero_net_chips_all_hands": int(out["hero_net_chips"]),
        "hands_won_by_fold": [int(out["fold_won_hands"]), int(out["fold_won_chips"])],
        "hands_lost_by_fold": [int(out["fold_lost_hands"]), int(out["fold_lost_chips"])],
        "showdowns_won": [int(out["showdown_won_hands"]), int(out["showdown_won_chips"])],
        "showdowns_lost": [int(out["showdown_lost_hands"]), int(out["showdown_lost_chips"])],
        "hero_free_check_decisions": {f"{s}:{k}": v for (s, k), v in sorted(freecheck.items())},
        "hero_postflop_aggression": {f"{s}:{k}": v for (s, k), v in sorted(bets.items())},
        "missed_steal_spots_opp_would_fold": {
            "count": len(tuples_missed), "pot_chips_sum": sum(t["pot"] for t in tuples_missed),
            "with_hero_air_or_weak": sum(t["hero_s"] <= 1 for t in tuples_missed)},
        "hero_bets_raised_back": {
            "count": len(raised_back), "hero_net_in_those_hands": sum(r["net"] for r in raised_back),
            "hero_folded_after": sum(r["hero_reply"] == "fold" for r in raised_back),
            "hero_called_after": sum(r["hero_reply"] == "call" for r in raised_back),
            "hero_reraised_after": sum(r["hero_reply"] in ("raise", "all_in") for r in raised_back)},
        "river_calls_that_lost_at_showdown": {"count": len(river_calls_lost), "chips": sum(r["net"] for r in river_calls_lost)},
        "hero_think_ms": {"decisions": len(thinks),
                          "p95": round(sorted(thinks)[int(0.95 * (len(thinks) - 1))], 3) if thinks else None,
                          "max": round(max(thinks), 3) if thinks else None,
                          "mean": round(statistics.mean(thinks), 3) if thinks else None},
    }
    raised_back.sort(key=lambda r: r["net"])
    examples = {
        "biggest_losing_hands": [{"log": l, "hand": hn, "text": t} for d, t, l, hn in big_losses[:3]],
        "worst_raised_back": [{"log": r["log"], "hand": r["hand"], "net": r["net"], "text": r["text"]} for r in raised_back[:3]],
        "worst_river_calls": [{"log": r["log"], "hand": r["hand"], "net": r["net"], "text": r["text"]}
                              for r in sorted(river_calls_lost, key=lambda r: r["net"])[:2]],
    }
    return summary, examples


if __name__ == "__main__":
    result = {}
    for d in sys.argv[1:]:
        s, e = analyze(d)
        result[os.path.basename(d.rstrip("/"))] = {"summary": s, "examples": e}
    print(json.dumps(result, indent=1, sort_keys=True))
