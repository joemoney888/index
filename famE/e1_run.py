from e1_load import *
import math,json
S,V,F=spx(),vix(),fred()
END=dt.date(2026,11,20)
days=sorted(x for x in S if x<=END)
sig0=min(x for x in days if x in V and x in F)
rows=[]
for i in range(1,len(days)):
    p,x=days[i-1],days[i]
    if x>=sig0 and p in V and p in F:
        rows.append((x,(S[x]/S[p]-1)*1e4,1 if F[p]>V[p] else 0))
# switch cost 1bp when state differs from previous row's state
adj=[];prev=None
for x,r,s in rows:
    c=1.0 if (prev is not None and s!=prev) else 0.0
    adj.append(r-c); prev=s
def nw_diff(y,s,L=5):
    n=len(y); X=[(1.0,float(si)) for si in s]
    sx=sum(a for a,b in X); sd=sum(b for a,b in X)
    # OLS y = a + b*d
    sdd=sum(b*b for a,b in X); 
    det=n*sdd-sd*sd
    sy=sum(y); sdy=sum(b*yy for (a,b),yy in zip(X,y))
    a=(sdd*sy-sd*sdy)/det; b=(n*sdy-sd*sy)/det
    e=[yy-a-b*bb for (aa,bb),yy in zip(X,y)]
    # (X'X)^-1
    inv=[[sdd/det,-sd/det],[-sd/det,n/det]]
    def S0(l):
        m=[[0,0],[0,0]]
        for t in range(l,n):
            u=[X[t][0]*e[t],X[t][1]*e[t]]; v=[X[t-l][0]*e[t-l],X[t-l][1]*e[t-l]]
            for i in range(2):
                for j in range(2): m[i][j]+=u[i]*v[j]
        return m
    G=S0(0)
    for l in range(1,L+1):
        w=1-l/(L+1); M=S0(l)
        for i in range(2):
            for j in range(2): G[i][j]+=w*(M[i][j]+M[j][i])
    def mm(A,B): return [[sum(A[i][k]*B[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    V_=mm(mm(inv,G),inv)
    return b,math.sqrt(V_[1][1]),a
ss=[s for _,_,s in rows]; gross=[r for _,r,_ in rows]
out={}
b,se,a=nw_diff(adj,ss); out['all_adj']=(b,b/se,a,len(rows))
bg,seg,ag=nw_diff(gross,ss); out['all_gross']=(bg,bg/seg,ag)
k=len(rows)//3
th=[(0,k),(k,2*k),(2*k,len(rows))]; out['thirds']=[]
for lo,hi in th:
    y=adj[lo:hi]; s=ss[lo:hi]; bb,sq,aa=nw_diff(y,s)
    out['thirds'].append((str(rows[lo][0]),str(rows[hi-1][0]),round(bb,2),round(bb/sq,2),sum(s),len(s)-sum(s)))
cont=[adj[i] for i in range(len(rows)) if ss[i]]; back=[adj[i] for i in range(len(rows)) if not ss[i]]
out['mean_cont_adj']=sum(cont)/len(cont); out['mean_back_adj']=sum(back)/len(back)
out['mean_cont_gross']=sum(g for g,s in zip(gross,ss) if s)/sum(ss); out['mean_back_gross']=sum(g for g,s in zip(gross,ss) if not s)/(len(ss)-sum(ss))
out['switches']=sum(1 for i in range(1,len(ss)) if ss[i]!=ss[i-1])
print(json.dumps(out,indent=1,default=lambda x:round(x,3)))
tA=out['all_adj'][1]; dA=out['all_adj'][0]
pos=sum(1 for t in out['thirds'] if t[2]>0)
print('pass a',tA>=2.8,'b',dA>=3,'c',pos>=2,'| opposite finding',tA<=-2.8)
