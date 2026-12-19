// Independent, solver-free reader of compact exhaustive-branch certificates.
// This program never chooses a branch. It checks every child required by
// the recorded case split, and insists that terminal records are contradictions.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
#include <string>
using namespace std;using ll=long long;const int N=288,T=37;using Mask=bitset<N>;
struct Box{Mask yes,maybe;vector<unsigned char> lower,upper;};
struct Potential{vector<ll>w,v;array<vector<int>,4> domains;vector<int> freeform,ranking;};
vector<Mask> sets;vector<vector<int>> idx;vector<int> plane;vector<Potential> potentials;
Mask third[N][N];array<pair<int,int>,N> XY;FILE*cert;long long sizeproof=0,leaves=0;
int pull(){unsigned char b[2];if(fread(b,1,2,cert)!=2){cerr<<"unexpected EOF after "<<sizeproof<<endl;abort();}sizeproof++;return b[0]+256*b[1];}
bool add(Box&b,int id){if(b.yes[id])return true;if(!b.maybe[id]||b.yes.count()>=T)return false;
 Mask disallowed;disallowed.set(id);
 for(size_t j=b.yes._Find_first();j<N;j=b.yes._Find_next(j))disallowed|=third[id][j];
 b.yes.set(id);b.maybe&=~disallowed;return true;
}
bool infer(Box&b){
 vector<int>degrees(sets.size()),poss(sets.size());
 while(true){
  const int selected=b.yes.count(),remaining=b.maybe.count();
  if(selected>T||selected+remaining<T)return false;
  auto origA=b.lower,origB=b.upper;
  int classesL[4]={},classesU[4]={};
  for(size_t i=0;i<sets.size();i++){
   degrees[i]=(sets[i]&b.yes).count();poss[i]=(sets[i]&b.maybe).count();
   b.lower[i]=max(int(b.lower[i]),degrees[i]);b.upper[i]=min(int(b.upper[i]),degrees[i]+poss[i]);
   if(b.lower[i]>b.upper[i])return false;
   int t=plane[i];if(t>=0){classesL[t]+=b.lower[i];classesU[t]+=b.upper[i];}
  }
  for(int t=0;t<4;t++)if(T<classesL[t]||T>classesU[t])return false;
  for(size_t i=0;i<sets.size();i++)if(plane[i]>=0){
   int t=plane[i],lo=b.lower[i],hi=b.upper[i];b.lower[i]=max(lo,T-classesU[t]+hi);b.upper[i]=min(hi,T-classesL[t]+lo);}
  Mask must,never;
  for(const auto&p:potentials){
   ll U=0,mid[4]={},qmid=0;
   // Independently evaluate the *re-centered inequality*: for G partition
   // of the board and any m, sum w_i n_i <= m*T + sum max((w_i-m)*l_i,(w_i-m)*u_i).
   // The choice of m affects pruning speed only, never logical validity.
   for(int t=0;t<4;t++){int quotas=T;for(int k:p.domains[t])quotas-=b.lower[k];if(quotas<0)return false;
    ll m=p.w[p.domains[t][0]];
    for(int k:p.domains[t]){
     if(!quotas)break;int z=min(quotas,b.upper[k]-b.lower[k]);if(z){m=p.w[k];quotas-=z;}}
    if(quotas)return false;mid[t]=m;U+=m*T;
   }
   for(size_t k=0;k<sets.size();k++){ll w=p.w[k]-(plane[k]<0?0:mid[plane[k]]);U+=w*(w>0?b.upper[k]:b.lower[k]);}
   int k=T-selected;qmid=p.v[p.ranking[0]];
   for(int j:p.ranking){if(!k)break;if(b.maybe[j]){qmid=p.v[j];k--;}}
   if(k)return false;U+=qmid*T;
   for(size_t i=b.yes._Find_first();i<N;i=b.yes._Find_next(i))U+=p.v[i]-qmid;
   for(size_t i=b.maybe._Find_first();i<N;i=b.maybe._Find_next(i))U+=max(0ll,p.v[i]-qmid);
   ll gap=U-T*1000000LL;if(gap<0)return false;
   for(size_t k=0;k<sets.size();k++){
    ll a=p.w[k]-(plane[k]<0?0:mid[plane[k]]);
    if(a>0 && a>gap)b.lower[k]=max(int(b.lower[k]),int(b.upper[k]-gap/a));
    if(a<0 && -a>gap)b.upper[k]=min(int(b.upper[k]),int(b.lower[k]+gap/(-a)));
    if(b.lower[k]>b.upper[k])return false;}
   for(size_t i=b.maybe._Find_first();i<N;i=b.maybe._Find_next(i)){ll a=p.v[i]-qmid;if(a>gap)must.set(i);if(-a>gap)never.set(i);}
  }
  for(size_t k=0;k<sets.size();k++){
   if(degrees[k]>b.upper[k]||degrees[k]+poss[k]<b.lower[k])return false;
   if(degrees[k]==b.upper[k])never|=(sets[k]&b.maybe);
   if(degrees[k]+poss[k]==b.lower[k])must|=(sets[k]&b.maybe);}
  if((must&never).any())return false;
  if(selected==T){if(must.any())return false;b.maybe.reset();return true;}
  if(selected+remaining==T)must=b.maybe;
  if((must|never).any()){
   b.maybe&=~never;for(size_t i=must._Find_first();i<N;i=must._Find_next(i))if(!add(b,i))return false;
  }else if(origA==b.lower && origB==b.upper)return true;
 }
}
void readproof(Box b){
 auto z=pull();bool ok=infer(b);
 if(!ok){assert(z==0);leaves++;return;}
 assert(z && b.yes.count()!=T);
 if(z>=32768){int i=z-32768;assert(i<N && b.maybe[i]);Box pos=b;if(add(pos,i))readproof(pos);else{assert(!pull());leaves++;}b.maybe.reset(i);readproof(b);return;}
 int k=z-1;assert(k>=0&&k<(int)sets.size());
 int l=b.lower[k]-(b.yes&sets[k]).count(),h=b.upper[k]-(b.yes&sets[k]).count();
 assert(1<=l&&l<=h&&h<=2);
 vector<int> live;for(int i:idx[k])if(b.maybe[i])live.push_back(i);assert(l<=(int)live.size());
 // Cover *all* allowed 1/2-point subsets, even if a member is immediately inconsistent.
 auto enter=[&](int a,int c){Box sub=b;if(!add(sub,a)||(c>=0&&!add(sub,c))){assert(!pull());leaves++;return;}
 sub.maybe&=~sets[k];readproof(sub);};
 for(size_t i=0;i<live.size();i++){if(l==1)enter(live[i],-1);if(h==2)for(size_t j=i+1;j<live.size();j++)enter(live[i],live[j]);}
}
int main(int argc,char**argv){
 assert(argc==6||argc==7&&string(argv[6])=="verified-box");bool bridge=argc==7;ifstream f(argv[1]);int h,nw;f>>h>>nw;assert(0<h&&h<10000&&nw>0);int y=atoi(argv[2]),a=atoi(argv[3]),b=atoi(argv[4]);
 assert(y>=2&&y<=20&&y%2==0&&0<a&&a<b&&b<=22&&!(a%2)&&!(b%2));
 int j=0;for(int x=0;x<24;x++)for(int v=x%2;v<24;v+=2)XY[j++]={x,v};assert(j==N);
 for(int i=0;i<N;i++)for(int j=0;j<i;j++){
  auto [x1,y1]=XY[i];auto[x2,y2]=XY[j];
  for(int u=0;u<N;u++){auto[x,y]=XY[u];if((x-x1)*(y2-y1)==(y-y1)*(x2-x1))third[i][j].set(u);}third[j][i]=third[i][j];}
 Box B;array<array<int,N>,4>part{};sets.resize(h);idx.resize(h);plane.resize(h);B.lower.resize(h);B.upper.resize(h);
 for(int k=0;k<h;k++){
  int t,l,u,m;f>>t>>l>>u>>m;assert(-1<=t&&t<4&&m>0&&m<=24);
  for(int v=0;v<m;v++){int i;f>>i;assert(0<=i&&i<N&&!sets[k][i]);sets[k].set(i);idx[k].push_back(i);if(t>=0)part[t][i]++;}
  // Validate every bound from the branch statement independently. Every group
  // is a collinear subset, hence capacity two; only the four edges have given lower bounds.
  if(m>=2){int i=idx[k][0],j=idx[k][1];assert((sets[k]&~third[i][j]).none());}
  auto coordinate=[&](int i){auto [x,v]=XY[i];return t==0?x:t==1?v:t==2?x-v:x+v;};
  if(t>=0){int v=coordinate(idx[k][0]);for(int i=0;i<N;i++)assert(sets[k][i]==(coordinate(i)==v));}
  int lmax=0,umin=2;if(t==0||t==1){int v=coordinate(idx[k][0]);if(v==0||v==23){lmax=2;if(t==0&&v==0)lmax=umin=1;}}
  assert(0<=l&&l<=u&&u<=2&&(bridge||l<=lmax&&u>=umin));plane[k]=t;B.lower[k]=l;B.upper[k]=u;
 }
 for(auto&t:part)for(int v:t)assert(v==1);
 for(int t=0;t<nw;t++){
  Potential p;p.v.assign(N,1000000);p.w.resize(h);
  for(int k=0;k<h;k++){f>>p.w[k];assert(llabs(p.w[k])<1000000000LL);for(int i:idx[k])p.v[i]-=p.w[k];if(plane[k]>=0)p.domains[plane[k]].push_back(k);}
  for(auto&F:p.domains)stable_sort(F.begin(),F.end(),[&](int a,int b){return p.w[a]>p.w[b];});p.ranking.resize(N);iota(p.ranking.begin(),p.ranking.end(),0);
  stable_sort(p.ranking.begin(),p.ranking.end(),[&](int a,int b){return p.v[a]>p.v[b];});potentials.push_back(p);}
 B.maybe.set();int z;f>>z;for(int j=0;j<z;j++){int i;f>>i;auto[x,v]=XY[i];assert(bridge||(x==0&&v!=y)||(v==0&&x!=a&&x!=b));B.maybe.reset(i);}
 f>>z;for(int j=0;j<z;j++){int i;f>>i;auto[x,v]=XY[i];assert(bridge||(x==0&&v==y)||(v==0&&(x==a||x==b)));assert(add(B,i));}
 assert(f.good());cert=fopen(argv[5],"rb");assert(cert);readproof(B);assert(fgetc(cert)==EOF);cout<<"VERIFIED "<<sizeproof<<" "<<leaves<<"\n";
}

