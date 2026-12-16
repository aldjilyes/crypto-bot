# P7 "independent strength" paper portfolio (frozen rules, see RULES_FROZEN.md). Run hourly after candle close.
import json,urllib.request,statistics as S,time,calendar,os
from concurrent.futures import ThreadPoolExecutor
B="https://data-api.binance.vision/api/v3/"; H=3600000
g=lambda u:json.load(urllib.request.urlopen(u,timeout=25))
EXCL=set("GLMR MOVR RARE ICX SOPH HIFI BSW BAKE MBOX AT GNS HEI USDC FDUSD TUSD USDP DAI EUR AEUR XUSD USD1 BFUSD RLUSD USDE U RWUSD PAXG XAUT WBTC WBETH BNSOL BNB AAVE COMP MKR SKY CRV PENDLE ENA ETHFI LDO JUP CAKE SUSHI XVS LQTY MORPHO EUL EDEN HYPE PREDICT ALPINE ACM ASR ATM BAR CITY JUV LAZIO OG PORTO PSG SANTOS DOGE SHIB PEPE FLOKI BONK WIF BOME TRUMP 1000SATS NEIRO PNUT ACT MEME TURBO PENGU HMSTR DOGS NOT CATI MUBARAK 1000CHEEMS LUNC BTTC".split())
SF="p8_state.json"; TF="trades_P8_indep20.csv"
iso=lambda t:time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime(t/1000))
now=int(time.time()*1000)
st=json.load(open(SF)) if os.path.exists(SF) else dict(balance=7.0,open=None,completed=0,cooldowns={},last=iso((now//H-2)*H))
if not os.path.exists(TF): open(TF,"w").write("P,entry_utc,sym,rs24,entry,stop0,exit_utc,exit,reason,hours,net_usdt,net_pct,balance,mfe_pct,mae_pct\n")
ex=g(B+"exchangeInfo?permissions=SPOT")
tk={x["symbol"]:float(x["quoteVolume"]) for x in g(B+"ticker/24hr")}
U=[s["baseAsset"] for s in ex["symbols"] if s["status"]=="TRADING" and s["quoteAsset"]=="USDT" and s["baseAsset"] not in EXCL and tk.get(s["symbol"],0)>0 and not (s["baseAsset"].endswith("B") and s["baseAsset"] not in ("DGB","TRB","CKB","ARB")) and s["baseAsset"] not in ("YB","BB")]
if st["open"] and st["open"]["s"] not in U: U.append(st["open"]["s"])
def kl(s):
    try: r=g(B+f"klines?symbol={s}USDT&interval=1h&limit=300")
    except Exception: return s,[]
    return s,[dict(t=x[0],h=float(x[2]),l=float(x[3]),c=float(x[4]),q=float(x[7])) for x in r if x[6]<now]
with ThreadPoolExecutor(8) as p: K=dict(p.map(kl,U+["BTC"]))
bt={x["t"]:x["c"] for x in K["BTC"]}
last=calendar.timegm(time.strptime(st["last"],"%Y-%m-%dT%H:%M:%SZ"))*1000
times=sorted(t for t in bt if t>last)
ev=[]
for t in times:
    p=st["open"]
    if p:
        c=next((x for x in K.get(p["s"],[]) if x["t"]==t),None)
        if c:
            p["n"]+=1; p["mfe"]=max(p["mfe"],c["h"]/p["entry"]-1); p["mae"]=min(p["mae"],c["l"]/p["entry"]-1)
            out=None
            if c["l"]<=p["stop"]: out=(p["stop"]*0.998,"STOP" if p["stop"]<p["entry"] else "BE_OR_TRAIL_STOP")
            else:
                p["peak"]=max(p["peak"],c["h"])
                if not p["armed"] and p["peak"]>=p["entry"]*1.03: p["armed"]=True; p["stop"]=max(p["stop"],p["entry"])
                if p["armed"]: p["stop"]=max(p["stop"],p["peak"]*0.97)
                if p["n"]>=24: out=(c["c"]*0.999,"TIME24")
            if out:
                b1=p["bal"]*(out[0]/p["entry"])*(1-0.001); b0=p["bal_before"]
                open(TF,"a").write(",".join(map(str,["P8",p["entry_utc"],p["s"],p["rs24"],round(p["entry"],8),round(p["stop0"],8),iso(t+H),round(out[0],8),out[1],p["n"],round(b1-b0,4),round((b1/b0-1)*100,2),round(b1,4),round(p["mfe"]*100,2),round(p["mae"]*100,2)]))+"\n")
                ev.append(f"EXIT {p['s']} {out[1]} {round((b1/b0-1)*100,2)}% bal {round(b1,2)}"); st["balance"]=b1; st["open"]=None; st["completed"]+=1
        else: ev.append(f"missing candle {p['s']} {iso(t)}")
    # signal at close of candle t
    bts=sorted(x for x in bt if x<=t)
    if len(bts)<73: continue
    b24=bt[t]/bt[bts[-25]]-1; b72=bt[t]/bt[bts[-73]]-1
    sig=[]
    if b72<0 and b24<0:
        for s in U:
            k=K.get(s,[]); i=next((j for j,x in enumerate(k) if x["t"]==t),-1)
            if i<192: continue
            if st["cooldowns"].get(s,0)>t: continue
            q=[x["q"] for x in k[:i+1]]
            a24=k[i]["c"]/k[i-24]["c"]-1; rs=a24-b24
            hh72=max(x["h"] for x in k[i-72:i]); v24=sum(q[-24:])/(S.mean(q[-192:-24])*24)
            if rs>=0.20 and k[i]["c"]>hh72 and v24>=1.5:
                sig.append(dict(s=s,rs=rs,price=k[i]["c"])); st["cooldowns"][s]=t+24*H
    sig.sort(key=lambda z:-z["rs"])
    for z in sig:
        act="REJECTED_NOT_SELECTED"
        if z is sig[0]:
            if st["open"]: act="REJECTED_BUSY"
            elif st["balance"]<5: act="REJECTED_BELOW_MIN"
            else:
                e=z["price"]*1.001; st["open"]=dict(s=z["s"],rs24=round(z["rs"]*100,1),entry=e,stop=e*0.95,stop0=e*0.95,peak=e,armed=False,n=0,mfe=0,mae=0,bal_before=st["balance"],bal=st["balance"]*0.999,entry_utc=iso(t+H)); act="ENTERED"
        ev.append(f"SIGNAL {iso(t+H)} {z['s']} rs24 {round(z['rs']*100,1)}% close {z['price']} -> {act}")
        open("signals_P8.csv","a").write(f"{iso(t+H)},{z['s']},{round(z['rs']*100,2)},{z['price']},{round(b72*100,2)},{act}\n")
    st["last"]=iso(t); st["btc72"]=round(b72*100,2)
# Crash-bounce event monitor (info only, research grade B-): count coins down >=30% in 72h that bounced >=8% from 72h low on the last closed candle
cb=[]
for s_,k in K.items():
    if s_=="BTC" or len(k)<80: continue
    c=k[-1]["c"]; a72=c/k[-73]["c"]-1; lo=min(x["l"] for x in k[-73:-1])
    if a72<=-0.30 and c/lo-1>=0.08 and c>k[-2]["c"]: cb.append((s_,round(a72*100),round((c/lo-1)*100)))
ev.append(f"CRASH_BOUNCE_COUNT {len(cb)} {cb[:12]}") if len(cb)>=10 else None
st["crash_bounce_count"]=len(cb)
json.dump(st,open(SF,"w"))
print(json.dumps(dict(processed=len(times),btc72=st.get("btc72"),events=ev,balance=round(st["balance"],4),open=st["open"] and {k:st["open"][k] for k in ("s","entry","stop","entry_utc")}),ensure_ascii=False))
