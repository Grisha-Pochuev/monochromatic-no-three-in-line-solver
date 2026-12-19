// Exact feasibility verifier/searcher for 37 in a boundary profile of the 24x24 board.
// Recompute from scratch; no floating point, no optimizer, no symmetry pruning.
// Use one normalized colour, all 3519 lines by fast pair conflicts, plus
// any auxiliary integer duals (arbitrary signed vectors are sound).
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
#include <cassert>
using namespace std;
using i64=long long;constexpr int n=288,T=37,D=5;
struct B { array<uint64_t,D>a{};void add(int i){a[i>>6]|=1ull<<(i&63);}void drop(int i){a[i>>6]&=~(1ull<<(i&63));}bool has(int i)const{return a[i>>6]>>(i&63)&1;}
 int cnt()const{int s=0;for(auto u:a)s+=popcount(u);return s;}
 int both(const B&v)const{int s=0;for(int z=0;z<D;z++)s+=popcount(a[z]&v.a[z]);return s;}
 void sub(const B&v){for(int z=0;z<D;z++)a[z]&=~v.a[z];}
 int pop(){for(int z=0;z<D;z++)if(a[z]){int k=countr_zero(a[z]);a[z]&=a[z]-1;return 64*z+k;}return -1;}};
B triples[n][n];int X[n],Y[n],K;vector<B> masks;vector<vector<int>>groups;vector<int> fam;
struct W{vector<i64> g,c;array<vector<int>,4>og;vector<int> oc,off;};vector<W> weights;
struct State { B chosen,avail;array<int,T> ids{};int sz=0;vector<uint8_t> lo,hi;};
long long nodes=0,limit=0;int depthmax=0;bool halted=false,hit=false;FILE*out=nullptr;unsigned long long digest=1469598103934665603ull;
void emit(int v){digest^=v;digest*=1099511628211ull;if(out){uint16_t w=v;fwrite(&w,2,1,out);}}
bool mark(State&s,int i){
 if(s.chosen.has(i))return true;if(!s.avail.has(i)||s.sz==T)return false;
 s.chosen.add(i);s.avail.drop(i);for(int j=0;j<s.sz;j++)s.avail.sub(triples[i][s.ids[j]]);
 s.ids[s.sz++]=i;return true;
}
bool shrink(State&s){
 int h=K;vector<int>sc(h),ac(h);vector<uint8_t>startL,startU;vector<i64>adj(h);int avail=0;
 for(;;){
  if(s.sz>T||(avail=s.avail.cnt())+s.sz<T)return false;
  startL=s.lo;startU=s.hi;B must,ban;int minf[4]={},maxf[4]={};
  for(int k=0;k<K;k++){
   sc[k]=masks[k].both(s.chosen);ac[k]=masks[k].both(s.avail);
   s.lo[k]=max(int(s.lo[k]),sc[k]);s.hi[k]=min(int(s.hi[k]),sc[k]+ac[k]);if(s.lo[k]>s.hi[k])return false;
   if(fam[k]>=0){minf[fam[k]]+=s.lo[k];maxf[fam[k]]+=s.hi[k];}
  }
  for(int f=0;f<4;f++)if(minf[f]>T||maxf[f]<T)return false;
  for(int k=0;k<K;k++)if(fam[k]>=0){int l=s.lo[k],u=s.hi[k];s.lo[k]=max(l,T-(maxf[fam[k]]-u));s.hi[k]=min(u,T-(minf[fam[k]]-l));}
  for(const W&w:weights){
   i64 ub=0;array<i64,4>shift{};int need=T-s.sz;
   for(int f=0;f<4;f++){
    int q=T;for(int k:w.og[f]){q-=s.lo[k];ub+=w.g[k]*s.lo[k];}
    if(q<0)return false;i64 pivot=w.og[f].empty()?0:w.g[w.og[f][0]];
    for(int k:w.og[f]){if(q<=0)break;int cap=s.hi[k]-s.lo[k];int take=min(q,cap);if(take>0){ub+=take*w.g[k];q-=take;pivot=w.g[k];}}
    if(q)return false;shift[f]=pivot;
   }
   for(int k:w.off)ub+=w.g[k]*(w.g[k]>0?s.hi[k]:s.lo[k]);
   for(int j=0;j<s.sz;j++)ub+=w.c[s.ids[j]];
   i64 pivot=w.c[w.oc.front()];
   for(int i:w.oc){if(need==0)break;if(s.avail.has(i)){ub+=w.c[i];need--;pivot=w.c[i];}}
   if(need>0)return false;i64 slack=ub-1000000LL*T;if(slack<0)return false;
   // For F partitions or cells, subtract the marginal optimum coefficient
   // (normalization sum n_k=37); replacing a used slot cannot cost less than |coef-pivot|.
   for(int k=0;k<K;k++){
    i64 v=w.g[k]-(fam[k]<0?0:shift[fam[k]]);
    if(v>slack)s.lo[k]=max<int>(s.lo[k],int(s.hi[k]-slack/v));
    else if(v< -slack)s.hi[k]=min<int>(s.hi[k],int(s.lo[k]+slack/(-v)));
    if(s.lo[k]>s.hi[k])return false;
   }
   for(int i:w.oc){
    if(w.c[i]-pivot>slack){if(s.avail.has(i))must.add(i);}
    else if(pivot-w.c[i]>slack){if(s.avail.has(i))ban.add(i);}
   }
  }
  for(int k=0;k<K;k++){
   if(sc[k]>s.hi[k]||sc[k]+ac[k]<s.lo[k])return false;
   if(sc[k]==s.hi[k])for(int j:groups[k])if(s.avail.has(j))ban.add(j);
   if(sc[k]+ac[k]==s.lo[k])for(int j:groups[k])if(s.avail.has(j))must.add(j);
  }
  if(must.both(ban))return false;
  if(s.sz==T){if(must.cnt())return false;s.avail=B{};return true;}
  if(avail+s.sz==T)must=s.avail;
  if(must.cnt()||ban.cnt()){
   s.avail.sub(ban);int i;while((i=must.pop())>=0)if(!mark(s,i))return false;continue;
  }
  if(startL!=s.lo||startU!=s.hi)continue;
  return true;
 }
}
void dfs(State s,int dep){
 if(halted||hit)return;if(++nodes>limit){halted=true;return;}depthmax=max(depthmax,dep);
 if(!shrink(s)){emit(0);return;}
 if(s.sz==T){cout<<"WITNESS";for(int i=0;i<T;i++)cout<<" "<<X[s.ids[i]]<<","<<Y[s.ids[i]];cout<<endl;hit=true;return;}
 int best=1000000,grp=-1;
 for(int k=0;k<K;k++){int a=masks[k].both(s.chosen),f=masks[k].both(s.avail),l=s.lo[k]-a,u=s.hi[k]-a;
  if(!f||l<=0)continue;int m=(l==1?f:0)+(u>=2?f*(f-1)/2:0);if(m<best){best=m;grp=k;}}
 if(grp==-1||best>100){int pick=-1,score=-1;for(int i=0;i<n;i++)if(s.avail.has(i)){
   int p=0;for(int k=0;k<K;k++)if(s.lo[k]>0&&masks[k].has(i))p+=s.lo[k];if(p>score){pick=i;score=p;}}
  assert(pick>=0);emit(32768+pick);State u=s;if(mark(u,pick))dfs(u,dep+1);else emit(0);
  s.avail.drop(pick);dfs(s,dep+1);return;
 }
 emit(1+grp);
 vector<int> free;for(int i:groups[grp])if(s.avail.has(i))free.push_back(i);int selected=masks[grp].both(s.chosen);int l=s.lo[grp]-selected,u=s.hi[grp]-selected;
 for(size_t i=0;i<free.size();i++){
  if(l<=1){State z=s;if(mark(z,free[i])){z.avail.sub(masks[grp]);dfs(z,dep+1);}else emit(0);}
  if(u==2)for(size_t j=i+1;j<free.size();j++){
   State z=s;if(mark(z,free[i])&&mark(z,free[j])){z.avail.sub(masks[grp]);dfs(z,dep+1);}else emit(0);
   if(hit||halted)return;
  }
  if(hit||halted)return;
 }
}
int main(int argc,char**argv){
 assert(argc>=3);ifstream f(argv[1]);int nw;f>>K>>nw;assert(K>0&&K<2000&&nw>0);int p=0;
 for(int x=0;x<24;x++)for(int y=x%2;y<24;y+=2)X[p]=x,Y[p++]=y;assert(p==n);
 for(int i=0;i<n;i++)for(int j=0;j<i;j++){for(int k=0;k<n;k++)if((X[j]-X[i])*(Y[k]-Y[i])==(X[k]-X[i])*(Y[j]-Y[i]))triples[i][j].add(k);triples[j][i]=triples[i][j];}
 groups.resize(K);masks.resize(K);fam.resize(K);State s;s.lo.resize(K);s.hi.resize(K);
 for(int k=0;k<K;k++){int g,a,b,len,i;f>>g>>a>>b>>len;assert(-1<=g&&g<4&&0<=a&&a<=b&&b<=2);fam[k]=g;s.lo[k]=a;s.hi[k]=b;
  for(int j=0;j<len;j++){f>>i;assert(0<=i&&i<n);groups[k].push_back(i);masks[k].add(i);}}
 for(int t=0;t<nw;t++){W w;w.g.resize(K);w.c.assign(n,1000000);w.oc.resize(n);iota(w.oc.begin(),w.oc.end(),0);
  for(int k=0;k<K;k++){f>>w.g[k];assert(abs(w.g[k])<=1000000000LL);for(int i:groups[k])w.c[i]-=w.g[k];
   if(fam[k]>=0)w.og[fam[k]].push_back(k);else if(w.g[k])w.off.push_back(k);}
  for(auto&ord:w.og)stable_sort(ord.begin(),ord.end(),[&](int a,int b){return w.g[a]>w.g[b];});
  stable_sort(w.oc.begin(),w.oc.end(),[&](int a,int b){return w.c[a]>w.c[b];});weights.push_back(w);}
 for(int i=0;i<n;i++)s.avail.add(i);int z,k;f>>k;for(int i=0;i<k;i++){f>>z;s.avail.drop(z);}
 f>>k;for(int i=0;i<k;i++){f>>z;if(!mark(s,z)){cout<<"invalid input"<<endl;return 2;}}assert(f.good());
 limit=atoll(argv[2]);if(argc>=4){out=fopen(argv[3],"wb");assert(out);}double t=clock();dfs(s,0);
 if(out)fclose(out);cout<<(hit?"SAT":halted?"UNKNOWN":"CLOSED")<<" "<<nodes<<" "<<depthmax<<" "<<digest<<" "<<(clock()-t)/CLOCKS_PER_SEC<<"\n";return 0;
}

