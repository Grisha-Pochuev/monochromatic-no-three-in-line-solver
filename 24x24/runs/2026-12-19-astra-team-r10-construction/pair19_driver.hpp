// New d=11 second exterior partition, R10. Reuse only pinned R09 exact kernel.
#include <limits>
#include <set>
namespace r10 {
using namespace r09;
constexpr int first=19;
constexpr int E=251;
using TP=std::chrono::steady_clock::time_point;
B allowed;
long long presolve_pair_count=0;

void prepare(const char* anchor){
 mode=2;
 prepare_board(anchor);
 assert(d==11&&ex[first]==P(1,23));
 for(int i=0;i<E;i++)if(may(A[i],0,d))allowed.set(i);
 for(int i=allowed._Find_first();i<E;i=allowed._Find_next(i)){
  for(int j=allowed._Find_next(i);j<E;j=allowed._Find_next(j)){
   M f=forcedpair[i][j];if(pc(f)>d)continue;
   Graph g=A[i];g.merge(A[j]);if(may(g,f,d)){
    compat[i].set(j);compat[j].set(i);++presolve_pair_count;
   }
  }
 }
 assert(allowed.count()==251&&presolve_pair_count==29321);
}

B cross_seed(int j){
 B later=allowed&compat[first]&compat[j];
 for(int k=0;k<=j;k++)later.reset(k);
 for(int k=later._Find_first();k<E;k=later._Find_next(k))
  if(col(ex[first],ex[j],ex[k]))later.reset(k);
 return later;
}

uint64_t choose(unsigned n,unsigned k){
 if(n<k)return 0;
 k=std::min(k,n-k);__uint128_t v=1;
 for(unsigned i=1;i<=k;i++)v=v*(n-k+i)/i;
 assert(v<=std::numeric_limits<uint64_t>::max());
 return static_cast<uint64_t>(v);
}

void fixture(){
 // Direct literal enumeration: each 4-combination with fixed least index
 // has one and only one second index. Include empty late slots.
 unsigned long long subsets=0,fixtures=0;
 for(unsigned n=6;n<=13;n++)for(unsigned f=0;f+1<n;f++){
  std::vector<uint64_t> seen(n);
  for(unsigned m=0;m<(1u<<n);m++)if(__builtin_popcount(m)==4&&__builtin_ctz(m)==f){
   const unsigned j=__builtin_ctz(m&~(1u<<f)); ++seen[j];++subsets;
  }
  for(unsigned j=f+1;j<n;j++){
   assert(seen[j]==choose(n-1-j,2));++fixtures;
  }
  uint64_t sum=0;for(auto u:seen)sum+=u;
  assert(sum==choose(n-1-f,3));
 }
 uint64_t nways=0;for(int j=first+1;j<E;j++)nways+=choose(E-1-j,9);
 assert(nways==choose(E-1-first,10));
 // Compare the new seeded domain to the exact operations in the old
 // first-level explore loop, whose mutable domain masks earlier siblings.
 // Also use an independent integer determinant rather than relying on col().
 B old=allowed&compat[first];for(int i=0;i<=first;i++)old.reset(i);
 unsigned cross=0;
 for(int j=first+1;j<E;j++){
  bool ok=old.test(j);old.reset(j);
  B literal;
  for(int k=j+1;k<E;k++){
   P a=ex[first],b=ex[j],c=ex[k];
   int det=a.first*(b.second-c.second)+b.first*(c.second-a.second)+c.first*(a.second-b.second);
   if(allowed.test(k)&&compat[first].test(k)&&compat[j].test(k)&&det)literal.set(k);
  }
  B modern=cross_seed(j);
  assert(modern==literal);
  if(ok){
   B legacy=old&compat[j];
   for(int k=legacy._Find_first();k<E;k=legacy._Find_next(k))
    if(col(ex[j],ex[k],ex[first]))legacy.reset(k);
   assert(legacy==modern);++cross;
  }
 }
 std::cout<<"FIXTURE toy_second_slots "<<fixtures<<" toy_subsets "<<subsets
          <<" first "<<first<<" raw_second_slots "<<(E-first-1)<<" jointly_viable_pairs "<<cross
          <<" possible_raw_additions "<<nways<<std::endl;
}
}
int main(int argc,char**argv){
 using namespace r10;
 if(argc==3&&std::string(argv[1])=="--kernel-fixture"){r09::fixture();return 0;}
 if(argc==3&&std::string(argv[1])=="--fixture"){
  prepare(argv[2]);r10::fixture();return 0;
 }
 if(argc!=7){
  std::cerr<<"usage: pair19 anchor total_seconds per_pair_seconds second_lo second_hi output37\n";return 2;
 }
 const int span=std::stoi(argv[2]),each=std::stoi(argv[3]),lo=std::stoi(argv[4]),hi=std::stoi(argv[5]);
 if(span<1||each<1||lo<=first||hi<lo||hi>=E)return 2;
 const auto start=std::chrono::steady_clock::now(), stop=start+std::chrono::seconds(span);
 prepare(argv[1]);
 std::cout<<"START d "<<d<<" first "<<first<<" "<<ex[first].first<<" "<<ex[first].second
  <<" second "<<lo<<" "<<hi<<" eligible "<<allowed.count()<<" pairs "<<presolve_pair_count<<" total_cap "<<span
  <<" subcap "<<each<<std::endl;
 for(int j=lo;j<=hi;j++){
  const auto t=std::chrono::steady_clock::now();
  if(t>=stop){std::cout<<"NOT_RUN from "<<j<<std::endl;break;}
  capped9=false;
  deadline9=std::min(stop,t+std::chrono::seconds(each));
  const auto n0=subtrees,v0=calls,k0=kernel_high,l0=kernel_leaf;
  const auto p0=packprunes,t0=tri_prunes;
  B domain=cross_seed(j);
  std::string status;
  if(!allowed.test(first)||!allowed.test(j)||!compat[first].test(j))
    status="PAIR_INFEASIBLE";
  else if(domain.count()<d-2)status="TAIL_CAPACITY";
  else{
   chosen={first,j};Graph g=A[first];g.merge(A[j]);
   const M forced=forcedpair[first][j];
   assert(may(g,forced,d)); // redundant check of the exact pair gate
   if(explore(domain,g,forced))status="SAT";
   else status=capped9?"UNKNOWN":"EXHAUSTED";
  }
  std::cout<<"second "<<j<<" "<<ex[j].first<<" "<<ex[j].second<<" status "<<status
   <<" domain "<<domain.count()<<" nodes "<<subtrees-n0<<" vc "<<calls-v0<<" pack "<<packprunes-p0
   <<" tri "<<tri_prunes-t0<<" high "<<kernel_high-k0<<" leaf "<<kernel_leaf-l0<<" seconds "
   <<std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count()<<std::endl;
  if(status=="SAT"){
   std::sort(hit.begin(),hit.end());std::ofstream f(argv[6]);
   for(auto p:hit)f<<p.first<<" "<<p.second<<"\n";
   if(!f)return 3;
   break;
  }
 }
 std::cout<<"END nodes "<<subtrees<<" vc "<<calls<<" triangles "<<tri_prunes
  <<" elapsed "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<std::endl;
}
