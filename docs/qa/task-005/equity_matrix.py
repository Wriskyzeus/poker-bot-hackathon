#!/usr/bin/env python3
"""Own (independent) 169x169 preflop all-in equity matrix, Monte Carlo via eval7.

E[i][j] = equity of hand class i (any combo of it) vs hand class j (uniform over the combos of j
that do not share a card with the hero combo). By suit symmetry this is the same for every hero
combo of class i, so one canonical hero combo per class is enough. W[i][j] = number of villain
combos of class j that do not conflict with the canonical hero combo of i.
Output: equity.npy (169x169 float64), weights.npy (169x169 int), classes.json.
"""
import itertools, json, sys, time
import numpy as np
import eval7
from multiprocessing import Pool

RANKS = "AKQJT98765432"
SUITS = "shdc"
N_ITER = int(sys.argv[1]) if len(sys.argv) > 1 else 100000

def classes():
    out = []
    for i, a in enumerate(RANKS):
        for j, b in enumerate(RANKS):
            if i == j: out.append(a + b)
            elif i < j: out.append(a + b + "s")
            else: out.append(RANKS[j] + RANKS[i] + "o")
    # order: pairs/suited/offsuit as laid out on the 13x13 grid (row=high card)
    return out

CLASSES = classes()
assert len(set(CLASSES)) == 169

def combos(cls):
    a, b = cls[0], cls[1]
    if len(cls) == 2:
        return [(a + s1, b + s2) for s1, s2 in itertools.combinations(SUITS, 2)]
    if cls[2] == "s":
        return [(a + s, b + s) for s in SUITS]
    return [(a + s1, b + s2) for s1 in SUITS for s2 in SUITS if s1 != s2]

COMBOS = {c: combos(c) for c in CLASSES}

def row(i):
    hero = COMBOS[CLASSES[i]][0]
    hc = [eval7.Card(hero[0]), eval7.Card(hero[1])]
    eq = np.zeros(169); w = np.zeros(169, dtype=np.int64)
    for j, cj in enumerate(CLASSES):
        w[j] = sum(1 for v in COMBOS[cj] if not set(v) & set(hero))
        eq[j] = eval7.py_hand_vs_range_monte_carlo(hc, eval7.HandRange(cj), [], N_ITER)
    return i, eq, w

if __name__ == "__main__":
    t = time.time()
    E = np.zeros((169, 169)); W = np.zeros((169, 169), dtype=np.int64)
    with Pool(2) as p:
        for k, (i, eq, w) in enumerate(p.imap_unordered(row, range(169))):
            E[i] = eq; W[i] = w
            if k % 20 == 0: print(k, f"{time.time()-t:.0f}s", flush=True)
    np.save("equity.npy", E); np.save("weights.npy", W)
    json.dump(CLASSES, open("classes.json", "w"))
    print("done", f"{time.time()-t:.0f}s", "iterations/pair", N_ITER)
