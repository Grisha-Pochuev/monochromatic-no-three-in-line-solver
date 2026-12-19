// R08 complementary deletion-first check: only d=10 and all exterior indices >= floor.
#include <algorithm>
#include <array>
#include <bitset>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <set>
using namespace std;
using P=pair<int,int>;using M=uint64_t;
constexpr int T=37,N=251;constexpr M ALL=(1ull<<T)-1;
using B=bitset<N>;
array<P,T> p;
array<P,N> q;
struct Inc {int cell,other;};
vector<Inc> affect[T];
array<int,N> bad;
B available;
M cant[N][N];
B lines[N][N];
array<array<int,3>,2> conflict;
chrono::steady_clock::time_point deadline;
long long leaves=0,passed=0,completion_nodes=0,ticks=0;
B answer;
M answerKeep=0;
int goal=0,best=0,min_outside=0;
bool limit=false,win=false;
vector<int> chosen;
bool col(P x,P y,P z){return (x.first-z.first)*(y.second-z.second)==(y.first-z.first)*(x.second-z.second);}
M bit(int i){return 1ull<<i;}
bool exhausted_clock(){
 if((++ticks&1023)==0&&chrono::steady_clock::now()>=deadline)limit=true;
 return limit;
}
void take_out(int u,M already){
 for(auto h:affect[u])if(!(already&bit(h.other))){
  if(--bad[h.cell]==0&&h.cell>=min_outside)available.set(h.cell);
 }
}
void bring_back(int u,M already){
 for(auto h:affect[u])if(!(already&bit(h.other))){
  if(bad[h.cell]++==0)available.reset(h.cell);
 }
}
bool complete(B a,M keep){
 completion_nodes++;if(exhausted_clock())return false;
 const int need=goal-chosen.size();
 if(need==0){answerKeep=keep;for(int u:chosen)answer.set(u);win=true;return true;}
 while((int)a.count()>=need){
  int u=a._Find_first();a.reset(u);B b=a;
  for(int v=b._Find_first();v<N;v=b._Find_next(v))if(cant[u][v]&keep)b.reset(v);
  for(int v:chosen)b&=~lines[u][v];
  if((int)b.count()>=need-1){
   chosen.push_back(u);if(complete(b,keep))return true;chosen.pop_back();
   if(limit)return false;
  }
 }
 return false;
}
void visit(M removed,M options,int left){
 if(win||limit)return;
 if(!left){
  if(exhausted_clock())return;
  leaves++;int n=available.count();best=max(best,n);
  if(n>=goal){passed++;complete(available,ALL^removed);}
  return;
 }
 while(__builtin_popcountll(options)>=left){
  int u=__builtin_ctzll(options);options&=options-1;
  take_out(u,removed);visit(removed|bit(u),options,left-1);bring_back(u,removed);
  if(win||limit)return;
 }
}
long long choose(int n,int d){if(d<0||d>n)return 0;long long t=1;for(int i=1;i<=d;i++)t=t*(n-i+1)/i;return t;}
void save_hit(const string& name){
 vector<P> a;
 for(int u=0;u<T;u++)if(answerKeep&bit(u))a.push_back(p[u]);
 for(int u=answer._Find_first();u<N;u=answer._Find_next(u)){
  if(u<min_outside)abort();a.push_back(q[u]);
 }
 sort(a.begin(),a.end());if(a.size()!=37||adjacent_find(a.begin(),a.end())!=a.end())abort();
 for(int i=2;i<37;i++)for(int j=1;j<i;j++)for(int k=0;k<j;k++)if(col(a[i],a[j],a[k]))abort();
 ofstream f(name);for(auto[x,y]:a)f<<x<<" "<<y<<"\n";
}
int main(int argc,char**argv){
 if(argc!=7){cerr<<"usage: repair anchor 10 10 seconds witness min_outside\n";return 2;}
 auto t=chrono::steady_clock::now();int lo=stoi(argv[2]),hi=stoi(argv[3]),seconds=stoi(argv[4]);
 min_outside=stoi(argv[6]);
 if(lo!=10||hi!=10||seconds<1||min_outside<0||min_outside>=251)return 2;
 deadline=t+chrono::seconds(seconds);
 ifstream f(argv[1]);vector<P> a;int x,y;while(f>>x>>y){
  if(x<0||x>=24||y<0||y>=24||(x+y)%2)return 2;
  a.emplace_back(x,y);
 }
 sort(a.begin(),a.end());
 if(a.size()!=37||adjacent_find(a.begin(),a.end())!=a.end())return 2;
 copy(a.begin(),a.end(),p.begin());vector<array<int,3>> triples;
 for(int i=0;i<T;i++)for(int j=i+1;j<T;j++)for(int k=j+1;k<T;k++)if(col(p[i],p[j],p[k]))triples.push_back({i,j,k});
 if(triples.size()!=2)return 2;
 set<int> all;for(auto u:triples)for(int j:u)all.insert(j);if(all.size()!=6)return 2;
 conflict={triples[0],triples[1]};
 int nq=0;
 for(int x=0;x<24;x++)for(int y=0;y<24;y++)if((x+y)%2==0&&!binary_search(a.begin(),a.end(),P{x,y}))q[nq++]={x,y};
 if(nq!=N)abort();
 for(int u=0;u<N;u++){
  for(int i=0;i<T;i++)for(int j=i+1;j<T;j++)if(col(p[i],p[j],q[u])){
   bad[u]++;affect[i].push_back({u,j});affect[j].push_back({u,i});
  }
  if(!bad[u]&&u>=min_outside)available.set(u);
  for(int v=0;v<u;v++){
   M mask=0;for(int i=0;i<T;i++)if(col(p[i],q[u],q[v]))mask|=bit(i);
   cant[u][v]=cant[v][u]=mask;
   B m;for(int k=0;k<N;k++)if(col(q[k],q[u],q[v]))m.set(k);
   lines[u][v]=lines[v][u]=m;
  }
 }
 for(int d=lo;d<=hi;d++){
  if(chrono::steady_clock::now()>=deadline){cout<<"UNKNOWN before d "<<d<<endl;return 0;}
  auto cycle=chrono::steady_clock::now();
  goal=d;leaves=passed=completion_nodes=ticks=0;best=0;
  if(d>=2)for(int i=0;i<3&&!limit&&!win;i++)for(int j=0;j<3&&!limit&&!win;j++){
   int u=conflict[0][i],v=conflict[1][j];
   M keep=0;for(int k=0;k<i;k++)keep|=bit(conflict[0][k]);for(int k=0;k<j;k++)keep|=bit(conflict[1][k]);
   M m=bit(u)|bit(v);
   take_out(u,0);take_out(v,bit(u));
   visit(m,ALL&~(m|keep),d-2);
   bring_back(v,bit(u));bring_back(u,0);
  }
  long long w=choose(37,d)-2*choose(34,d)+choose(31,d);
  if(!win&&!limit&&leaves!=w)abort();
  cout<<"d "<<d<<" deletion_masks "<<leaves<<" expected "<<w<<" capacity_pass "<<passed
      <<" completion_nodes "<<completion_nodes<<" max_candidates "<<best<<" seconds "
      <<chrono::duration<double>(chrono::steady_clock::now()-cycle).count()
      <<" status "<<(win?"SAT":limit?"UNKNOWN":"EXHAUSTED")<<endl;
  if(win){save_hit(argv[5]);return 0;}
  if(limit)return 0;
 }
}
