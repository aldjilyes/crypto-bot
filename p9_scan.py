# P9 "dip-off-the-low" paper portfolio (frozen rules in RULES_FROZEN.md). Run hourly after candle close.
import json,urllib.request,time,calendar,os
from concurrent.futures import ThreadPoolExecutor
B="https://data-api.binance.vision/api/v3/"; H=3600000
g=lambda u:json.load(urllib.request.urlopen(u,timeout=30))
SRC=open("p7_scan.py").read(); EXCL=eval(SRC.split("EXCL=")[1].split("\n")[0])
SF="p9_state.json"; TF="trades_P9_dip.csv"; SG="signals_P9.csv"
iso=lambda t:time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime(t/1000))
now=int(time.time()*1000)
st=json.load(open(SF)) if os.path.exists(SF) else dict(balance=7.0,open=None,completed=0,cooldowns={},last=iso((now//H-2)*H))
if not os.path.exists(TF): open(TF,"w").write("P,entry_utc,sym,entry,tp,sl,exit_utc,exit,reason,hours,net_pct,balance\n")
ex=g(B+"exchangeInfo?permissions=SPOT"); tk={x["symbol"]:float(x["quoteVolume"]) for x in g(B+"ticker/24hr")}
U=[s["baseAsset"] for s in ex["symbols"] if s["status"]=="TRADING" and s["quoteAsset"]=="USDT" and s["baseAsset"] not in EXCL
   and not (s["baseAsset"].endswith("B") and s["baseAsset"] not in ("DGB","TRB","CKB","ARB")) and s["baseAsset"] not in ("YB","BB") and tk.get(s["symbol"],0)>3e5]
if st["open"] and st["open"]["s"] not in U: U.append(st["open"]["s"])
def kl(s):
    try: r=g(B+f"klines?symbol={s}USDT&interval=1h&limit=800")
    except Exception: return s,[]
    return s,[dict(t=x[0],h=float(x[2]),l=float(x[3]),c=float(x[4]),q=float(x[7])) for x in r if x[6]<now]
with ThreadPoolExecutor(10) as p: K=dict(p.map(kl,U))
last=calendar.timegm(time.strptime(st["last"],"%Y-%m-%dT%H:%M:%SZ"))*1000
times=sorted({x["t"] for k in K.values() for x in k if x["t"]>last})
ev=[]
for t in times:
    p=st["open"]
    if p:
        c=next((x for x in K.get(p["s"],[]) if x["t"]==t),None)
        if c:
            p["n"]+=1; out=None
            if c["l"]<=p["sl"]: out=(p["sl"]*0.998,"STOP")          # same-candle ambiguity -> stop first (conservative)
            elif c["h"]>=p["tp"]: out=(p["tp"],"TARGET+5%")
            elif p["n"]>=24: out=(c["c"]*0.999,"TIME24")
            if out:
                b1=p["bal"]*(out[0]/p["entry"])*(0.999); net=b1/p["bal_before"]-1
                open(TF,"a").write(f"P9,{p['entry_utc']},{p['s']},{p['entry']:.8g},{p['tp']:.8g},{p['sl']:.8g},{iso(t+H)},{out[0]:.8g},{out[1]},{p['n']},{net*100:.2f},{b1:.4f}\n")
                ev.append(f"EXIT {p['s']} {out[1]} {net*100:+.2f}% bal {b1:.2f}"); st["balance"]=b1; st["open"]=None; st["completed"]+=1
    sig=[]
    for s,k in K.items():
        i=next((j for j,x in enumerate(k) if x["t"]==t),-1)
        if i<720 or st["cooldowns"].get(s,0)>t: continue
        c=k[i]["c"]; r72=c/k[i-72]["c"]-1
        hi30=max(x["h"] for x in k[i-719:i+1]); lo30=min(x["l"] for x in k[i-719:i+1])
        dhi=c/hi30-1; dlo=c/lo30-1
        if r72<=-0.0767 and dhi<=-0.3858 and 0.1355<dlo<=0.2252:
            sig.append(dict(s=s,c=c,qv=sum(x["q"] for x in k[i-23:i+1]),r72=r72,dhi=dhi,dlo=dlo)); st["cooldowns"][s]=t+24*H
    sig.sort(key=lambda z:-z["qv"])   # most liquid first
    for z in sig:
        act="REJECTED_NOT_SELECTED"
        if z is sig[0]:
            if st["open"]: act="REJECTED_BUSY"
            elif st["balance"]<5: act="REJECTED_BELOW_MIN"
            else:
                e=z["c"]*1.001; st["open"]=dict(s=z["s"],entry=e,tp=e*1.05,sl=e*0.96,n=0,bal_before=st["balance"],bal=st["balance"]*0.999,entry_utc=iso(t+H)); act="ENTERED"
        ev.append(f"SIGNAL {iso(t+H)} {z['s']} close {z['c']} r72 {z['r72']*100:.1f}% dhi {z['dhi']*100:.0f}% dlo {z['dlo']*100:.0f}% -> {act}")
        open(SG,"a").write(f"{iso(t+H)},{z['s']},{z['c']},{z['r72']*100:.2f},{z['dhi']*100:.1f},{z['dlo']*100:.1f},{act}\n")
    st["last"]=iso(t)
json.dump(st,open(SF,"w"))
o=st["open"]
print(json.dumps(dict(processed=len(times),events=ev,balance=round(st["balance"],4),open=o and {k:o[k] for k in ("s","entry","tp","sl","entry_utc")})))
