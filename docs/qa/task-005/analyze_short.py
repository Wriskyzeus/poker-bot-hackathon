import json, glob, collections, numpy as np, re
T=json.load(open("nash_tables.json")); CL=T["classes"]; IDX={c:i for i,c in enumerate(CL)}
W=np.load("weights.npy"); E=np.load("equity.npy"); E=(E+(1-E.T))/2
R="23456789TJQKA"
def cls(c1,c2):
    r1,r2=c1[0],c2[0]; s=c1[1]==c2[1]
    if R.index(r1)<R.index(r2): r1,r2=r2,r1
    return r1+r2 if r1==r2 else r1+r2+("s" if s else "o")
def tab(st,a):
    # nearest depth, ante 0.1 if a>0
    ds=[3,4,5,6,7,8,10,12,15]; d=min(ds,key=lambda x:abs(x-st))
    return d, T["res"][f"{d}_{0.1 if a>0 else 0.0}"]
def ev_jam(d,a,call):
    c=np.array(call); w=W*1.0
    pf=(w*(1-c)[None,:]).sum(1)/w.sum(1)
    sd=(w*c[None,:]*(d*(2*E-1))).sum(1)/w.sum(1)
    return pf*(a+1)+sd
bucket=lambda s:"<=5" if s<=5 else "5-8" if s<=8 else "8-12" if s<=12 else "12-15" if s<=15 else ">15"
hands=collections.Counter(); sbfirst=collections.defaultdict(collections.Counter)
dis=collections.defaultdict(collections.Counter); evloss=collections.defaultdict(float); n_ev=collections.Counter()
ex=collections.defaultdict(list); bbres=collections.defaultdict(collections.Counter)
for f in glob.glob("/tmp/t004/results/*/logs/*.jsonl"):
    run=f.split("/")[-3]; struct=run.split("_")[1]
    hs={}
    for line in open(f):
        r=json.loads(line); t=r["type"]
        if t=="hand_start":
            bb=r["blinds"]["bb"]; a=r["blinds"]["ante"]/bb
            st=min(r["stacks"].values())/bb
            hs[r["hand"]]=dict(st=st,a=a,bb=bb,hole=r["hole"],first=True,done=False)
            hands[(struct,bucket(st))]+=1
        elif t=="decision" and r["bot"].startswith("uo_monte_v34"):
            h=hs[r["hand"]]; s=r["state"]
            if r["street"]!="preflop": continue
            me=r["bot"]; a_=r["applied"]["action"]
            hc=cls(*h["hole"][me])
            if h["st"]>15.5: continue
            d,res=tab(h["st"],h["a"]); jam=np.array(res["jam"]); call=np.array(res["call"])
            b=bucket(h["st"])
            first_actor=(s["sb_seat"]==s["seat_to_act"]) and s["current_bet"]==s["blinds"]["bb"]
            if first_actor and h["first"]:
                h["first"]=False
                allin=(a_ in("all_in",) or r["applied"]["stack_after"]==0)
                kind="jam" if allin else ("fold" if a_=="fold" else "limp/call" if a_=="call" else "raise(non-allin)")
                sbfirst[b][kind]+=1
                nash="jam" if jam[IDX[hc]]>0.5 else "fold"
                ev=ev_jam(d,h["a"],call)[IDX[hc]]; evf=-(h["a"]+0.5)
                if kind in("jam","fold"):
                    mine=ev if kind=="jam" else evf; best=max(ev,evf)
                    evloss[b]+= (best-mine); n_ev[b]+=1
                    if kind!=nash:
                        dis[b][(hc,kind)]+=1
                        if len(ex[b])<400: ex[b].append((hc,round(h["st"],1),kind,nash,round(float(ev),3),round(evf,3)))
                else:
                    dis[b][(hc,kind)]+=0
            elif not first_actor and s["amount_owed"]>0 and s["pot"]>=0 and any(p["is_all_in"] for p in s["players"] if p["bot_id"]!=me):
                nash="call" if call[IDX[hc]]>0.5 else "fold"
                bbres[b][(a_==("call") , nash)]+=1
out={"hands":{f"{k[0]}|{k[1]}":v for k,v in hands.items()},
 "sb_first":{b:dict(v) for b,v in sbfirst.items()},
 "ev_loss_bb_per_spot_vs_nash_best_pure":{b:(evloss[b]/n_ev[b] if n_ev[b] else None) for b in n_ev},
 "n_spots":dict(n_ev),
 "disagree_totals":{b:sum(v.values()) for b,v in dis.items()},
 "top_disagree":{b:[(k,v) for k,v in sorted(dis[b].items(),key=lambda x:-x[1])[:12]] for b in dis},
 "bb_vs_allin":{b:{f"v34call={k[0]},nash={k[1]}":v for k,v in c.items()} for b,c in bbres.items()}}
json.dump(out,open("short_analysis.json","w"),indent=1,default=str)
print(json.dumps(out,indent=1,default=str)[:6000])
