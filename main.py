# Tiny Checkers v3 "Eval kaya": depth-7 alpha-beta + TT + quiescence.
# Eval: material man 100 / king 300, rank advancement + file centrality
# PST, back-rank guard, tempo/mobility, endgame scaling. Deterministic.
import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
D=[]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;L=[]
 for df,dr in((1,1),(-1,1),(1,-1),(-1,-1)):
  a=f+df;c=r+dr
  if 0<=a<8 and 0<=c<8:
   s=c*4+a//2;j=-1;m=-1
   x=f+2*df;y=r+2*dr
   if 0<=x<8 and 0<=y<8:j=y*4+x//2;m=s
   L.append((dr,s,j,m))
 D.append(L)
RB=(0,4,9,15,22,30,39,0);CB=(0,2,4,5,5,4,2,0);KB=(0,2,4,6,6,4,2,0)
TT={};N=[0]
def ev(b):
 m=t=n=k=0
 for i,p in enumerate(b):
  if p:
   n+=1;r=i//4;f=(i%4)*2+r%2
   if p==1:m+=100;t+=RB[r]+CB[f]
   elif p==2:m+=300;t+=KB[f]+KB[r];k+=1
   elif p==-1:m-=100;t-=RB[7-r]+CB[f]
   else:m-=300;t-=KB[f]+KB[r];k-=1
 if n<=8:t=t*2+30*k
 if b[0]==1:t+=14
 if b[3]==1:t+=14
 if b[28]==-1:t-=14
 if b[31]==-1:t-=14
 return m+t
def jp(b,i,p,sg,pa,ca,out):
 f=0
 for dr,s,j,mm in D[i]:
  if abs(p)==1 and dr*sg<0:continue
  if j>=0 and b[mm]*sg<0 and b[j]==0:
   f=1;q=b[:];q[i]=0;q[mm]=0;q[j]=p
   if abs(p)==1 and (j//4==7 if sg>0 else j//4==0):out.append((pa+(j,),ca+(mm,)))
   else:jp(q,j,p,sg,pa+(j,),ca+(mm,),out)
 if not f:out.append((pa,ca))
def gen(b,sg):
 cp=[];qu=[]
 for i,p in enumerate(b):
  if p*sg<=0:continue
  for dr,s,j,mm in D[i]:
   if abs(p)==1 and dr*sg<0:continue
   if j>=0 and b[mm]*sg<0 and b[j]==0:
    q=b[:];q[i]=0;q[mm]=0;q[j]=p
    if abs(p)==1 and (j//4==7 if sg>0 else j//4==0):cp.append(((i,j),(mm,)))
    else:jp(q,j,p,sg,(i,j),(mm,),cp)
   elif b[s]==0:qu.append(((i,s),()))
 return cp or qu
def ap(b,m):
 q=b[:];p=q[m[0][0]];q[m[0][0]]=0
 for c in m[1]:q[c]=0
 e=m[0][-1]
 if abs(p)==1 and (e//4==7 if p>0 else e//4==0):p*=2
 q[e]=p;return q
def qs(b,sg,a,be,pl):
 N[0]+=1;mv=gen(b,sg);cp=[m for m in mv if m[1]]
 if not cp:
  if not mv:return -99999+pl
  e=ev(b);return (e if sg>0 else -e)+2*len(mv)+4
 sp=(ev(b) if sg>0 else -ev(b))+2*len(mv)+4
 if sp>=be:return be
 if sp>a:a=sp
 for m in cp:
  sc=-qs(ap(b,m),-sg,-be,-a,pl+1)
  if sc>a:a=sc
  if a>=be:break
 return a
def ab(b,sg,d,a,be,pl):
 N[0]+=1;ky=(tuple(b),sg);e=TT.get(ky)
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=be:return e[1]
  if e[2]==2 and e[1]<=a:return e[1]
 if d<=0:return qs(b,sg,a,be,pl)
 mv=gen(b,sg)
 if not mv:return -99999+pl
 mv.sort(key=lambda m:-len(m[1]))
 if e and e[3] in mv:mv.remove(e[3]);mv.insert(0,e[3])
 bs=-10**9;bm=None;fl=2
 for m in mv:
  sc=-ab(ap(b,m),-sg,d-1,-be,-a,pl+1)
  if sc>bs:bs=sc;bm=m
  if bs>a:a=bs;fl=0
  if a>=be:fl=1;break
 TT[ky]=(d,bs,fl,bm);return bs
def sq(s):return (int(s[1])-1)*4+(ord(s[0])-97)//2
def parse(pos):
 return [0 if c=='.' else 1 if c=='b' else 2 if c=='B' else -1 if c=='w' else -2 for c in pos.split()[0]]
def choose(pos,legal):
 if len(legal)==1:return legal[0]
 b=parse(pos);sg=1 if pos.split()[1]=='b' else -1;bs=-10**9;bm=legal[0];a=-10**9
 for lm in legal:
  ix=[sq(lm[i:i+2]) for i in range(0,len(lm),2)];ca=[]
  for x,y in zip(ix,ix[1:]):
   fx=(x%4)*2+x//4%2;rx=x//4;fy=(y%4)*2+y//4%2;ry=y//4
   ca.append(((rx+ry)//2)*4+((fx+fy)//2)//2)
  sc=-ab(ap(b,(tuple(ix),tuple(ca))),-sg,6,-10**9,-a,1)
  if sc>bs:bs=sc;bm=lm
  if sc>a:a=sc
 return bm
def post(p,body):
 r=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as x:return json.load(x)
 except urllib.error.HTTPError as e:sys.exit(f"{p}: HTTP {e.code}")
if __name__=="__main__":
 while 1:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
  print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
 print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
