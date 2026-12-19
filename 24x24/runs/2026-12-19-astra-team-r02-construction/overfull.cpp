#include <algorithm>
#include <array>
#include <bitset>
#include <chrono>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <vector>
using namespace std;const int N=288;using P=pair<int,int>;struct L{vector<int> v;int q=0,w=1,m=0,cap=2;};
bool profileBias=false;
vector<L> lines; vector<int> inc[N],bad,bpos,border;int id[24][24],pairL[N][N],active[N],cool[N],plusc[N],minusc[N],hits[N];P pts[N];mt19937 rng;int raw,hard,best=999,roundbest,step,toplevel,cycle;long long moves;int regionBit[N];vector<int> regions, requiredLow;int maxOv(const vector<int>&z){int xs[21]={};for(int i:z)for(int k=0;k<(int)regions.size();k++)if(regionBit[i]>>k&1)xs[k]++;return *max_element(xs,xs+21);}vector<int> s;vector<vector<int>> bank;set<vector<int>> unique36;string prefix;
int rnd(int n){return rng()%n;}int f(int k,int m,int cap){if(k>cap)return (k-cap)*(k-cap);if(k<m)return (k-m)*(k-m);return 0;}int tr(int k){return k<3?0:k*(k-1)*(k-2)/6;}int trv(int k){return k<3?0:(k-1)*(k-2)/2;}
void badfix(int j,bool yes){if((bpos[j]>=0)==yes)return;if(yes){bpos[j]=bad.size();bad.push_back(j);}else{int k=bad.back();bad[bpos[j]]=k;bpos[k]=bpos[j];bad.pop_back();bpos[j]=-1;}}
void update(int j,int delta,int nw){L&l=lines[j];int k=l.q,k1=k+delta,m=l.m,w=l.w;int a=(f(k1+1,m,l.cap)-f(k1,m,l.cap))*nw-(f(k+1,m,l.cap)-f(k,m,l.cap))*w;
int b=(f(k1-1,m,l.cap)-f(k1,m,l.cap))*nw-(f(k-1,m,l.cap)-f(k,m,l.cap))*w;int h=l.cap==2?trv(k1)-trv(k):0;for(int v:l.v)plusc[v]+=a,minusc[v]+=b,hits[v]+=h;
if(l.cap==2)raw+=tr(k1)-tr(k);hard+=f(k1,m,l.cap)-f(k,m,l.cap);l.q=k1;l.w=nw;badfix(j,f(k1,m,l.cap)>0);}
void setv(int v,int d){active[v]=(d==1);for(int j:inc[v])update(j,d,lines[j].w);}
void init(){int n=0;for(int x=0;x<24;x++)for(int y=0;y<24;y++)if((x+y)%2==0){pts[n]={x,y};id[x][y]=n++;}map<array<int,3>,vector<int>> rows;fill(&pairL[0][0],&pairL[N-1][N-1]+1,-1);
for(int i=0;i<N;i++)for(int j=0;j<i;j++){auto[x,y]=pts[i];auto[u,v]=pts[j];int a=y-v,b=u-x,g=gcd(a,b);a/=g;b/=g;if(a<0||(a==0&&b<0))a=-a,b=-b;array<int,3> k={a,b,a*x+b*y};if(rows.count(k))continue;vector<int> t;for(int h=0;h<N;h++)if(a*pts[h].first+b*pts[h].second==k[2])t.push_back(h);rows[k]=t;if(t.size()<3)continue;
int r=lines.size();lines.push_back({t});for(int h:t){inc[h].push_back(r);for(int k:t)if(h!=k)pairL[h][k]=r;}if((b==0&&(x==0||x==23))||(a==0&&(y==0||y==23)))border.push_back(r);}if(lines.size()!=3519||border.size()!=4)abort();
bpos.assign(lines.size(),-1);}
void seed(const vector<int>&start,int noise){fill(active,active+N,0);fill(plusc,plusc+N,0);fill(minusc,minusc+N,0);fill(hits,hits+N,0);fill(cool,cool+N,0);bad.clear();fill(bpos.begin(),bpos.end(),-1);raw=hard=0;for(L&l:lines)l.m=0;for(int j:requiredLow)lines[j].m=1;int mode=(cycle/3)%5;if(mode){for(int j:border)lines[j].m=2;if(mode!=1)lines[border[rnd(4)]].m=1;}
for(int j=0;j<(int)lines.size();j++){L&l=lines[j];l.q=0;l.w=(l.cap==2?1:3);
if(profileBias&&j<3519){auto[x0,y0]=pts[l.v[0]];auto[x1,y1]=pts[l.v[1]];int dx=x1-x0,dy=y1-y0;if(dx==0||dy==0||abs(dx)==abs(dy))l.w=18;}
for(int i:l.v){plusc[i]+=l.w*(f(1,l.m,l.cap)-f(0,l.m,l.cap));minusc[i]+=l.w*(f(-1,l.m,l.cap)-f(0,l.m,l.cap));}hard+=f(0,l.m,l.cap);badfix(j,f(0,l.m,l.cap)>0);}
s=start;for(int v:s)setv(v,1);while(s.size()<38){int v=rnd(N);if(active[v])continue;s.push_back(v);setv(v,1);}for(int c=0;c<noise;c++){int h=rnd(s.size()),v=rnd(N);if(active[v])continue;setv(s[h],-1);setv(v,1);s[h]=v;}roundbest=raw;}
bool check(vector<int> z){for(int i=0;i<z.size();i++)for(int j=0;j<i;j++)for(int k=0;k<j;k++){auto[x,y]=pts[z[i]];auto[u,v]=pts[z[j]];auto[h,m]=pts[z[k]];if((u-x)*(m-y)==(h-x)*(v-y))return false;}return true;}
void save(string fname,const vector<int>&z){ofstream g(fname);for(int i:z)g<<pts[i].first<<" "<<pts[i].second<<"\n";}
void checkstate(){
 if(raw<best){
  best=raw;cout<<"NEW overfull triple count "<<best<<" moves "<<moves<<" cycle "<<cycle<<endl;
  save(prefix+".38near.txt",s);
 }
 if(raw<=12){
  for(int z:s)if(hits[z]==raw){
   vector<int> t=s;t.erase(find(t.begin(),t.end(),z));sort(t.begin(),t.end());
   if(t.size()!=37||!check(t))abort();
   save(prefix+".37.txt",t);cout<<"SAT by delete-one from overfull: "<<z<<endl;exit(0);
  }
  // Bank valid subsets of size 36 as occasional backbones; no claimed 37.
  if(raw<=5 && rnd(13)==0){
   for(int a:s)for(int b:s)if(a<b&&hits[a]+hits[b]>=raw){
    vector<int> t;for(int u:s)if(u!=a&&u!=b)t.push_back(u);
    sort(t.begin(),t.end());if(t.size()!=36||!check(t)||maxOv(t)>25||unique36.count(t))continue;
    if(unique36.size()<5000)unique36.insert(t);
    if(bank.size()<256){
      bank.push_back(t);if(bank.size()<41)save(prefix+".36."+to_string(bank.size())+".txt",t);
    }else bank[1+rnd(255)]=t;
   }
  }
 }
}
void advance(){int wl=bad[rnd(bad.size())];if(rnd(2)==0){int k=bad[rnd(bad.size())];if(lines[k].w>lines[wl].w)wl=k;}L &l=lines[wl];int i0=-1,v0=-1,opt=2147483647,hits0=0;bool tabu=rnd(13)!=0;
auto tryit=[&](int i,int v){if(tabu&&(cool[i]>step||cool[v]>step))return;int d=minusc[i]+plusc[v];int j=pairL[i][v];if(j>=0){L&t=lines[j];int k=t.q;d-=t.w*(f(k-1,t.m,t.cap)+f(k+1,t.m,t.cap)-2*f(k,t.m,t.cap));}unsigned mask=regionBit[i]&regionBit[v];while(mask){int k0=__builtin_ctz(mask);mask&=mask-1;L&t=lines[regions[k0]];int k=t.q;d-=t.w*(f(k-1,t.m,t.cap)+f(k+1,t.m,t.cap)-2*f(k,t.m,t.cap));}if(d<opt){opt=d;i0=i;v0=v;hits0=1;}else if(d==opt&&rnd(++hits0)==0){i0=i;v0=v;}};
if(l.q>l.cap){vector<int> cand;for(int i:l.v)if(active[i])cand.push_back(i);shuffle(cand.begin(),cand.end(),rng);if(rnd(4)!=0&&cand.size()>2)cand.resize(2);for(int i:cand)for(int v=0;v<N;v++)if(!active[v])tryit(i,v);}
else {for(int v:l.v)if(!active[v])for(int i:s)tryit(i,v);}
if(i0<0){for(int t=0;t<4096&&i0<0;t++){int i=s[rnd(s.size())],v=rnd(N);if(active[v])continue;tabu=false;tryit(i,v);}}
if(opt>=0&&rnd(13)<4){for(int j:bad){L&k=lines[j];update(j,0,k.w+1);} }
auto pos=find(s.begin(),s.end(),i0);if(pos==s.end()||v0<0)abort();setv(i0,-1);setv(v0,1);*pos=v0;cool[i0]=step+3+rnd(10);cool[v0]=step+2+rnd(4);}
using Bits=bitset<N>;
Bits geometric[3519],part[96],fullBoard,requiredEdge[4];
int rowOf[N][4],exc[N],price[96];
vector<int> exactSolution;
long long ejectAttempts=0,ejectNodes=0,ejectExhausted=0,ejectCutoff=0;
long long lowestCapacity=999;int maxAvailableRepair=0,localNodes=0;bool localAbort=false;
void initRepair(){
 static int aw[24]={80,63,48,35,24,15,8,3,0,0,0,0,0,0,0,0,3,8,15,24,35,48,63,80};
 static int sw[24]={0,0,0,26,48,66,80,93,106,118,126,130,130,126,118,106,93,80,66,48,26,0,0,0};
 static int dw[12]={117,115,109,99,85,72,60,44,24,0,0,0};
 for(int g=0;g<24;g++){price[g]=price[g+24]=aw[g];price[g+48]=sw[g];price[g+72]=g==23?0:dw[abs(g-11)];}
 for(int u=0;u<N;u++){
  auto[x,y]=pts[u];fullBoard.set(u);
  rowOf[u][0]=x;rowOf[u][1]=24+y;rowOf[u][2]=48+(x+y)/2;rowOf[u][3]=72+(x-y+22)/2;
  int p=0;for(int g:rowOf[u]){part[g].set(u);p+=price[g];}exc[u]=p-213;if(exc[u]<0)abort();
  if(x==0&&y!=2)requiredEdge[0].set(u);
  if(y==0&&x!=2)requiredEdge[1].set(u);
  if(x==23&&y!=21)requiredEdge[2].set(u);
  if(y==23&&x!=21)requiredEdge[3].set(u);
 }
 for(int i=0;i<3519;i++)for(int u:lines[i].v)geometric[i].set(u);
 int d=accumulate(price,price+96,0);if(d!=4023)abort();
}
const Bits &geo(int u,int v){static Bits none;int k=pairL[u][v];return k<0?none:geometric[k];}
struct Trade {array<int,4> p,m;};
vector<Trade> trades;
vector<pair<int,bool>> tIncident[N];
long long tradeCalls=0,tradeAccepted=0,tradeNegative=0,tradeFeasible=0;
int testTicks=0,tStamp[8192],tDelta[8192];
void initTrades(){
 set<pair<array<int,4>,array<int,4>>> all;const int perm[4]={1,0,3,2};
 for(int a=-22;a<=22;a++)for(int b=-22;b<=22;b++){
   if(!a||!b||a==b||a==-b||(a+b)%2||abs(a)+abs(b)>23)continue;
   array<int,4>X={0,b-a,b,-a},Y={0,a+b,a,b};
   int loX=-*min_element(X.begin(),X.end()),hiX=23-*max_element(X.begin(),X.end());
   int loY=-*min_element(Y.begin(),Y.end()),hiY=23-*max_element(Y.begin(),Y.end());
   for(int tx=loX;tx<=hiX;tx++)for(int ty=loY;ty<=hiY;ty++)if((tx+ty)%2==0){
    array<int,4> p,m;for(int i=0;i<4;i++){p[i]=id[tx+X[i]][ty+Y[i]];m[i]=id[tx+X[i]][ty+Y[perm[i]]];}
    sort(p.begin(),p.end());sort(m.begin(),m.end());if(p>m)swap(p,m);
    if(all.insert({p,m}).second)trades.push_back({p,m});
   }
 }
 if(trades.size()!=2420)abort();
 for(int j=0;j<trades.size();j++){
  int balance[96]={};for(int u:trades[j].p){tIncident[u].push_back({j,true});for(int k:rowOf[u])balance[k]++;}
  for(int u:trades[j].m){tIncident[u].push_back({j,false});for(int k:rowOf[u])balance[k]--;}
  if(any_of(begin(balance),end(balance),[](int v){return v!=0;}))abort();
 }
 cout<<"all four-direction 4-exchanges loaded "<<trades.size()<<endl;
}
int bestProjection=999;
void saveProjectionCandidate(){
 if(raw>=bestProjection)return;
 int h[96]={};for(int u:s)for(int g:rowOf[u])if(++h[g]>2)return;
 bestProjection=raw;save(prefix+".profile.txt",s);
 cout<<"NEW four-direction candidate triples "<<raw<<" moves "<<moves<<endl;
}
bool tryTrade(bool allowWorsen){
 tradeCalls++;
 // Offer trades which remove a point of an unsatisfied geometric line.
 int pt=-1;
 for(int i=0;i<8;i++){const auto &l=lines[bad[rnd(bad.size())]];if(l.q<=l.cap||l.cap!=2)continue;
  for(int h=0;h<8;h++){int v=l.v[rnd(l.v.size())];if(active[v]){pt=v;break;}}if(pt!=-1)break;}
 if(pt<0)pt=s[rnd(s.size())];
 int best=99999,bestIndex=-1;bool side=false;
 for(auto [t,remP]:tIncident[pt]){
  const auto &A=remP?trades[t].p:trades[t].m;
  const auto &B=remP?trades[t].m:trades[t].p;
  if(!all_of(A.begin(),A.end(),[](int u){return active[u];})||!none_of(B.begin(),B.end(),[](int u){return active[u];}))continue;
  tradeFeasible++;
  vector<int> used;++testTicks;auto put=[&](int j,int d){if(tStamp[j]!=testTicks){used.push_back(j);tStamp[j]=testTicks;tDelta[j]=0;}tDelta[j]+=d;};
  for(int u:A)for(int j:inc[u])put(j,-1);
  for(int u:B)for(int j:inc[u])put(j,1);
  int delta=0;for(int j:used){L &l=lines[j];if(tDelta[j])delta+=l.w*(f(l.q+tDelta[j],l.m,l.cap)-f(l.q,l.m,l.cap));}
  if(delta<best||(delta==best&&rnd(2)==0)){best=delta;bestIndex=t;side=remP;}
 }
 if(bestIndex<0||best>(allowWorsen?3:0))return false;
 tradeAccepted++;tradeNegative+=(best<0);
 const auto &A=side?trades[bestIndex].p:trades[bestIndex].m;
 const auto &B=side?trades[bestIndex].m:trades[bestIndex].p;
 for(int u:A){setv(u,-1);s.erase(find(s.begin(),s.end(),u));cool[u]=step;}
 for(int u:B){setv(u,1);s.push_back(u);cool[u]=step;}
 return true;
}
#include "compound_trades.hpp"

bool projectionLower(const Bits &b,const array<int,96>&occ,int sum,int need){
 int mn[96],sec[96],z=4*sum;
 fill(mn,mn+96,10000000);fill(sec,sec+96,10000000);
 for(int u=b._Find_first();u<N;u=b._Find_next(u))for(int g:rowOf[u]){
   int v=exc[u]-4*price[g];if(v<mn[g]){sec[g]=mn[g];mn[g]=v;}else sec[g]=min(sec[g],v);
 }
 for(int g=0;g<96;g++)z+=4*price[g]*(2-occ[g]);
 for(int f=0;f<4;f++){
  vector<int> L;for(int g=f*24;g<(f+1)*24;g++){
   int k=2-occ[g];if(k>=1&&mn[g]<10000000)L.push_back(mn[g]);if(k==2&&sec[g]<10000000)L.push_back(sec[g]);
  }
  if(L.size()<need)return false;
  sort(L.begin(),L.end());z+=accumulate(L.begin(),L.begin()+need,0);
 }
 return z<=660;
}
// A colour class here is a set of mutually incompatible available cells:
 // choosing two would align with some already-retained cell.
bool compatibilityColourBound(Bits B,int need,const Bits* rootBlock){
 int c=0;
 while(B.any()){
  if(++c>=need)return true;
  Bits U=B;
  for(int z=U._Find_first();z<N;z=U._Find_first()){
   B.reset(z);U.reset(z);U&=rootBlock[z];
  }
 }
 return false;
}
bool fillRepair(const vector<int>&kept, vector<int>&aux, array<int,96>&occ,int sum,Bits b, const Bits* rootBlock, const vector<int>&hint, int lim){
 int need=37-kept.size()-aux.size();
 if(need==0){exactSolution=kept;exactSolution.insert(exactSolution.end(),aux.begin(),aux.end());if(!check(exactSolution))abort();return true;}
 if(++localNodes>lim){localAbort=true;return false;}
 if(b.count()<need)return false;
 if((aux.size()<3||localNodes%5==1)&&!projectionLower(b,occ,sum,need))return false;
 if(need>=5&&(aux.size()<2||localNodes%7==1)&&!compatibilityColourBound(b,need,rootBlock))return false;
 int cap[96],total[4]={},lower=0; bool restart;
 do{restart=false;fill(total,total+4,0);lower=sum;
 for(int g=0;g<96;g++){int m=min(2,occ[g]+(int)(b&part[g]).count());cap[g]=m-occ[g];total[g/24]+=cap[g];lower+=price[g]*(2-m);}
 if(lower>165||*min_element(total,total+4)<need)return false;
 int slack=165-lower;
 for(int v=b._Find_first();v<N;v=b._Find_next(v))if(exc[v]>slack){b.reset(v);restart=true;}
 }while(restart);
 Bits focus=b;int row=999,slack=165-lower;
 for(int g=0;g<96;g++){
   int m=min(2,occ[g]+cap[g]);
   if(price[g] && m-occ[g] > slack/price[g]){
    Bits gq=b&part[g];int c=gq.count();if(!c)return false;
    if(c<row){row=c;focus=gq;}
   }
 }
 // Branch on a cell of a line that needs a point (or a best-scoring global cell).
 int take=-1,score=-1000000;for(int u=focus._Find_first();u<N;u=focus._Find_next(u)){
   int p=-exc[u]*3 + hint[u];
   for(int g:rowOf[u])p+=min(25,price[g])*(occ[g]==0?3:2)/(1+(int)(b&part[g]).count());
   if(p>score){score=p;take=u;}
 }
 if(take<0)return false;
 Bits next=b & ~rootBlock[take];
 for(int u:aux)next&=~geo(u,take);
 int other=(take==id[0][0]?id[23][23]:take==id[23][23]?id[0][0]:-1);
 if(other>=0)next.reset(other);
 next.reset(take);b.reset(take);bool ok=true;
 for(int g:rowOf[take])if(++occ[g]>2)ok=false;
 if(ok){
   aux.push_back(take);if(fillRepair(kept,aux,occ,sum+exc[take],next,rootBlock,hint,lim))return true;aux.pop_back();
 }
 for(int g:rowOf[take])occ[g]--;
 if(localAbort)return false;
 return fillRepair(kept,aux,occ,sum,b,rootBlock,hint,lim);
}
bool repair(int dd,int lim,bool warp){
 ejectAttempts++;
 // Start from a full, possibly invalid trial, and break every bad line.
 vector<int> K=s;
 while(true){
  array<int,N> value{};bool bad=false;
  for(int i=0;i<3519;i++)if(lines[i].q>=3){
   int occ=0;for(int u:K)occ+=geometric[i][u];if(occ>2){bad=true;for(int u:K)if(geometric[i][u])value[u]+=1+(occ-3);}
  }
  if(!bad)break;
  int mx=-1;for(int j=0;j<K.size();j++)if(value[K[j]]&&(mx<0||value[K[j]]*8+rnd(8)>value[K[mx]]*8+rnd(8)))mx=j;
  if(mx<0)abort();K.erase(K.begin()+mx);
 }
 // Break more cells than in round one, and do not restrict newly introduced points to the seed.
 while(K.size()>37-dd)K.erase(K.begin()+rnd(K.size()));
 if(K.size()<15)return false;
 Bits b=fullBoard;int sum=0;array<int,96> occ{};bool corner0=false,corner1=false;
 for(int u:K){b.reset(u);sum+=exc[u];corner0|=u==id[0][0];corner1|=u==id[23][23];for(int g:rowOf[u])occ[g]++;}
 if(corner0&&corner1)return false;
 if(corner0)b.reset(id[23][23]);if(corner1)b.reset(id[0][0]);
 if(sum>165)return false;
 for(int i=0;i<K.size();i++)for(int j=0;j<i;j++)b&=~geo(K[i],K[j]);
 if(active[id[0][0]]&&active[id[23][23]] && rnd(2)==0){if(!corner0&&!corner1)b.reset(rnd(2)?id[0][0]:id[23][23]);}
 maxAvailableRepair=max(maxAvailableRepair,(int)b.count());
 if(b.count()<37-K.size())return false;
 Bits cached[N]; vector<int> hint(N);for(int u=b._Find_first();u<N;u=b._Find_next(u)){for(int v:K)cached[u]|=geo(u,v);hint[u]=(warp?16:0)*active[u]+rnd(53);}
 vector<int> aux;localNodes=0;localAbort=false;
 bool result=fillRepair(K,aux,occ,sum,b,cached,hint,lim);
 ejectNodes+=localNodes;if(localAbort)ejectCutoff++;else ejectExhausted++;
 if(result){
  if(exactSolution.size()!=37||!check(exactSolution))abort();save(prefix+".37.txt",exactSolution);
  cout<<"SAT via exact repair retained "<<K.size()<<" nodes "<<localNodes<<" attempts "<<ejectAttempts<<endl;
 }
 return result;
}
int evaluate37(const vector<int>&s0){
 if(s0.size()!=37)abort();int q=0;
 for(int k=2;k<37;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++){
  auto[x,y]=pts[s0[i]];auto[u,v]=pts[s0[j]];auto[a,b]=pts[s0[k]];
  q+=(u-x)*(b-y)==(a-x)*(v-y);
 }
 return q;
}
void compoundFibre(const vector<vector<int>>&profiles,int maxStates,int sec){
 using Timer=chrono::steady_clock;
 auto finish=Timer::now()+chrono::seconds(sec);
 vector<pair<Bits,Bits>> tpl;tpl.reserve(trades.size()+t6.size());
 auto add=[&](auto &t){Bits A,B;for(int u:t.p)A.set(u);for(int u:t.m)B.set(u);tpl.push_back({A,B});};
 for(auto &t:trades)add(t);for(auto &t:t6)add(t);
 for(int r=0;r<profiles.size();r++){
  int occ[96]={};bool ok=true;Bits start;
  for(int u:profiles[r]){start.set(u);for(int g:rowOf[u])if(++occ[g]>2)ok=false;}
  if(!ok||start.count()!=37)continue;
  vector<Bits> Q={start};set<string> done={start.to_string()};int head=0,best=999;
  long long edge=0;map<int,int> histogram;
  for(;head<Q.size()&&head<maxStates&&Timer::now()<finish;head++){
   Bits s0=Q[head];vector<int> P;for(int u=s0._Find_first();u<N;u=s0._Find_next(u))P.push_back(u);
   int n=evaluate37(P);histogram[n]++;
   if(n<best){best=n;save(prefix+".compound-near-"+to_string(r+1)+".txt",P);}
   if(n==0){if(!check(P))abort();save(prefix+".37.txt",P);cout<<"SAT via compound component "<<r+1<<" after "<<head+1<<" states"<<endl;exit(0);}
   for(auto &[A,B]:tpl){
    if(((A&s0)==A && (B&s0).none())||((B&s0)==B && (A&s0).none())){
     edge++;Bits T=s0^A^B;string k=T.to_string();
     if(done.insert(k).second)Q.push_back(T);
    }
   }
  }
  cout<<"COMPOUND-COMPONENT "<<r+1<<" status "<<(head==Q.size()?"EXHAUSTED":"UNKNOWN")
      <<" reached "<<Q.size()<<" visited "<<head<<" best "<<best<<" directed-edges "<<edge<<" hist";
  for(auto [q,h]:histogram)cout<<" "<<q<<":"<<h;cout<<endl;
  if(Timer::now()>=finish)break;
 }
}
int main(int argc,char**argv){prefix=argv[2];rng.seed(stoul(argv[3]));int sec=stoi(argv[4]);profileBias=getenv("R02_PROFILE_BIAS")!=nullptr;init();initRepair();initTrades();initCompoundTrades();ifstream in(argv[1]);int x,y;vector<int> t;while(in>>x>>y)t.push_back(id[x][y]);if(t.size()!=36||!check(t))abort();sort(t.begin(),t.end());vector<vector<int>> refs={t};ifstream base2(argv[5]);vector<int> t2;while(base2>>x>>y)t2.push_back(id[x][y]);if(t2.size()!=36||!check(t2))abort();sort(t2.begin(),t2.end());refs.push_back(t2);
for(int f=6;f<=7;f++){ifstream ib(argv[f]);vector<int>b;while(ib>>x>>y)b.push_back(id[x][y]);if(b.size()!=36||!check(b))abort();sort(b.begin(),b.end());refs.push_back(b);}for(int h=0;h<4;h++){unique36.insert(refs[h]);bank.push_back(refs[h]);for(int k=0;k<4;k++){L a;a.cap=h?25:24;for(int u:refs[h]){auto[x,y]=pts[u];if(k&1)swap(x,y);if(k&2)x=23-x,y=23-y;int b=id[x][y];a.v.push_back(b);regionBit[b]|=1<<(4*h+k);inc[b].push_back(lines.size());}regions.push_back(lines.size());lines.push_back(a);}}
{L cr;cr.cap=1;cr.v={id[0][0],id[23][23]};int ix=regions.size();for(int q:cr.v){regionBit[q]|=1<<ix;inc[q].push_back(lines.size());}regions.push_back(lines.size());lines.push_back(cr);}
for(int k=0;k<4;k++){L a;a.cap=24;int ix=regions.size();for(int h=0;h<24;h+=2)if(h!=2){int x=0,y=h;if(k&1)swap(x,y);if(k&2)x=23-x,y=23-y;int q=id[x][y];a.v.push_back(q);regionBit[q]|=1<<ix;inc[q].push_back(lines.size());}requiredLow.push_back(lines.size());regions.push_back(lines.size());lines.push_back(a);}
vector<vector<int>> profiles;
for(int f=8;f<argc;f++){ifstream seedFile(argv[f]);vector<int> z;while(seedFile>>x>>y)z.push_back(id[x][y]);if((z.size()<34||z.size()>37)||(z.size()<37&&!check(z)))abort();sort(z.begin(),z.end());bank.push_back(z);
 if(string(argv[f]).find(".profile.")!=string::npos)profiles.push_back(z);}
bpos.resize(lines.size(),-1);
compoundFibre(profiles,600,45);
auto st=chrono::steady_clock::now(),last=st;long long lastBest=0;for(cycle=1;;cycle++){vector<int> src=bank[rnd(bank.size())];if(cycle%9<=2)src.clear();seed(src,maxOv(src)>25?11+rnd(20):rnd(19));int count=12000+rnd(18000),stall=0;for(step=1;step<=count;step++){checkstate();if(raw<=14&&step>350&&(moves%17==0)&&rnd(raw<=4?9:raw<=7?27:69)==0){int md=profileBias?(9+rnd(8)):(12+rnd(11));if(repair(md,550+190*(23-md),cycle%2))return 0;}if(!(raw<=10 && (moves%101==0|| (stall>650&&moves%29==0)) && tryTrade(stall>1400)) && !(profileBias&&raw<=12&&stall>300&&moves%113==0&&tryTrade6(stall>1400)))advance();moves++;if(raw<roundbest){roundbest=raw;stall=0;}else stall++;if(stall>2500&&rnd(10)==0){vector<int> curr=s;seed(curr,4+rnd(12));roundbest=raw;stall=0;}
if(!(moves%1024)){auto now=chrono::steady_clock::now();if(chrono::duration<double>(now-last).count()>60){cout<<"progress seconds "<<chrono::duration<double>(now-st).count()<<" moves "<<moves<<" cycle "<<cycle<<" best "<<best<<" 36-bank "<<unique36.size()<<" repair-attempted "<<ejectAttempts<<" repair-tree-nodes "<<ejectNodes<<" repair-trees-exhausted "<<ejectExhausted<<" repair-trees-capped "<<ejectCutoff<<" repair-max-eligible "<<maxAvailableRepair<<" trade-calls "<<tradeCalls<<" trade-feasible "<<tradeFeasible<<" trade-accepted "<<tradeAccepted<<" trade-improving "<<tradeNegative<<" compound-calls "<<trade6Trials<<" compound-feasible "<<trade6Feasible<<" compound-accepted "<<trade6Accepted<<endl;last=now;}if(chrono::duration<double>(now-st).count()>=sec){cout<<"END moves "<<moves<<" best "<<best<<" 36-bank "<<unique36.size()<<" repair-attempted "<<ejectAttempts<<" repair-tree-nodes "<<ejectNodes<<" repair-trees-exhausted "<<ejectExhausted<<" repair-trees-capped "<<ejectCutoff<<" repair-max-eligible "<<maxAvailableRepair<<" trade-calls "<<tradeCalls<<" trade-feasible "<<tradeFeasible<<" trade-accepted "<<tradeAccepted<<" trade-improving "<<tradeNegative<<" compound-calls "<<trade6Trials<<" compound-feasible "<<trade6Feasible<<" compound-accepted "<<trade6Accepted<<endl;return 0;}}}}}
