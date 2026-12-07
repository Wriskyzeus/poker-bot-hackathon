import glob,json,collections,eval7,sys
# what V3.4 actually realised by CHECKING BACK after an opponent check (first spot per hand), by its own hand class. Realised chips only.
for OPP in sys.argv[1:]:
    files=[]
    for pat in ("/tmp/t006/results/*_standard_%s/logs/*.jsonl","/tmp/t007/results/*_standard_%s/logs/*.jsonl","/tmp/gate/results/standard_%s/logs/*.jsonl"): files+=sorted(glob.glob(pat%OPP))
    agg=collections.defaultdict(lambda:[0,0.0,0.0])
    for f in files:
        st={};hands=collections.defaultdict(list);en={}
        for l in open(f):
            r=json.loads(l)
            if r["type"]=="hand_start": st[r["hand"]]=r
            elif r["type"]=="decision": hands[r["hand"]].append(r)
            elif r["type"]=="hand_end": en[r["hand"]]=r
        for hn,ds in hands.items():
            if hn not in en: continue
            h=st[hn]; hero=[b for b in h["hole"] if b.startswith("uo_monte")][0]; final=h["stacks"][hero]+en[hn]["deltas"][hero]
            for d in ds:
                s=d["state"]
                if d["bot"]!=hero or d["street"]=="preflop" or s["amount_owed"]!=0 or d["applied"]["action"]!="check": continue
                if not any(e["street"]==d["street"] and e["seat"]!=s["seat_to_act"] and e["action"]=="check" for e in s["action_log"]): continue
                ht=eval7.handtype(eval7.evaluate([eval7.Card(c) for c in h["hole"][hero]+s["community_cards"]]))
                k=(d["street"],"no pair" if ht=="High Card" else "one pair" if ht=="Pair" else "two pair+")
                a=agg[k]; a[0]+=1; a[1]+=(final-s["your_stack"])/s["pot"]; a[2]+=s["pot"]/s["blinds"]["bb"]; break
    print(OPP, " | ".join("%s %s n=%d realised %.0f%% of pot -> break-even fold rate for a half-pot stab (worst case when called) %.0f%%"%(k[0],k[1],v[0],100*v[1]/v[0],100*(v[1]/v[0]+0.5)/1.5) for k,v in sorted(agg.items()) if k[1]=="no pair"))
