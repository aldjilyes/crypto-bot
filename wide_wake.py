# Wake alert on ALL halal crypto coins (info only; frozen P1-P6 keep their 39-coin universe)
import json,urllib.request,time,os
from concurrent.futures import ThreadPoolExecutor
B="https://data-api.binance.vision/api/v3/"; g=lambda u:json.load(urllib.request.urlopen(u,timeout=25))
src=open("p7_scan.py").read(); EXCL=eval(src.split("EXCL=")[1].split("\n")[0])
ex=g(B+"exchangeInfo?permissions=SPOT"); tk={x["symbol"]:float(x["quoteVolume"]) for x in g(B+"ticker/24hr")}
U=[x["baseAsset"] for x in ex["symbols"] if x["status"]=="TRADING" and x["quoteAsset"]=="USDT" and x["baseAsset"] not in EXCL and not (x["baseAsset"].endswith("B") and x["baseAsset"] not in ("DGB","TRB","CKB","ARB")) and x["baseAsset"] not in ("YB","BB") and tk.get(x["symbol"],0)>1e5]
now=int(time.time()*1000); SF="wide_wake_state.json"; st=json.load(open(SF)) if os.path.exists(SF) else {}
def an(s):
    try: k=[x for x in g(B+f"klines?symbol={s}USDT&interval=1h&limit=200") if x[6]<now]
    except Exception: return None
    if len(k)<172: return None
    q=[float(x[7]) for x in k]; tq=[float(x[10]) for x in k]; c=[float(x[4]) for x in k]; i=len(k)-1
    b=sum(q[i-168:i-2])/166
    if b<=0: return None
    w=(q[i]+q[i-1])/2/b; c3=c[i]/c[i-3]-1; tkr=(tq[i]+tq[i-1])/max(q[i]+q[i-1],1e-9)
    return dict(s=s,t=k[i][0],w=round(w,1),c3=round(c3*100,1),tk=round(tkr,2),last=round((c[i]/c[i-1]-1)*100,1),close=c[i])
with ThreadPoolExecutor(8) as p: R=[r for r in p.map(an,U) if r]
ev=[]
for r in R:
    if r["w"]>=10 and 1<r["c3"]<25 and r["tk"]>=0.5 and st.get(r["s"],0)<r["t"]:
        st[r["s"]]=r["t"]+24*3600000
        ev.append(f"WIDE_WAKE {r['s']} w {r['w']} c3 {r['c3']}% last {r['last']}% close {r['close']} stop(-6%) {round(r['close']*0.94,8)}")
json.dump(st,open(SF,"w")); print(json.dumps(dict(scanned=len(R),events=ev)))
