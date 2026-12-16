import os,json,numpy as np,urllib.request,collections,datetime as dt
D="data"; H=3600000
ei=json.load(urllib.request.urlopen("https://data-api.binance.vision/api/v3/exchangeInfo?permissions=SPOT",timeout=60))
live={s["baseAsset"]:s for s in ei["symbols"] if s["quoteAsset"]=="USDT"}
trading={k for k,v in live.items() if v["status"]=="TRADING"}
rows=[];tot_gap=0;tot_dup=0;bad=0
for f in sorted(os.listdir(D)):
    a=np.loadtxt(f"{D}/{f}",delimiter=",",ndmin=2)
    if a.shape[1]<5 or len(a)<2: rows.append((f[:-4],None,None,0,0,0,0,0,False)); continue
    t=a[:,0].astype(np.int64); d=np.diff(t)
    dup=int((d==0).sum()); gap=int(((d>H)*(d//H-1)).sum()); neg=int((d<0).sum())
    badohlc=int(((a[:,2]<a[:,[1,4]].max(1))|(a[:,3]>a[:,[1,4]].min(1))).sum())
    s=f[:-4]
    rows.append((s,dt.datetime.utcfromtimestamp(t[0]/1000).date(),dt.datetime.utcfromtimestamp(t[-1]/1000).date(),len(t),gap,dup,neg,badohlc,s in trading))
    tot_gap+=gap; tot_dup+=dup; bad+=badohlc
n=len(rows); start2024=sum(r[1] is not None and r[1]<=dt.date(2024,1,1) for r in rows)
stale=[r[0] for r in rows if r[2] and r[2]<dt.date(2026,12,1)]
notlive=[r[0] for r in rows if not r[8]]
yrs=collections.Counter(r[1].year for r in rows if r[1])
print("hourly files",n,"| live TRADING USDT pairs now",len(trading))
print("first candle year:",dict(sorted(yrs.items())))
print("coins with data from <=2024-01-01:",start2024)
print("total missing hourly candles",tot_gap,"dups",tot_dup,"bad OHLC rows",bad)
print("coins whose data ends before 2026-12-01 (stale/delisted):",len(stale),stale[:30])
print("files not in current TRADING list:",len(notlive),notlive[:30])
print("TRADING pairs with NO hourly file:",len(trading-{r[0] for r in rows}))
worst=sorted(rows,key=lambda r:-r[4])[:10]; print("most gaps:",[(r[0],r[4]) for r in worst])
m1=collections.Counter(f.split("_")[0] for f in os.listdir("m1")); print("1m cache: coins",len(m1),"files",sum(m1.values()),"(per-trade windows, not continuous)")
print("15m (d15):",len(os.listdir("d15")),"coins")
import csv; w=csv.writer(open("/tmp/coverage_hourly.csv","w")); w.writerow("symbol,first,last,rows,missing_h,dups,non_monotonic,bad_ohlc,trading_now".split(",")); w.writerows(rows)
