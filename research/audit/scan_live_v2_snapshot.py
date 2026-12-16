# Python port of scan_live.js (frozen rules, RULES in HANDOFF). Usage: python3 scan_live.py
import json, time, urllib.request
API="https://data-api.binance.vision/api/v3/klines?symbol={}USDT&interval=1h&limit=300"
U="ADA ALGO ALLO AT AVAX BAKE BCH BLZ BNX BSW DAR EOS ERN FET FTM GRAM HBAR HIFI INIT INJ LINK LIT LTC MON NEAR OMNI PUMP QNT SOL STRK SUI TAO TRX UNI XLM XPL XRP ZEC ZRO".split()
H=3600000; FEE=0.1; ES=0.1; SS=0.2; XS=0.1
st=json.load(open("state.json")); now=int(time.time()*1000)
def iso(t): return time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime(t/1000))
import calendar
def parse(s): return calendar.timegm(time.strptime(s[:19],"%Y-%m-%dT%H:%M:%S"))*1000
K={}
for s in U:
    try: r=json.load(urllib.request.urlopen(API.format(s),timeout=20))
    except Exception as e: r=[]
    if not isinstance(r,list): r=[]
    K[s]=[dict(t=x[0],h=float(x[2]),l=float(x[3]),c=float(x[4]),q=float(x[7]),tq=float(x[10])) for x in r if x[6]<now]
last=parse(st["last_checked_candle_open"])
times=sorted({c["t"] for s in U for c in K[s] if c["t"]>last})
sigl=[];trades={"P1":[],"P2":[],"P3":[],"P5":[]};notes=[]
def wake(k,i):
    b=sum(k[j]["q"] for j in range(i-168,i-2))/166
    return dict(w=(k[i]["q"]+k[i-1]["q"])/2/b, c3=k[i]["c"]/k[i-3]["c"]-1, tk=(k[i]["tq"]+k[i-1]["tq"])/((k[i]["q"]+k[i-1]["q"]) or 1), last=k[i]["c"]/k[i-1]["c"]-1)
for t in times:
    for P in ("P1","P2","P3","P5"):
        pos=st[P]["open"]
        if not pos: continue
        c=next((x for x in K[pos["s"]] if x["t"]==t),None)
        if not c: notes.append(f"missing {pos['s']} {iso(t)}"); continue
        pos["n"]+=1; pos["mfe"]=max(pos["mfe"],c["h"]/pos["entry"]-1); pos["mae"]=min(pos["mae"],c["l"]/pos["entry"]-1); pos["mh"]=max(pos["mh"],c["h"])
        ex=None
        if c["l"]<=pos["stop"]: ex=(pos["stop"]*(1-SS/100),"STOP" if pos["stop"]<pos["entry"] else "TRAIL_OR_BE_STOP")
        elif P=="P5":
            pos["peak"]=max(pos["peak"],c["h"])
            if not pos["armed"] and pos["peak"]>=pos["entry"]*1.02: pos["armed"]=True; pos["stop"]=max(pos["stop"],pos["entry"])
            if pos["n"]>=6: ex=(c["c"]*(1-XS/100),"TIME6")
        else:
            pos["peak"]=max(pos["peak"],c["h"])
            if not pos["armed"] and pos["peak"]>=pos["entry"]*1.03: pos["armed"]=True; pos["stop"]=max(pos["stop"],pos["entry"])
            if pos["armed"]: pos["stop"]=max(pos["stop"],pos["peak"]*0.96)
            if P=="P2" and pos["n"]==6 and pos["mh"]<pos["entry"]*1.01: ex=(c["c"]*(1-XS/100),"DEAD6")
            elif pos["n"]>=48: ex=(c["c"]*(1-XS/100),"TIME48")
        if ex:
            g=ex[0]/pos["entry"]-1; b0=pos["bal_before"]; b1=pos["bal"]*(1+g)*(1-FEE/100)
            trades[P].append(",".join(map(str,[P,pos["strat"],pos["entry_utc"],pos["s"],pos["s"]+"USDT",round(pos["w"],1),int(pos["g2"]),round(pos["entry"],6),"entry=close*1.001;fee0.1%x2",round(pos["stop0"],6),iso(t+H),round(ex[0],6),ex[1],pos["n"],0.2,ES+(SS if ex[1]=="STOP" else XS),round(b1-b0,4),round((b1/b0-1)*100,2),round(b1,4),round(pos["mfe"]*100,2),round(pos["mae"]*100,2)])))
            st[P]["balance"]=b1; st[P]["open"]=None; st[P]["completed"]+=1
    sigs=[];mx=(0,"",0)
    for s in U:
        k=K[s]; i=next((j for j,x in enumerate(k) if x["t"]==t),-1)
        if i<170: continue
        cd=st["cooldowns"].get(s)
        if cd and t<cd: continue
        x=wake(k,i)
        if x["w"]>mx[0]: mx=(round(x["w"],1),s,round(x["c3"]*100,1))
        if x["w"]>=10 and 0.01<x["c3"]<0.25 and x["tk"]>=0.5:
            sigs.append(dict(s=s,price=k[i]["c"],g2=x["last"]<0.05,**x)); st["cooldowns"][s]=t+24*H
    notes.append(f"{iso(t)[11:16]} max w {mx}")
    sigs.sort(key=lambda z:-z["w"]); best=sigs[0] if sigs else None; bg=next((z for z in sigs if z["g2"]),None)
    def opn(P,z,strat):
        e=z["price"]*(1+ES/100); bal=st[P]["balance"]
        if bal<5: return "REJECTED_BELOW_MIN"
        st[P]["open"]=dict(s=z["s"],strat=strat,entry=e,stop=e*0.96,stop0=e*0.96,peak=e,armed=False,n=0,mfe=0,mae=0,mh=0,w=z["w"],g2=z["g2"],bal_before=bal,bal=bal*(1-FEE/100),entry_utc=iso(t+H)); return "ENTERED"
    for z in sigs:
        a1=a2=a3=a5="REJECTED_NOT_SELECTED"
        if z is best:
            a1="REJECTED_BUSY" if st["P1"]["open"] else opn("P1",z,"v2"); a2="REJECTED_BUSY" if st["P2"]["open"] else opn("P2",z,"v2dead6")
            a5="REJECTED_BUSY" if st["P5"]["open"] else opn("P5",z,"v2mgmt6h")
            if a5=="ENTERED": st["P5"]["open"]["stop"]=st["P5"]["open"]["entry"]*0.94; st["P5"]["open"]["stop0"]=st["P5"]["open"]["stop"]
        if not z["g2"]: a3="G2_FAIL"
        elif z is bg: a3="REJECTED_BUSY" if st["P3"]["open"] else opn("P3",z,"G2")
        sigl.append(",".join(map(str,[iso(t+H),z["s"],z["s"]+"USDT",round(z["w"],1),round(z["c3"]*100,2),round(z["tk"],2),round(z["last"]*100,2),int(z["g2"]),z["price"],a1,a2,a3,"P5:"+a5])))
    st["last_checked_candle_open"]=iso(t)
json.dump(st,open("state.json","w"))
open("signals_log.csv","a").write("".join(l+"\n" for l in sigl))
for P,f in (("P5","trades_P5_v2mgmt6h.csv"),("P1","trades_P1_v2.csv"),("P2","trades_P2_v2dead6.csv"),("P3","trades_P3_G2.csv")):
    open(f,"a").write("".join(l+"\n" for l in trades[P]))
print(json.dumps(dict(now=iso(now),processed=len(times),signals=sigl,trades=trades,notes=notes,balances={P:round(st[P]["balance"],4) for P in ("P1","P2","P3","P5")},open={P:(st[P]["open"] or {}).get("s") for P in ("P1","P2","P3","P5")}),ensure_ascii=False,indent=0))
