// R08: exact d=10 only, disjoint first-exterior windows, joint packing and graph-local DP.
#define main r07_reverse_driver_unused
#include "../2026-12-19-astra-team-r07-construction/reverse_repair.cpp"
#undef main
#include <cassert>
#include <random>
namespace r08 {
using B=std::bitset<251>;
constexpr int n=37;
constexpr M FULL37=(1ull<<37)-1;
constexpr int SZ=512;
struct Entry {M key=0;uint64_t epoch=0;bool result=false;};
std::array<Entry,SZ> memo{};
uint64_t stamp=0;
long long calls=0,cachehits=0,packprunes=0,forcedAdds=0,subtrees=0;
M T[2]={};
std::chrono::steady_clock::time_point deadline8;
bool capped8=false;
M bit8(int i){return 1ull<<i;}
int packing(const Graph& a,M active,bool backward=false){
 int k=0;
 while(active){
  int i=backward?63-__builtin_clzll(active):fst(active);
  active&=~bit8(i);M z=a.g[i]&active;
  if(z){active&=~bit8(backward?63-__builtin_clzll(z):fst(z));++k;}
 }
 return k;
}
bool fastvc(const Graph&a,M live,int budget,M*sol){
 ++calls;
 if(budget<0)return false;
 M key=(live<<4)|static_cast<unsigned>(budget);
 size_t slot=(key^(key>>17)^(key>>31))&(SZ-1);
 auto old=memo[slot];
 if(!sol&&old.epoch==stamp&&old.key==key){++cachehits;return old.result;}
 auto finish=[&](bool v){if(!sol)memo[slot]={key,stamp,v};return v;};
 int u=-1,big=0;
 for(M rest=live;rest;rest&=rest-1){
  int i=fst(rest),degree=pc(a.g[i]&live);
  if(degree>big){big=degree;u=i;}
 }
 if(!big){if(sol)*sol=0;return finish(true);}
 if(!budget||packing(a,live)>budget)return finish(false);
 M p=bit8(u),tail=0;
 if(fastvc(a,live&~p,budget-1,sol?&tail:nullptr)){
  if(sol)*sol=p|tail;return finish(true);
 }
 M nbr=a.g[u]&live;
 if(pc(nbr)<=budget&&fastvc(a,live&~(p|nbr),budget-pc(nbr),sol?&tail:nullptr)){
  if(sol)*sol=nbr|tail;return finish(true);
 }
 return finish(false);
}
bool may(const Graph&a,M forced,int allowance,M*sol=nullptr){
 if(pc(forced)>allowance)return false;
 while(true){
  M live=FULL37&~forced;int rem=allowance-pc(forced);int high=-1;
  for(M f=live;f;f&=f-1){int j=fst(f);if(pc(a.g[j]&live)>rem){high=j;break;}}
  if(high<0)break;
  forced|=bit8(high);++forcedAdds;
  if(pc(forced)>allowance)return false;
 }
 M live=FULL37&~forced;
 M a0=(forced&T[0])?0:T[0],a1=(forced&T[1])?0:T[1];
 M independent=live&~(a0|a1);
 int rem=allowance-pc(forced);
 int bound0=(a0!=0)+(a1!=0);
 int bound=bound0+std::max(packing(a,independent),packing(a,independent,true));
 if(bound>rem){++packprunes;return false;}
 uint64_t k=++stamp;assert(k!=0);
 auto opt1=a0?a0:bit8(63);auto opt2=a1?a1:bit8(63);
 for(M A=opt1;A;A&=A-1)for(M B=opt2;B;B&=B-1){
   M hits=(bit8(fst(A))|bit8(fst(B)))&FULL37,tail=0;
   if(fastvc(a,live&~hits,rem-pc(hits),sol?&tail:nullptr)){
    if(sol)*sol=forced|hits|tail;
    return true;
   }
 }
 return false;
}
bool wellformed(const Graph&a,M f,int cut,M answer){
 if(pc(answer)>cut||((f&answer)!=f)||!(T[0]&answer)||!(T[1]&answer))return false;
 for(int i=0;i<n;i++)if(!(answer&bit8(i))&&(a.g[i]&~answer))return false;
 return true;
}
void fixture(){
 std::mt19937 gen(20261360);
 T[0]=7;T[1]=56;
 unsigned long long cases=0,positive=0;
 for(int trial=0;trial<1000;trial++){
  int v=6+gen()%6;Graph a;
  for(int j=0;j<v;j++)for(int i=0;i<j;i++)if(gen()%5<2)a.edge(i,j);
  M F=0;for(int i=0;i<v;i++)if(gen()%6==0)F|=bit8(i);
  int lower=v+1;
  for(M x=0;x<(1ull<<v);x++)if(pc(x)<lower&&wellformed(a,F,v,x))lower=pc(x);
  for(int budget=0;budget<=v;budget++){
    bool z=may(a,F,budget,nullptr);
    M h=0;bool y=may(a,F,budget,&h);
    if(z!=(lower<=budget)||z!=y||(y&&!wellformed(a,F,budget,h)))abort();
    positive+=z;cases++;
  }
 }
 // Independently confirm the literal least-exterior partition counts for all
 // 3-combinations of an 8-element complement (including empty late slots).
 int A[8]={};
 for(int m=0;m<256;m++)if(__builtin_popcount(m)==3)A[__builtin_ctz(m)]++;
 int sum=0;
 for(int i=0;i<8;i++){int b=7-i,expect=b*(b-1)/2;assert(A[i]==expect);sum+=A[i];}
 assert(sum==56&&packprunes>0&&cachehits>0&&forcedAdds>0);
 std::cout<<"FIXTURES cases "<<cases<<" positive "<<positive<<" partition_subsets "<<sum
          <<" forced "<<forcedAdds<<" packing_rejected "<<packprunes<<" cache_hits "<<cachehits<<std::endl;
}
bool explore(B a,const Graph&edges,M force) {
 if((++subtrees&1023)==0&&std::chrono::steady_clock::now()>=deadline8){capped8=true;return false;}
 int need=10-static_cast<int>(chosen.size());
 if(!need){
   M s=0;bool ok=may(edges,force,10,&s);if(!ok||!wellformed(edges,force,10,s))abort();
   for(int i=0;pc(s)<10&&i<37;i++)s|=bit8(i);
   if(pc(s)!=10)abort();
   for(int i=0;i<37;i++)if(!(s&bit8(i)))hit.push_back(base[i]);
   for(int v:chosen)hit.push_back(ex[v]);
   if(hit.size()!=37||!check(hit))abort();return true;
 }
 while(static_cast<int>(a.count())>=need){
  int i=a._Find_first();a.reset(i);
  B next=a&compat[i];
  for(int j=next._Find_first();j<251;j=next._Find_next(j)){
    for(int u:chosen)if(col(ex[i],ex[j],ex[u])){next.reset(j);break;}
  }
  if(static_cast<int>(next.count())<need-1)continue;
  M f=force;for(int u:chosen)f|=forcedpair[u][i];
  if(pc(f)>10)continue;
  Graph B0=edges;B0.merge(A[i]);
  if(!may(B0,f,10))continue;
  chosen.push_back(i);if(explore(next,B0,f))return true;chosen.pop_back();
  if(capped8)return false;
 }
 return false;
}
void prepare_board(const char* x){
 std::ifstream f(x);int a,b;while(f>>a>>b){
  if(a<0||a>=24||b<0||b>=24||(a+b)&1)abort();
  base.push_back({a,b});
 }
 std::sort(base.begin(),base.end());
 assert(base.size()==37&&std::adjacent_find(base.begin(),base.end())==base.end());
 std::vector<std::array<int,3>> bad;
 for(int i=2;i<n;i++)for(int j=1;j<i;j++)for(int k=0;k<j;k++)if(col(base[i],base[j],base[k]))bad.push_back({k,j,i});
 assert(bad.size()==2);
 T[0]=T[1]=0;for(int t=0;t<2;t++)for(int u:bad[t])T[t]|=bit8(u);
 assert(!(T[0]&T[1]));
 for(int a=0;a<24;a++)for(int b=0;b<24;b++)if((a+b)%2==0&&!std::binary_search(base.begin(),base.end(),P{a,b}))ex.push_back({a,b});
 assert(ex.size()==251);
 A.resize(251);
 for(int u=0;u<251;u++)for(int j=1;j<n;j++)for(int i=0;i<j;i++)if(col(base[i],base[j],ex[u]))A[u].edge(i,j);
 for(int u=1;u<251;u++)for(int v=0;v<u;v++){
   M m=0;for(int i=0;i<n;i++)if(col(ex[u],ex[v],base[i]))m|=bit8(i);
   forcedpair[u][v]=forcedpair[v][u]=m;
 }
}
}
int main(int argc,char**argv){
 using namespace r08;
 if(argc==2&&std::string(argv[1])=="--fixture"){fixture();return 0;}
 if(argc!=6){std::cerr<<"usage: packed_shell10 seed seconds first_index last_index output37\n";return 2;}
 auto t=std::chrono::steady_clock::now();
 int sec=std::stoi(argv[2]),lo=std::stoi(argv[3]),hi=std::stoi(argv[4]);
 if(sec<1||lo<0||hi>=251||hi<lo)return 2;
 deadline8=t+std::chrono::seconds(sec);
 prepare_board(argv[1]);
 B q;for(int i=0;i<251;i++)if(may(A[i],0,10))q.set(i);
 long long paircount=0;
 for(int i=q._Find_first();i<251;i=q._Find_next(i))for(int j=q._Find_next(i);j<251;j=q._Find_next(j)){
  M f=forcedpair[i][j];if(pc(f)>10)continue;
  Graph g=A[i];g.merge(A[j]);if(may(g,f,10)){compat[i].set(j);compat[j].set(i);++paircount;}
 }
 std::cout<<"START d 10 indices "<<lo<<" "<<hi<<" eligible "<<q.count()<<" pairs "<<paircount<<"\n";
 for(int i=lo;i<=hi;i++){
  if(std::chrono::steady_clock::now()>=deadline8){std::cout<<"NOT_RUN from "<<i<<"\n";break;}
  B next=q&compat[i];for(int j=0;j<=i;j++)next.reset(j);
  const auto V=subtrees,C=calls,Mm=cachehits,Pp=packprunes,Ff=forcedAdds;
  const auto start=std::chrono::steady_clock::now();
  std::string status;
  if(!q.test(i)||next.count()<9)status="PRUNED";
  else{
   chosen={i};
   if(explore(next,A[i],0))status="SAT";
   else status=capped8?"UNKNOWN":"EXHAUSTED";
  }
  std::cout<<"first "<<i<<" coordinate "<<ex[i].first<<" "<<ex[i].second<<" status "<<status
   <<" nodes "<<subtrees-V<<" vc "<<calls-C<<" memo "<<cachehits-Mm<<" packing "<<packprunes-Pp
   <<" forced "<<forcedAdds-Ff<<" seconds "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<std::endl;
  if(status=="SAT"){
   std::sort(hit.begin(),hit.end());std::ofstream f(argv[5]);for(auto p:hit)f<<p.first<<" "<<p.second<<"\n";break;
  }
  if(capped8){if(i<hi)std::cout<<"NOT_RUN from "<<i+1<<"\n";break;}
 }
 std::cout<<"END nodes "<<subtrees<<" vc "<<calls<<" memo "<<cachehits<<" packing "<<packprunes<<" forced "<<forcedAdds
   <<" elapsed "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count()<<std::endl;
}
