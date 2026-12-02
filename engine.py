import json,os,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
DIR=[(-1,-1),(-1,1),(1,-1),(1,1)]
SQ=[(i//4,(i%4)*2+(i//4)%2) for i in range(32)]
ST=[[ ] for _ in range(32)]
JP=[[] for _ in range(32)]
for i,(r,f) in enumerate(SQ):
    for dr,df in DIR:
        a,b=r+dr,f+df
        if 0<=a<8 and 0<=b<8:
            j=a*4+b//2
            ST[i].append((j,dr))
            a2,b2=a+dr,b+df
            if 0<=a2<8 and 0<=b2<8:
                JP[i].append((j,a2*4+b2//2,(dr,df)))
def nmv(m):
    return "".join(F[(i%4)*2+(i//4)%2]+str(i//4+1) for i in m)
def gen(b,s):
    bm,bk,wm,wk=b
    men,kings,om,ok=(wm,wk,bm,bk) if s else (bm,bk,wm,wk)
    occ=bm|bk|wm|wk
    out=[]
    def J(mn,kg,om,ok,occ,p,path,king):
        more=0
        for o,l,dr in JP[p]:
            if not king and (dr[0]>0)!=(s==0): continue
            if (om>>o)&1 and not (occ>>l)&1:
                more=1
                nk=king or l//4==(7 if s==0 else 0)
                no=occ&~(1<<o)&~(1<<p)|(1<<l)
                if nk: out.append(path+[l])
                else: J(mn,kg,om&~(1<<o),ok,no,l,path+[l],0)
        if not more and len(path)>1: out.append(path)
    t=men|kings
    while t:
        lb=t&-t;p=lb.bit_length()-1;t^=lb
        J(men&~lb,kings&~lb,om,ok,occ,p,[p],(kings>>p)&1)
    if out: return out
    t=men
    while t:
        lb=t&-t;p=lb.bit_length()-1;t^=lb
        for l,dr in ST[p]:
            if (dr>0)==(s==0) and not (occ>>l)&1: out.append([p,l])
    t=kings
    while t:
        lb=t&-t;p=lb.bit_length()-1;t^=lb
        for l,dr in ST[p]:
            if not (occ>>l)&1: out.append([p,l])
    return out
def play(b,s,m):
    bm,bk,wm,wk=b
    mn,kg=(wm,wk) if s else (bm,bk)
    bit=1<<m[0]
    if mn&bit: mn&=~bit
    else: kg&=~bit
    cap=0
    for a,z in zip(m,m[1:]):
        r0,f0=SQ[a];r1,f1=SQ[z]
        dr=(r1>r0)-(r1<r0);df=(f1>f0)-(f1<f0)
        for o,l,d in JP[a]:
            if d==(dr,df): cap|=1<<o
    om,ok=(bm,bk) if s else (wm,wk)
    om&=~cap;ok&=~cap
    e=1<<m[-1]
    if m[-1]//4==(7 if s==0 else 0): kg|=e
    else: mn|=e
    if s: return (om,ok,mn,kg)
    return (mn,kg,om,ok)
N=[0]
def ev(b):
    bm,bk,wm,wk=b
    v=0
    t=bm
    while t:
        lb=t&-t;p=lb.bit_length()-1;t^=lb
        v+=100+(p//4)*3+(5 if p%4 in(1,2) else 0)+(8 if p//4==0 else 0)
    t=bk
    while t:
        lb=t&-t;p=lb.bit_length()-1;t^=lb
        v+=140+(5 if p%4 in(1,2) else 0)
    t=wm
    while t:
        lb=t&-t;p=lb.bit_length()-1;t^=lb
        v-=100+(7-p//4)*3+(5 if p%4 in(1,2) else 0)+(8 if p//4==7 else 0)
    t=wk
    while t:
        lb=t&-t;p=lb.bit_length()-1;t^=lb
        v-=140+(5 if p%4 in(1,2) else 0)
    return v
LIM=15000
class Stop(Exception): pass
def ab(b,s,d,a,be):
    N[0]+=1
    if N[0]>LIM: raise Stop
    ms=gen(b,s)
    if not ms: return -20000-d
    if d<=0: return ev(b) if s==0 else -ev(b)
    ms.sort(key=lambda m:-len(m))
    best=-99999
    for m in ms:
        v=-ab(play(b,s,m),1-s,d-1,-be,-a)
        if v>best:
            best=v
            if v>a:
                a=v
                if a>=be: break
    return best
def sq(x):
    return (int(x[1])-1)*4+F.index(x[0])//2
def pick(b,s,legal):
    ms=[[sq(m[i:i+2]) for i in range(0,len(m),2)] for m in legal]
    best=ms[0];bv=-99999
    for d in range(1,10):
        N[0]=0
        cb=ms[0];cv=-99999
        try:
            for m in ms:
                v=-ab(play(b,s,m),1-s,d,-99999,99999)
                if v>cv: cv=v;cb=m
        except Stop:
            break
        best,bv=cb,cv
    return nmv(best)
def post(p,o):
    q=urllib.request.Request(U+p,data=json.dumps(o).encode(),headers={"content-type":"application/json"})
    return json.load(urllib.request.urlopen(q))
def load(pos):
    s=pos.split()
    bm=bk=wm=wk=0
    for i,x in enumerate(s[0]):
        if x=="b":bm|=1<<i
        elif x=="B":bk|=1<<i
        elif x=="w":wm|=1<<i
        elif x=="W":wk|=1<<i
    return (bm,bk,wm,wk),0 if s[1]=="b" else 1
while True:
    g=post("/game",{})
    if g["status"]=="done": break
    while g["status"]=="your_move":
        b,s=load(g["position"])
        g=post("/move",{"game":g["game"],"move":pick(b,s,set(g["legal_moves"]))})
    print(g.get("outcome"),g.get("reason"),file=sys.stderr)
print("end",g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr)


