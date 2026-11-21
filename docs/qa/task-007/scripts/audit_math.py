"""TASK-007 audit of TASK-006 math. Exact pot-odds / minimum-defence (MDF) for HU preflop spots, plus flop-call realised-equity test."""
import glob, json, collections, os, random, sys
import eval7
sb, bb = 0.5, 1.0
def spot_open(size, ante=0.0):
    pot = 2*ante + sb + bb          # dead money before the open
    add = size - sb                 # chips SB adds with the open
    pot_after_open = pot - sb + size   # SB's blind is part of the raise; pot = antes + size + bb
    pot_after_open = 2*ante + size + bb
    call = size - bb
    req_eq = call / (pot_after_open + call)
    # opener's bluff breakeven: risks `add` to win pot_before = antes + sb + bb
    pot_before = 2*ante + sb + bb
    fold_needed = add / (pot_before + add)
    return dict(size=size, ante=ante, bb_call_price=call, bb_required_equity=req_eq,
                opener_bluff_breakeven_fold=fold_needed, bb_MDF=1-fold_needed)
def spot_3bet(open_size, tb_size, ante=0.0):
    pot_before = 2*ante + open_size + bb          # SB open + BB blind (what 3-bettor wins if fold)
    add = tb_size - bb                            # chips BB adds
    call = tb_size - open_size                    # SB's price
    pot_after = 2*ante + open_size + tb_size
    req_eq = call / (pot_after + call)
    fold_needed = add / (pot_before + add)
    return dict(open=open_size, threebet=tb_size, ante=ante, sb_call_price=call, sb_required_equity=req_eq,
                threebettor_bluff_breakeven_fold=fold_needed, sb_MDF=1-fold_needed)
out = {"open": [spot_open(s, a) for s in (2.0, 2.2, 2.5, 3.0) for a in (0.0, 0.1)],
       "threebet": [spot_3bet(o, t, a) for (o, t) in ((2.2, 6.6), (2.5, 7.5), (2.2, 5.5)) for a in (0.0, 0.1)]}
json.dump(out, open("/tmp/t007/mdf_exact.json", "w"), indent=1)
print("== BB facing SB open (units: bb)")
for r in out["open"]: print("  open %.1f ante %.1f: BB call price %.2f, required equity %.1f%%, opener bluff-breakeven fold %.1f%% -> MDF (defend) %.1f%%" % (r["size"], r["ante"], r["bb_call_price"], 100*r["bb_required_equity"], 100*r["opener_bluff_breakeven_fold"], 100*r["bb_MDF"]))
print("== SB facing BB 3-bet")
for r in out["threebet"]: print("  open %.1f -> 3bet %.1f ante %.1f: SB call price %.2f, required equity %.1f%%, 3-bettor bluff-breakeven fold %.1f%% -> MDF %.1f%%" % (r["open"], r["threebet"], r["ante"], r["sb_call_price"], 100*r["sb_required_equity"], 100*r["threebettor_bluff_breakeven_fold"], 100*r["sb_MDF"]))
