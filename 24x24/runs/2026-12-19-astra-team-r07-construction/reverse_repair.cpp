// Independent R07 repair: exterior first and bounded vertex cover,
// plus two explicit independent mandatory hits in the invalid 37-point base.
#include <algorithm>
#include <array>
#include <bitset>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using P=pair<int,int>;using M=uint64_t;
struct Graph {array<M,37> g{};void edge(int i,int j){g[i]|=1ull<<j;g[j]|=1ull<<i;}
  void merge(const Graph&b){for(int i=0;i<37;i++)g[i]|=b.g[i];}};
vector<P> base,ex;array<array<int,3>,2> badbase;
vector<Graph> A;
M forcedpair[251][251];
vector<int> chosen;
vector<P> hit;
bitset<251> compat[251];
int radius,goal;
long long visits=0,cover_calls=0,pairs=0;
bool capped=false;
chrono::steady_clock::time_point deadline;
constexpr M FULL=(1ull<<37)-1;
int pc(M a){return __builtin_popcountll(a);}
int fst(M a){return __builtin_ctzll(a);}
bool col(P a,P b,P c){return (b.first-a.first)*(c.second-a.second)==(c.first-a.first)*(b.second-a.second);}
bool check(const vector<P>&a){
 for(int i=2;i<a.size();i++)for(int j=1;j<i;j++)for(int k=0;k<j;k++)if(col(a[i],a[j],a[k]))return false;
 return true;
}
bool vc(const Graph&a,M live,int budget,M*sol){
 cover_calls++;
 if(budget<0)return false;
 int pivot=-1,degree=0;
 for(M b=live;b;b&=b-1){int i=fst(b),d=pc(a.g[i]&live);if(d>degree){pivot=i;degree=d;}}
 if(!degree){if(sol)*sol=0;return true;}
 if(!budget)return false;
 if(degree>budget){
  M k=1ull<<pivot,tail=0;bool ok=vc(a,live&~k,budget-1,sol?&tail:nullptr);
  if(ok&&sol)*sol=k|tail;
  return ok;
 }
 // Greedy disjoint edges give a sound lower bound on the deletion count.
 M b=live;int matched=0;
 while(b){int i=fst(b);b&=b-1;M nb=a.g[i]&b;if(nb){b&=~(1ull<<fst(nb));if(++matched>budget)return false;}}
 M s=1ull<<pivot,tail=0;
 if(vc(a,live&~s,budget-1,sol?&tail:nullptr)){if(sol)*sol=s|tail;return true;}
 M n=a.g[pivot]&live;
 if(pc(n)<=budget&&vc(a,live&~(n|s),budget-pc(n),sol?&tail:nullptr)){if(sol)*sol=n|tail;return true;}
 return false;
}
bool repairable(const Graph&a,M force,M*sol){
 for(int i:badbase[0])for(int j:badbase[1]){
   M m=force|(1ull<<i)|(1ull<<j),out=0;
   if(pc(m)<=radius && vc(a,FULL&~m,radius-pc(m),sol?&out:nullptr)){
     if(sol)*sol=m|out;
     return true;
   }
 }
 return false;
}
bool work(const bitset<251>& domain,const Graph&edges,M force) {
 if((++visits&1023)==0&&chrono::steady_clock::now()>=deadline){capped=true;return false;}
 int need=goal-chosen.size();
 if((int)domain.count()<need)return false;
 if(need==0){
   M s=0;bool ok=repairable(edges,force,&s);if(!ok)abort();
   s|=force;
   for(int i=0;pc(s)<radius&&i<37;i++)s|=1ull<<i;
   if(pc(s)!=radius)abort();
   for(int i=0;i<37;i++)if(!(s>>i&1))hit.push_back(base[i]);
   for(int v:chosen)hit.push_back(ex[v]);
   if(hit.size()!=37||!check(hit))abort();
   return true;
 }
 auto X=domain;
 while((int)X.count()>=need){
  int i=X._Find_first();X.reset(i);
  bitset<251> next=X & compat[i];
  for(int j=next._Find_first();j<251;j=next._Find_next(j)){
    for(int u:chosen)if(col(ex[i],ex[j],ex[u])){next.reset(j);break;}
  }
  if((int)next.count()<need-1)continue;
  M f=force;for(int u:chosen)f|=forcedpair[u][i];
  if(pc(f)>radius)continue;
  Graph B=edges;B.merge(A[i]);
  if(!repairable(B,f,nullptr))continue;
  chosen.push_back(i);if(work(next,B,f))return true;chosen.pop_back();
  if(capped)return false;
 }
 return false;
}
int main(int argc,char**argv){
 if(argc!=5){cerr<<"usage: reverse_repair anchor37 maxradius seconds output37\n";return 2;}
 auto start=chrono::steady_clock::now();int cap=stoi(argv[2]),seconds=stoi(argv[3]);
 if(cap<0||cap>9||seconds<1)return 2;
 deadline=start+chrono::seconds(seconds);
 ifstream f(argv[1]);int x,y;while(f>>x>>y){
   if(x<0||x>=24||y<0||y>=24||(x+y)&1)return 2;
   base.push_back({x,y});
 }
 sort(base.begin(),base.end());
 if(base.size()!=37||adjacent_find(base.begin(),base.end())!=base.end())return 2;
 vector<array<int,3>> witness;
 for(int k=2;k<37;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++)if(col(base[i],base[j],base[k]))witness.push_back({i,j,k});
 if(witness.size()!=2)return 2;
 for(int i:witness[0])for(int j:witness[1])if(i==j)return 2;
 badbase={witness[0],witness[1]};
 for(int x=0;x<24;x++)for(int y=0;y<24;y++)if((x+y)%2==0&&!binary_search(base.begin(),base.end(),P{x,y}))ex.push_back({x,y});
 if(ex.size()!=251)abort();
 A.resize(251);vector<int> deg(251);
 for(int u=0;u<251;u++)for(int j=1;j<37;j++)for(int i=0;i<j;i++)if(col(base[i],base[j],ex[u])){A[u].edge(i,j);deg[u]++;}
 for(int u=1;u<251;u++)for(int v=0;v<u;v++){
   M m=0;for(int i=0;i<37;i++)if(col(ex[u],ex[v],base[i]))m|=1ull<<i;
   forcedpair[u][v]=forcedpair[v][u]=m;
 }
 cout<<"d 0 and d 1 impossible from two disjoint forbidden triples"<<endl;
 for(radius=2;radius<=cap;radius++){
  if(chrono::steady_clock::now()>=deadline){cout<<"UNKNOWN before d "<<radius<<endl;return 0;}
  auto t=chrono::steady_clock::now();goal=radius;visits=cover_calls=pairs=0;capped=false;
  for(auto&z:compat)z.reset();
  bitset<251> q;for(int u=0;u<251;u++)if(repairable(A[u],0,nullptr))q.set(u);
  for(int u=q._Find_first();u<251;u=q._Find_next(u)){
   for(int v=q._Find_next(u);v<251;v=q._Find_next(v)){
     M m=forcedpair[u][v];if(pc(m)>radius)continue;
     Graph c=A[u];c.merge(A[v]);
     if(repairable(c,m,nullptr)){compat[u].set(v);compat[v].set(u);pairs++;}
   }
  }
  bool ok=work(q,Graph{},0);
  cout<<"d "<<radius<<" universe "<<q.count()<<" pairs "<<pairs<<" nodes "<<visits<<" cover calls "<<cover_calls
      <<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()
      <<" status "<<(ok?"SAT":capped?"UNKNOWN":"EXHAUSTED")<<endl;
  if(ok){sort(hit.begin(),hit.end());ofstream O(argv[4]);for(auto p:hit)O<<p.first<<" "<<p.second<<"\n";return 0;}
  if(capped)return 0;
 }
}
