#!/usr/bin/env python3
"""Independent heads-up push/fold Nash solver (own code, CFR with regret matching, numpy only).

Game (units = big blinds, matches pokercore/engine.py accounting):
  both players post an ante `a` (dead money), SB (= button, acts first) posts 0.5, BB posts 1.
  SB: fold  -> SB loses a+0.5
      jam   -> BB: fold -> SB wins a+1;  call -> all-in for E (effective stack before antes), showdown.
  showdown: SB net = E*(2p-1) with p the all-in equity.
Hands are the 169 classes; combo counts and card-removal use the exact class-pair weights.
"""
import json, sys
import numpy as np

E_MAT = np.load("equity.npy"); W_MAT = np.load("weights.npy").astype(float)
CLASSES = json.load(open("classes.json"))
NC = np.array([6 if len(c) == 2 else (4 if c[2] == "s" else 12) for c in CLASSES], dtype=float)
M = NC[:, None] * W_MAT           # number of ordered (SB combo, BB combo) pairs, with card removal
T = M.sum()

def solve(stack_bb, ante_bb=0.0, iters=40000, E_mat=E_MAT):
    a = ante_bb
    showdown = stack_bb * (2 * E_mat - 1)              # SB net when called, by class pair
    U_fold = -(a + 0.5)
    sb_reg = np.zeros((169, 2)); bb_reg = np.zeros((169, 2))      # [:,0]=jam/call  [:,1]=fold
    s_sum = np.zeros(169); c_num = np.zeros(169); c_den = np.zeros(169)
    for t in range(1, iters + 1):
        pj = np.maximum(sb_reg[:, 0], 0); pf = np.maximum(sb_reg[:, 1], 0)
        s = np.where(pj + pf > 0, pj / np.where(pj + pf > 0, pj + pf, 1), 0.5)
        pc = np.maximum(bb_reg[:, 0], 0); pfo = np.maximum(bb_reg[:, 1], 0)
        c = np.where(pc + pfo > 0, pc / np.where(pc + pfo > 0, pc + pfo, 1), 0.5)
        # SB counterfactual values (unnormalised by M)
        u_jam = (M * ((1 - c)[None, :] * (a + 1) + c[None, :] * showdown)).sum(1)
        u_fold = M.sum(1) * U_fold
        v = s * u_jam + (1 - s) * u_fold
        sb_reg[:, 0] += u_jam - v; sb_reg[:, 1] += u_fold - v
        # BB values conditional on SB jamming (reach = M * s)
        reach = M * s[:, None]
        u_call = -(reach * showdown).sum(0)
        u_bfold = -(reach.sum(0)) * (a + 1)
        vb = c * u_call + (1 - c) * u_bfold
        bb_reg[:, 0] += u_call - vb; bb_reg[:, 1] += u_bfold - vb
        w = t                                           # linear averaging
        s_sum += w * s
        r = reach.sum(0)
        c_num += w * r * c; c_den += w * r
    s_avg = s_sum / (iters * (iters + 1) / 2)
    c_avg = np.where(c_den > 0, c_num / np.where(c_den > 0, c_den, 1), 0.5)
    return s_avg, c_avg, diagnostics(s_avg, c_avg, showdown, a)

def sb_value(s, c, showdown, a):
    jam = (M * ((1 - c)[None, :] * (a + 1) + c[None, :] * showdown)).sum(1)
    return (s * jam + (1 - s) * M.sum(1) * (-(a + 0.5))).sum() / T

def diagnostics(s, c, showdown, a):
    u_jam = (M * ((1 - c)[None, :] * (a + 1) + c[None, :] * showdown)).sum(1)
    u_fold = M.sum(1) * (-(a + 0.5))
    br_sb = np.maximum(u_jam, u_fold).sum() / T                       # SB best response vs c
    reach = M * s[:, None]
    br_bb = (np.minimum((reach * showdown).sum(0), reach.sum(0) * (a + 1))).sum()   # BB best response vs s (SB's loss)
    br_bb = (br_bb + (M * (1 - s)[:, None]).sum() * (-(a + 0.5))) / T
    value = sb_value(s, c, showdown, a)
    return {"game_value_sb_bb_per_hand": value,
            "exploitability_mbb_per_hand": 1000 * (br_sb - br_bb),
            "sb_jam_pct_combos": 100 * (NC * s).sum() / 1326,
            "bb_call_pct_vs_jam": 100 * ((reach.sum(0) * c).sum() / reach.sum()),
            }

if __name__ == "__main__":
    for stack, ante in [(10, 0.0)]:
        s, c, d = solve(stack, ante)
        print(stack, ante, json.dumps(d, indent=1))
