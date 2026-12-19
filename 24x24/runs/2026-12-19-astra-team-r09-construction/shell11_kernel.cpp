// R09 recovery from published R08: exact d=11 only; disjoint first-exterior windows; edge/triangle packing and exact cover reductions.
#define main r07_reverse_driver_unused
#include "../2026-12-19-astra-team-r07-construction/reverse_repair.cpp"
#undef main
#include <cassert>
#include <random>
namespace r09 {
using B=std::bitset<251>;
constexpr int n=37, d=11;
int mode=1;
constexpr M FULL37=(1ull<<37)-1;
constexpr int SZ=512;
struct Entry {M key=0;uint64_t epoch=0;bool result=false;};
std::array<Entry,SZ> memo{};
uint64_t stamp=0;
long long calls=0,cachehits=0,packprunes=0,forcedAdds=0,subtrees=0,tri_calls=0,tri_prunes=0,kernel_high=0,kernel_leaf=0;
M T[2]={};
std::chrono::steady_clock::time_point deadline9;
bool capped9=false;
M bit9(int i){return 1ull<<i;}
int packing(const Graph& a,M active,bool backward=false){
 int k=0;
 while(active){
  int i=backward?63-__builtin_clzll(active):fst(active);
  active&=~bit9(i);M z=a.g[i]&active;
  if(z){active&=~bit9(backward?63-__builtin_clzll(z):fst(z));++k;}
 }
 return k;
}
// Vertex-disjoint K3 and edges give an exact lower bound on graph cover.
int triangles_then_edges(const Graph&a,M active,int ceiling,bool backward=false){
 M presented=active;int bound=0;
 while(presented){
  int i=backward?63-__builtin_clzll(presented):fst(presented);
  presented&=~bit9(i);
  M N=a.g[i]&presented;
  while(N){
   int j=backward?63-__builtin_clzll(N):fst(N);
   N&=~bit9(j);
   M z=N&a.g[j];
   if(!z)continue;
   int k=backward?63-__builtin_clzll(z):fst(z);
   M take=bit9(i)|bit9(j)|bit9(k);
   active&=~take;presented&=~take;bound+=2;
   if(bound>ceiling)return bound;
   break;
  }
 }
 return bound+packing(a,active,backward);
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
  int i=fst(rest);M nbr=a.g[i]&live;int degree=pc(nbr);
  if(mode==2&&degree>0){
   if(!budget)return finish(false);
   // Exact high-degree rule and exact leaf-neighbour exchange.
   if(degree>budget||degree==1){
    const bool high=degree>budget;
    const M take=high?bit9(i):bit9(fst(nbr));
    const M discarded=high?take:(take|bit9(i));
    if(high)++kernel_high;else ++kernel_leaf;
    M tail=0;const bool ok=fastvc(a,live&~discarded,budget-1,sol?&tail:nullptr);
    if(ok&&sol)*sol=take|tail;
    return finish(ok);
   }
  }
  if(degree>big){big=degree;u=i;}
 }
 if(!big){if(sol)*sol=0;return finish(true);}
 if(!budget||packing(a,live)>budget)return finish(false);
 M p=bit9(u),tail=0;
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
  forced|=bit9(high);++forcedAdds;
  if(pc(forced)>allowance)return false;
 }
 M live=FULL37&~forced;
 M a0=(forced&T[0])?0:T[0],a1=(forced&T[1])?0:T[1];
 M independent=live&~(a0|a1);
 int rem=allowance-pc(forced);
 int bound0=(a0!=0)+(a1!=0);
 int bound=bound0+std::max(packing(a,independent),packing(a,independent,true));
 if(bound>rem){++packprunes;return false;}
 if(mode==1 || (mode==2 && bound==rem)){
  ++tri_calls;
  if(bound0+triangles_then_edges(a,independent,rem-bound0)>rem){
   ++tri_prunes;return false;
  }
 }
 uint64_t k=++stamp;assert(k!=0);
 auto opt1=a0?a0:bit9(63);auto opt2=a1?a1:bit9(63);
 for(M A=opt1;A;A&=A-1)for(M B=opt2;B;B&=B-1){
   M hits=(bit9(fst(A))|bit9(fst(B)))&FULL37,tail=0;
   if(fastvc(a,live&~hits,rem-pc(hits),sol?&tail:nullptr)){
    if(sol)*sol=forced|hits|tail;
    return true;
   }
 }
 return false;
}
bool wellformed(const Graph&a,M f,int cut,M answer){
 if(pc(answer)>cut||((f&answer)!=f)||!(T[0]&answer)||!(T[1]&answer))return false;
 for(int i=0;i<n;i++)if(!(answer&bit9(i))&&(a.g[i]&~answer))return false;
 return true;
}
void fixture(){
 std::mt19937 gen(20261360);
 T[0]=7;T[1]=56;
 unsigned long long cases=0,positive=0,pack_cases=0;
 for(int trial=0;trial<1000;trial++){
  int v=6+gen()%6;Graph a;
  for(int j=0;j<v;j++)for(int i=0;i<j;i++)if(gen()%5<2)a.edge(i,j);
  M F=0;for(int i=0;i<v;i++)if(gen()%6==0)F|=bit9(i);
  int lower=v+1;
  for(M x=0;x<(1ull<<v);x++)if(pc(x)<lower&&wellformed(a,F,v,x))lower=pc(x);
  M live=((1ull<<v)-1)&~F;int vcmin=v+1;
  for(M cover=live;;cover=(cover-1)&live){
   bool covers=true;
   for(M b=live&~cover;b;b&=b-1)if(a.g[fst(b)]&(live&~cover)){covers=false;break;}
   if(covers)vcmin=std::min(vcmin,pc(cover));
   if(!cover)break;
  }
  for(bool back:{false,true}){
   if(triangles_then_edges(a,live,v,back)>vcmin)abort();
   ++pack_cases;
  }
  for(int budget=0;budget<=v;budget++){
    mode=1;bool z=may(a,F,budget,nullptr);
    M h=0;bool y=may(a,F,budget,&h);mode=0;bool w=may(a,F,budget,nullptr);
    mode=2;M kh=0;bool kw=may(a,F,budget,nullptr);bool ks=may(a,F,budget,&kh);
    if(z!=(lower<=budget)||z!=y||z!=w||z!=kw||kw!=ks||(y&&!wellformed(a,F,budget,h))||(ks&&!wellformed(a,F,budget,kh)))abort();
    positive+=z;cases++;
  }
 }
 // Independently confirm the literal least-exterior partition counts for all
 // 3-combinations of an 8-element complement (including empty late slots).
 int A[8]={};
 for(int m=0;m<256;m++)if(__builtin_popcount(m)==3)A[__builtin_ctz(m)]++;
 int sum=0;
 for(int i=0;i<8;i++){int b=7-i,expect=b*(b-1)/2;assert(A[i]==expect);sum+=A[i];}
 assert(sum==56&&packprunes>0&&cachehits>0&&forcedAdds>0&&tri_prunes>0&&kernel_high>0&&kernel_leaf>0);
 std::cout<<"FIXTURES cases "<<cases<<" positive "<<positive<<" partition_subsets "<<sum
          <<" forced "<<forcedAdds<<" packing_rejected "<<packprunes<<" cache_hits "<<cachehits
          <<" triangle_bound_cases "<<pack_cases<<" triangle_rejected "<<tri_prunes<<" kernel_high "<<kernel_high<<" kernel_leaf "<<kernel_leaf<<std::endl;
}
bool explore(B a,const Graph&edges,M force) {
 if((++subtrees&1023)==0&&std::chrono::steady_clock::now()>=deadline9){capped9=true;return false;}
 int need=d-static_cast<int>(chosen.size());
 if(!need){
   M s=0;bool ok=may(edges,force,d,&s);if(!ok||!wellformed(edges,force,d,s))abort();
   for(int i=0;pc(s)<d&&i<37;i++)s|=bit9(i);
   if(pc(s)!=d)abort();
   for(int i=0;i<37;i++)if(!(s&bit9(i)))hit.push_back(base[i]);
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
  if(pc(f)>d)continue;
  Graph B0=edges;B0.merge(A[i]);
  if(!may(B0,f,d))continue;
  chosen.push_back(i);if(explore(next,B0,f))return true;chosen.pop_back();
  if(capped9)return false;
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
 T[0]=T[1]=0;for(int t=0;t<2;t++)for(int u:bad[t])T[t]|=bit9(u);
 assert(!(T[0]&T[1]));
 for(int a=0;a<24;a++)for(int b=0;b<24;b++)if((a+b)%2==0&&!std::binary_search(base.begin(),base.end(),P{a,b}))ex.push_back({a,b});
 assert(ex.size()==251);
 A.resize(251);
 for(int u=0;u<251;u++)for(int j=1;j<n;j++)for(int i=0;i<j;i++)if(col(base[i],base[j],ex[u]))A[u].edge(i,j);
 for(int u=1;u<251;u++)for(int v=0;v<u;v++){
   M m=0;for(int i=0;i<n;i++)if(col(ex[u],ex[v],base[i]))m|=bit9(i);
   forcedpair[u][v]=forcedpair[v][u]=m;
 }
}
void boardfixture(const char* file){
 prepare_board(file);
 std::array<P,4> sample={P{11,15},P{17,15},P{8,4},P{16,8}};
 Graph g;M F=0;std::vector<int> selected;
 for(P p:sample){
  auto it=std::lower_bound(ex.begin(),ex.end(),p);
  if(it==ex.end()||*it!=p)abort();
  int v=it-ex.begin();g.merge(A[v]);for(int u:selected)F|=forcedpair[u][v];selected.push_back(v);
 }
 M live=FULL37&~F,a0=(F&T[0])?0:T[0],a1=(F&T[1])?0:T[1];
 M independent=live&~(a0|a1);int hits=(a0!=0)+(a1!=0);
 std::cout<<"BOARD_FIXTURE forced "<<pc(F)<<" reserved "<<hits
          <<" edges_forward "<<packing(g,independent)
          <<" edges_reverse "<<packing(g,independent,true)
          <<" triangles_forward "<<triangles_then_edges(g,independent,37)
          <<" triangles_reverse "<<triangles_then_edges(g,independent,37,true)<<std::endl;
}
}
int main(int argc,char**argv){
 using namespace r09;
 if(argc==3&&std::string(argv[1])=="--board-fixture"){boardfixture(argv[2]);return 0;}
 if(argc==2&&std::string(argv[1])=="--fixture"){fixture();return 0;}
 if(argc!=7){std::cerr<<"usage: shell11 seed seconds first_index last_index output37 mode\n";return 2;}
 auto t=std::chrono::steady_clock::now();
 int sec=std::stoi(argv[2]),lo=std::stoi(argv[3]),hi=std::stoi(argv[4]);
 mode=std::stoi(argv[6]);
 if(sec<1||lo<0||hi>=251||hi<lo||mode<0||mode>2)return 2;
 deadline9=t+std::chrono::seconds(sec);
 prepare_board(argv[1]);
 B q;for(int i=0;i<251;i++)if(may(A[i],0,d))q.set(i);
 long long paircount=0;
 for(int i=q._Find_first();i<251;i=q._Find_next(i))for(int j=q._Find_next(i);j<251;j=q._Find_next(j)){
  M f=forcedpair[i][j];if(pc(f)>d)continue;
  Graph g=A[i];g.merge(A[j]);if(may(g,f,d)){compat[i].set(j);compat[j].set(i);++paircount;}
 }
 std::cout<<"START d "<<d<<" mode "<<mode<<" indices "<<lo<<" "<<hi<<" eligible "<<q.count()<<" pairs "<<paircount<<std::endl;
 for(int i=lo;i<=hi;i++){
  if(std::chrono::steady_clock::now()>=deadline9){std::cout<<"NOT_RUN from "<<i<<"\n";break;}
  B next=q&compat[i];for(int j=0;j<=i;j++)next.reset(j);
  const auto V=subtrees,C=calls,Mm=cachehits,Pp=packprunes,Ff=forcedAdds,Tt=tri_calls,Tp=tri_prunes,Kh=kernel_high,Kl=kernel_leaf;
  const auto start=std::chrono::steady_clock::now();
  std::string status;
  if(!q.test(i)||next.count()<d-1)status="PRUNED";
  else{
   chosen={i};
   if(explore(next,A[i],0))status="SAT";
   else status=capped9?"UNKNOWN":"EXHAUSTED";
  }
  std::cout<<"first "<<i<<" coordinate "<<ex[i].first<<" "<<ex[i].second<<" status "<<status
   <<" nodes "<<subtrees-V<<" vc "<<calls-C<<" memo "<<cachehits-Mm<<" packing "<<packprunes-Pp
   <<" forced "<<forcedAdds-Ff<<" tri_calls "<<tri_calls-Tt<<" tri_prunes "<<tri_prunes-Tp<<" kernel_high "<<kernel_high-Kh<<" kernel_leaf "<<kernel_leaf-Kl<<" seconds "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<std::endl;
  if(status=="SAT"){
   std::sort(hit.begin(),hit.end());std::ofstream f(argv[5]);for(auto p:hit)f<<p.first<<" "<<p.second<<"\n";break;
  }
  if(capped9){if(i<hi)std::cout<<"NOT_RUN from "<<i+1<<"\n";break;}
 }
 std::cout<<"END nodes "<<subtrees<<" vc "<<calls<<" memo "<<cachehits<<" packing "<<packprunes<<" forced "<<forcedAdds
   <<" tri_calls "<<tri_calls<<" tri_prunes "<<tri_prunes<<" kernel_high "<<kernel_high<<" kernel_leaf "<<kernel_leaf
   <<" elapsed "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count()<<std::endl;
}
