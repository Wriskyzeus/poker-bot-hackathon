import importlib.util, json, glob, random, time, collections
spec=importlib.util.spec_from_file_location("uom","/tmp/gate/main/my_bots/uo_monte/bot.py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
DECK=[r+s for r in "23456789TJQKA" for s in "cdhs"]
def legal(st,rep):
    if not isinstance(rep,dict) or "action" not in rep: return False
    a=rep["action"]; cap=st["your_bet_this_street"]+st["your_stack"]
    if a in("fold","call","all_in"): return True
    if a=="check": return True   # engine converts check->call when owing; flagged separately
    if a=="raise": return isinstance(rep.get("amount"),int) and not isinstance(rep.get("amount"),bool) and st["min_raise_to"]<=rep["amount"]<=cap
    return False
def mk(rng):
    bb=rng.choice([50,100,200,400,1000,2000,6000]); ante=rng.choice([0,0,bb//10]); street=rng.choice(["preflop","flop","turn","river"])
    cards=rng.sample(DECK,7); board=cards[2:2+{"preflop":0,"flop":3,"turn":4,"river":5}[street]]
    stack=rng.choice([1,bb//3,bb-1,bb,bb+1,2*bb,5*bb,12*bb,40*bb,200*bb]); ostack=rng.choice([0,1,bb//2,bb,3*bb,15*bb,100*bb])
    mybet=rng.choice([0,0,bb//2,bb,2*bb]); owed=rng.choice([0,0,1,bb//2,bb,3*bb,20*bb,stack,stack+bb,10*stack+1]); 
    if street=="preflop" and owed==0 and mybet==0: mybet=bb
    cur=mybet+owed; minr=cur+max(bb,owed)
    pot=rng.choice([bb,3*bb,10*bb,60*bb])+owed
    me=rng.choice([0,1]); sbs=rng.choice([0,1])
    log=[{"seat":sbs,"bot_id":"a","action":"small_blind","amount":bb//2,"street":"preflop"},{"seat":1-sbs,"bot_id":"b","action":"big_blind","amount":bb,"street":"preflop"}]
    if owed>0: log.append({"seat":1-me,"bot_id":"opp","action":rng.choice(["raise","all_in"]),"amount":cur,"street":street})
    return {"type":"action_request","hand_id":"h%d"%rng.randrange(10**6),"street":street,"seat_to_act":me,"your_bot_id":"uo","pot":pot,"community_cards":board,
      "current_bet":cur,"min_raise_to":minr,"amount_owed":owed,"can_check":owed==0,"your_cards":cards[:2],"your_stack":stack,"your_bet_this_street":mybet,
      "players":[{"seat":me,"bot_id":"uo","stack":stack,"state":"active","is_folded":False,"is_all_in":False,"bet_this_street":mybet,"hole_cards":None},
                 {"seat":1-me,"bot_id":"opp","stack":ostack,"state":"all_in" if ostack==0 else "active","is_folded":False,"is_all_in":ostack==0,"bet_this_street":cur,"hole_cards":None}],
      "action_log":log,"match_action_log":list(log),"hand_num":rng.randrange(300),"blinds":{"sb":bb//2,"bb":bb,"ante":ante},"button_seat":sbs,"sb_seat":sbs,"bb_seat":1-sbs}
rng=random.Random(801); bad=[]; exc=0; worst=0; c=collections.Counter(); check_owing=0; fold_free=0; raise_when_cant=0
orig=None
for i in range(20000):
    st=mk(rng); t=time.perf_counter()
    try: rep=m.decide(json.loads(json.dumps(st)))
    except Exception as e: exc+=1; bad.append(("EXC",repr(e),st["street"],st["your_stack"],st["amount_owed"])); continue
    worst=max(worst,time.perf_counter()-t); c[rep.get("action")]+=1
    if not legal(st,rep): bad.append((rep,st["street"],st["your_stack"],st["amount_owed"],st["min_raise_to"],st["your_bet_this_street"]))
    if rep["action"]=="check" and st["amount_owed"]>0: check_owing+=1
    if rep["action"]=="fold" and st["amount_owed"]==0: fold_free+=1
    if rep["action"]=="raise" and st["amount_owed"]>=st["your_stack"]: raise_when_cant+=1
print("fuzz 20000: actions",dict(c),"| exceptions",exc,"| illegal",len(bad),"| check-while-owing",check_owing,"| fold-when-free",fold_free,"| raise-when-short",raise_when_cant,"| worst %.1f ms"%(worst*1000))
for b in bad[:8]: print("  BAD",b)
# malformed / missing-field tolerance
for name,st in [("warmup",{"type":"warmup"}),("no match log",{k:v for k,v in mk(rng).items() if k!="match_action_log"}),("empty",{})]:
    try: print(name,"->",m.decide(st))
    except Exception as e: print(name,"-> EXCEPTION",repr(e))
# growing match_action_log latency
st=mk(random.Random(5)); st["street"]="river"; 
big=[{"seat":i%2,"bot_id":"opp" if i%2 else "uo","action":random.Random(i).choice(["raise","call","fold","check"]),"amount":100,"street":random.Random(i+1).choice(["preflop","flop","turn","river"])} for i in range(5000)]
st["match_action_log"]=big; t=time.perf_counter(); m.decide(st); print("decision with 5000-entry match log: %.1f ms"%((time.perf_counter()-t)*1000))
