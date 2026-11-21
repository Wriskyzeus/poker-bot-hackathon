import json,glob,collections
out=collections.defaultdict(lambda:[0,0,0.0,0,0.0])
for f in glob.glob("/tmp/t004/results/*/logs/*.jsonl"):
    hs={};cur={}
    for line in open(f):
        r=json.loads(line);t=r["type"]
        if t=="hand_start":
            bb=r["blinds"]["bb"];cur[r["hand"]]=dict(st=min(r["stacks"].values())/bb,bb=bb,first=True,kind=None,fold_to_re=False,nbet=0)
        elif t=="decision":
            h=cur[r["hand"]];s=r["state"]
            if r["street"]!="preflop":continue
            me=r["bot"].startswith("uo_monte_v34")
            if me and h["first"] and s["sb_seat"]==s["seat_to_act"] and s["current_bet"]==s["blinds"]["bb"]:
                h["first"]=False
                a=r["applied"]["action"]
                h["kind"]=("fold" if a=="fold" else "jam" if r["applied"]["stack_after"]==0 else "raise" if a in("raise","bet") else a)
            elif me and h["kind"]=="raise" and r["applied"]["action"]=="fold": h["fold_to_re"]=True
        elif t=="hand_end":
            h=cur.get(r["hand"])
            if not h or not h["kind"] or h["st"]>8: continue
            d=[v for k,v in r.get("deltas",r.get("net",{})).items() if k.startswith("uo_monte_v34")]
            if not d: continue
            k=h["kind"];o=out[k];o[0]+=1;o[2]+=d[0]/h["bb"];o[1]+=h["fold_to_re"];o[4]+=(d[0]/h["bb"] if h["fold_to_re"] else 0)
for k,o in out.items(): print(k,"n",o[0],"avg net bb %.3f"%(o[2]/o[0]),"folded-to-reraise",o[1],"loss on those bb %.2f"%o[4])
