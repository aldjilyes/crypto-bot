# Round 5 review: audit assumptions + looser rules + scalp compounding + indicators + smart-money proxies
# Dev = 2025, Validation = 2024. No 2026 (user request). Never uses future candles for signals.
import numpy as np, pandas as pd, os, json, sys
EXCL=set("CAKE ETHFI SKY PENDLE CRV MKR LDO WBETH JST QI FXS LISTA PREDICT WLFI 1000CHEEMS LUNC BTTC MARSCOIN GIGGLE".split())
U=[s for s in open("universe150.txt").read().split() if s not in EXCL and os.path.exists(f"data/{s}.csv")]
Y0={2024:pd.Timestamp("2024-01-01",tz="UTC").value//10**6,2025:pd.Timestamp("2025-01-01",tz="UTC").value//10**6,2026:pd.Timestamp("2026-01-01",tz="UTC").value//10**6}

def ema(x,n):
    a=2/(n+1); out=np.empty_like(x); out[0]=x[0]
    for i in range(1,len(x)): out[i]=a*x[i]+(1-a)*out[i-1]
    return out
def rsi(c,n=14):
    d=np.diff(c,prepend=c[0]); up=np.where(d>0,d,0); dn=np.where(d<0,-d,0)
    au=ema(up,2*n-1); ad=ema(dn,2*n-1); return 100-100/(1+au/(ad+1e-12))

D={}
for s in U:
    a=np.loadtxt(f"data/{s}.csv",delimiter=",")
    if a.ndim<2 or len(a)<500: continue
    t,o,h,l,c,q,tq=a.T
    t=np.where(t>1e14,t/1000,t)
    D[s]=dict(t=t,o=o,h=h,l=l,c=c,q=q,tq=tq)

def signals(s,kind):
    d=D[s]; c,h,l,q,tq=d["c"],d["h"],d["l"],d["q"],d["tq"]; n=len(c)
    cs=np.concatenate([[0],np.cumsum(q)])
    base=np.full(n,np.nan); idx=np.arange(n); ok=idx>=170
    base[ok]=(cs[idx[ok]-2]-cs[idx[ok]-168])/166
    liq=pd.Series(q).rolling(720,min_periods=300).median().values  # past-only liquidity
    liquid=liq>40000   # ~1M USDT/day
    w=np.full(n,np.nan); w[1:]=(q[1:]+q[:-1])/2/base[1:]
    c3=np.full(n,np.nan); c3[3:]=c[3:]/c[:-3]-1
    tk=np.full(n,np.nan); tk[1:]=(tq[1:]+tq[:-1])/np.maximum(q[1:]+q[:-1],1e-9)
    r1=np.full(n,np.nan); r1[1:]=c[1:]/c[:-1]-1
    if kind.startswith("wake"):
        th=float(kind[4:])
        sig=(w>=th)&(c3>0.01)&(c3<0.25)&(tk>=0.5)
    elif kind=="ema_rsi_pullback":
        e50,e200=ema(c,50),ema(c,200); r=rsi(c)
        sig=(c>e50)&(e50>e200)&(np.roll(r,1)<40)&(r>=40)
    elif kind=="rsi_oversold_bounce":
        e200=ema(c,200); r=rsi(c)
        sig=(np.roll(r,1)<25)&(r>=30)&(c>e200*0.85)
    elif kind=="fib_pullback":
        hh=pd.Series(h).rolling(24).max().values; ll=pd.Series(l).shift(24).rolling(48).min().values
        swing=hh/ll-1; lvl=hh-0.5*(hh-ll); lvl2=hh-0.618*(hh-ll)
        sig=(swing>0.08)&(l<=lvl)&(l>=lvl2*0.99)&(c>lvl)&(r1>0)
    elif kind.startswith("whale_accum"):   # net taker buying with little price move (accumulation)
        pr=kind.split("_")[2:]; A,P,V=(float(pr[0]),float(pr[1]),float(pr[2])) if pr else (0.10,0.03,1.5)
        net=(2*tq-q); n24=pd.Series(net).rolling(24).sum().values/np.maximum(pd.Series(q).rolling(24).sum().values,1)
        p24=np.full(n,np.nan); p24[24:]=c[24:]/c[:-24]-1
        v24=pd.Series(q).rolling(24).sum().values/(base*24)
        sig=(n24>A)&(np.abs(p24)<P)&(v24>V)
    elif kind=="whale_burst":   # single hour huge buy-side quote volume
        sig=(q/base>8)&(tq/np.maximum(q,1)>0.62)&(r1>0)&(r1<0.08)
    elif kind=="ta_trend_brk":
        e20,e50,e200=ema(c,20),ema(c,50),ema(c,200); hh=pd.Series(h).shift(1).rolling(24).max().values
        sig=(e20>e50)&(e50>e200)&(c>hh)&(q/base>1.5)&(r1<0.05)
    elif kind=="ta_bb_squeeze":
        m=pd.Series(c).rolling(20).mean().values; sd=pd.Series(c).rolling(20).std().values
        bw=4*sd/m; low=pd.Series(bw).rolling(120).min().values
        sig=(np.roll(bw,1)<=low*1.1)&(c>m+2*sd)&(q/base>1.5)&(r1<0.06)
    elif kind=="ta_rsi_macd":
        e200=ema(c,200); r=rsi(c); mac=ema(c,12)-ema(c,26); sg=ema(mac,9)
        sig=(c>e200)&(np.roll(r,1)<50)&(r>=50)&(mac>sg)&(np.roll(mac,1)<=np.roll(sg,1))
    elif kind=="ta_ema20_pullback":
        e20,e50,e200=ema(c,20),ema(c,50),ema(c,200)
        sig=(e20>e50)&(e50>e200)&(l<=e20)&(c>e20)&(r1>0)&(c/e200>1.05)
    elif kind=="ta_donchian48":
        hh=pd.Series(h).shift(1).rolling(48).max().values; ll=pd.Series(l).shift(1).rolling(48).min().values
        sig=(c>hh)&(hh/ll-1<0.10)&(q/base>2)
    elif kind=="ta_daily_brk":   # close above previous 20 days high (480h), confirmed with volume
        hh=pd.Series(h).shift(1).rolling(480).max().values
        sig=(c>hh)&(q/base>2)&(r1<0.06)
    elif kind=="brk24_vol":
        hh=pd.Series(h).shift(1).rolling(24).max().values
        sig=(c>hh)&(q/base>3)&(r1<0.08)
    else: raise ValueError(kind)
    sig=sig&liquid&ok
    # one signal per coin per 24h
    out=[];last=-99
    for i in np.where(sig)[0]:
        if i-last>=24 and i+1<n: out.append(i); last=i
    return out,w

GAP=__import__('os').environ.get('GAP')=='1'
def trade(s,i,ex,entry_mode,cost,order):
    d=D[s]; o,h,l,c=d["o"],d["h"],d["l"],d["c"]; n=len(c)
    stop,tp,arm,trail,hold=ex
    if entry_mode=="next_open": e=o[i+1]; j0=i+1
    else: e=c[i]; j0=i+1
    st=e*(1-stop/100); peak=e; armed=False
    for k in range(hold):
        j=j0+k
        if j>=n: return None
        hit_s=l[j]<=st; hit_t=tp>0 and h[j]>=e*(1+tp/100)
        if hit_s and hit_t:
            if order=="stop_first": f=min(st,o[j]) if GAP else st; return (f/e-1, True if st<e else False, j)
            else: return (tp/100, False, j)
        if hit_s: f=min(st,o[j]) if GAP else st; return (f/e-1, st<e, j)
        if hit_t: return (tp/100, False, j)
        peak=max(peak,h[j])
        if arm>0 and not armed and peak>=e*(1+arm/100): armed=True; st=max(st,e)
        if armed and trail>0: st=max(st,peak*(1-trail/100))
    return (c[j0+hold-1]/e-1, False, j0+hold-1)

EXITS={"tp5sl3":(3,5,0,0,24),"tp5sl5":(5,5,0,0,24),"tp8sl4":(4,8,0,0,24),"tp5sl3be":(3,5,2.5,0,24),"v2":(4,0,3,4,48),"p5":(6,0,2,0,6),"scalp2":(2,2,0,0,12),"scalp3":(3,3,0,0,24),"scalp1.5":(1.5,1.5,0,0,6),"tp5s3":(3,5,0,0,24)}
COST={"real":(0.30,0.10),"zero":(0.0,0.0),"bnb":(0.20,0.05)}   # round-trip %, extra % on losing stops

def run(kind,exn,entry_mode="next_open",costk="real",order="stop_first"):
    ex=EXITS[exn]; rt,xs=COST[costk]; T=[]
    for s in D:
        sig,w=signals(s,kind)
        for i in sig:
            r=trade(s,i,ex,entry_mode,costk,order)
            if r is None: continue
            g,stopped,j=r; net=g-rt/100-(xs/100 if stopped else 0)
            T.append((D[s]["t"][i],s,net,D[s]["t"][j],w[i]))
    return pd.DataFrame(T,columns=["t","s","r","tx","w"]).sort_values("t")

def stats(df,y):
    x=df[(df.t>=Y0[y])&(df.t<Y0[y+1])].r.values
    if len(x)==0: return dict(n=0)
    wn=x[x>0]; ls=x[x<=0]
    pf=wn.sum()/max(-ls.sum(),1e-9)
    srt=np.sort(x)[::-1]; ex5=srt[5:].mean() if len(x)>5 else np.nan
    return dict(n=len(x),mean=round(x.mean()*100,2),win=round(len(wn)/len(x)*100),aw=round(wn.mean()*100,1) if len(wn) else 0,al=round(ls.mean()*100,1) if len(ls) else 0,pf=round(pf,2),t=round(x.mean()/(x.std()/np.sqrt(len(x))+1e-12),1),ex_top5=round(ex5*100,2))

def account(df,y):
    d=df[(df.t>=Y0[y])&(df.t<Y0[y+1])].sort_values(["t","w"],ascending=[True,False])
    bal=7.0; free=0; peak=7; dd=0; k=0
    for t,s,r,tx,w in d.itertuples(index=False):
        if t<free: continue
        if bal<5: break
        bal*=1+r; k+=1; free=tx+1; peak=max(peak,bal); dd=max(dd,1-bal/peak)
    return dict(end=round(bal,2),trades=k,dd=round(dd*100))

if __name__=="__main__":
    jobs=[a.split(":") for a in sys.argv[1:]]
    for kind,exn,*rest in jobs:
        em=rest[0] if len(rest)>0 else "next_open"; ck=rest[1] if len(rest)>1 else "real"; od=rest[2] if len(rest)>2 else "stop_first"
        df=run(kind,exn,em,ck,od)
        print(json.dumps(dict(cfg=f"{kind}|{exn}|{em}|{ck}|{od}",y2025=stats(df,2025),acc25=account(df,2025),y2024=stats(df,2024),acc24=account(df,2024))),flush=True)
