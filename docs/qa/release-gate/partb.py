import glob,json,collections,random,eval7,os
rnd=random.Random(11)
def logs():
    for root,tag in (("/tmp/t006/results","t006"),("/tmp/t007/results","t007"),("/tmp/gate/results","gate")):
        for f in glob.glob(root+"/*standard*/logs/*.jsonl"):
            d=f.split("/")[-3]; opp=d.split("_",2)[2] if tag!="gate" else d.split("_",1)[1]
            yield tag,opp,f
bbdef=collections.defaultdict(collections.Counter); sb3=collections.defaultdict(collections.Counter)
ovb=collections.defaultdict(lambda:collections.defaultdict(list))   # opp -> cluster -> evs
cont=collections.defaultdict(list); contc=collections.defaultdict(lambda:collections.defaultdict(list))
for tag,opp,f in logs():
    st={};hands=collections.defaultdict(list);en={}
    for l in open(f):
        r=json.loads(l)
        if r["type"]=="hand_start": st[r["hand"]]=r
        elif r["type"]=="decision": hands[r["hand"]].append(r)
        elif r["type"]=="hand_end": en[r["hand"]]=r
    seed=os.path.basename(f).split("_")[0]
    doneD=set()
    for hn,ds in hands.items():
        h=st[hn]; hero=[b for b in h["hole"] if b.startswith("uo_monte")][0]; vil=[b for b in h["hole"] if b!=hero][0]; bbv=h["blinds"]["bb"]
        for i,x in enumerate(ds):
            if x["bot"]!=hero: continue
            s=x["state"]; a=x["applied"]["action"]; o=[p for p in s["players"] if p["bot_id"]!=hero][0]
            if x["street"]=="preflop":
                raises=[e for e in s["action_log"] if e["street"]=="preflop" and e["action"] in("raise","all_in")]
                if len(raises)==1 and s["seat_to_act"]!=s["sb_seat"] and not o["is_all_in"] and raises[0]["action"]=="raise":
                    size=s["current_bet"]/bbv; eff=min(s["your_stack"]+s["your_bet_this_street"],o["stack"]+o["bet_this_street"])/bbv
                    if eff>=20: bbdef[(opp,round(size,1),"ante" if h["blinds"]["ante"] else "noante")]["fold" if a=="fold" else "call" if a=="call" else "reraise"]+=1
                if len(raises)==2 and s["seat_to_act"]==s["sb_seat"] and not o["is_all_in"] and raises[0]["seat"]==s["seat_to_act"]:
                    eff=min(s["your_stack"]+s["your_bet_this_street"],o["stack"]+o["bet_this_street"])/bbv
                    if eff>=20: sb3[(opp,round(s["current_bet"]/raises[0]["amount"],1))]["fold" if a=="fold" else "call" if a=="call" else "reraise"]+=1
            if x["street"]=="river" and s["amount_owed"]>0 and a=="fold" and len(s["community_cards"])==5:
                P,O=s["pot"],s["amount_owed"]
                if O/max(1,P-O)>0.9:
                    bd=[eval7.Card(c) for c in s["community_cards"]]
                    A=eval7.evaluate([eval7.Card(c) for c in h["hole"][hero]]+bd); B=eval7.evaluate([eval7.Card(c) for c in h["hole"][vil]]+bd)
                    ev=(P if A>B else -O if A<B else (P-O)/2)/bbv
                    ovb[opp][(tag,seed)].append((ev,1.0 if A>B else .5 if A==B else 0,O/(P+O)))
            if x["street"]!="preflop" and a=="raise" and hn not in doneD:
                nxt=[y for y in ds[i+1:] if y["street"]==x["street"]]
                if len(nxt)>=2 and nxt[0]["bot"]!=hero and nxt[0]["applied"]["action"] in("raise","all_in") and nxt[1]["bot"]==hero:
                    d=nxt[1]; final=h["stacks"][hero]+en[hn]["deltas"][hero]
                    ev=(final-d["state"]["your_stack"])/bbv if d["applied"]["action"]!="fold" else 0.0
                    cont[opp].append((d["applied"]["action"],ev)); contc[opp][(tag,seed)].append(ev); doneD.add(hn)
def cboot(clusters,fn,n=1000):
    keys=list(clusters); out=[]
    for _ in range(n):
        samp=[v for k in (rnd.choice(keys) for _ in keys) for v in clusters[k]]
        if samp: out.append(fn(samp))
    out.sort(); return out[int(.025*len(out))],out[int(.975*len(out))]
print("A) BB vs NON-all-in opens, effective stack >=20bb (V3.4 fold/call/reraise) — pooled t006+t007+gate, standard")
for k in sorted(bbdef):
    c=bbdef[k]; n=sum(c.values())
    if n>=60 and k[0] in("pressure","rangebot","bluffer_mid"):
        x=k[1]; a=.1 if k[2]=="ante" else 0; mdf=(2*a+1.5)/(2*a+1.5+x-.5)
        print("  %-12s open %.1fx %-6s n=%5d fold %4.1f%% call %4.1f%% reraise %4.1f%% | MDF %.1f%%"%(k[0],x,k[2],n,100*c["fold"]/n,100*c["call"]/n,100*c["reraise"]/n,100*mdf))
print("B) SB (opened) facing 3-bet, eff>=20bb")
for k in sorted(sb3):
    c=sb3[k]; n=sum(c.values())
    if n>=60: print("  %-12s 3bet=%.1fx open n=%4d fold %4.1f%% call %4.1f%% 4bet %4.1f%%"%(k[0],k[1],n,100*c["fold"]/n,100*c["call"]/n,100*c["reraise"]/n))
print("C) river folds to >0.9-pot bets: hindsight EV of calling, CLUSTER bootstrap over (block,seed)")
for opp in sorted(ovb):
    allv=[v for vs in ovb[opp].values() for v in vs]
    if len(allv)<30: continue
    lo,hi=cboot(ovb[opp],lambda s:sum(v[0] for v in s)/len(s))
    by={t:[v for (tg,sd),vs in ovb[opp].items() if tg==t for v in vs] for t in("t006","t007","gate")}
    print("  %-12s n=%4d win %4.1f%% price %4.1f%% EV %+6.2f bb  95%% CI [%+.2f,%+.2f] | per block: %s"%(opp,len(allv),100*sum(v[1] for v in allv)/len(allv),100*sum(v[2] for v in allv)/len(allv),sum(v[0] for v in allv)/len(allv),lo,hi,
       {t:(len(v),round(sum(x[0] for x in v)/len(v),2)) for t,v in by.items() if v}))
print("D) V3.4 response when its postflop bet is raised; decision-level realised EV of continuing (fold=0)")
allc=collections.defaultdict(list)
for opp in sorted(cont):
    v=cont[opp]; n=len(v); f=sum(1 for a,_ in v if a=="fold"); evs=[e for a,e in v if a!="fold"]
    lo,hi=cboot(contc[opp],lambda s:sum(s)/len(s))
    print("  %-12s n=%4d folds %3d (%.1f%%)  mean EV per spot %+6.2f bb CI [%+.2f,%+.2f]"%(opp,n,f,100*f/n,sum(e for _,e in v)/n,lo,hi))
    for k,vs in contc[opp].items(): allc[(opp,)+k]=vs
lo,hi=cboot(allc,lambda s:sum(s)/len(s)); tot=[e for v in allc.values() for e in v]
print("  ALL n=%d mean %+.2f CI [%+.2f,%+.2f]"%(len(tot),sum(tot)/len(tot),lo,hi))
