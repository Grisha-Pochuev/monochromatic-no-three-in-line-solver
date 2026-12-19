// Constructive occupancy-and-line pressure via repeated exact S,D min-cost matchings.
#include <algorithm>
#include <array>
#include <chrono>
#include <deque>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <string>
#include <vector>
using namespace std;
constexpr int N=288,NN=49,src=47,dst=48;
struct P{int x,y,u,v;};
array<P,N> p;
vector<int> inc[N];
vector<vector<int>> geom;
mt19937 rng;
long long trials=0, flows37=0, four=0, no_corner=0;
string prefix;
int rnd(int n){return rng()%n;}
int tri(int s){return s>2?s*(s-1)*(s-2)/6:0;}
struct Arc{int v,cap,c,rev,id;};
struct Flow{
 vector<Arc> g[NN];array<pair<int,int>,N> cell;
 Flow(){cell.fill({-1,-1});}
 void add(int u,int v,int cap,int cost,int id=-1){
  int r=g[u].size(),s=g[v].size();
  g[u].push_back({v,cap,cost,s,id});g[v].push_back({u,0,-cost,r,-1});
  if(id!=-1)cell[id]={u,r};
 }
 int send(){
  int n=0;
  while(n<37){
   int D[NN],P[NN],A[NN];bool Q[NN]={};fill(D,D+NN,1<<29);fill(P,P+NN,-1);
   deque<int> q={src};Q[src]=true;D[src]=0;
   while(!q.empty()){
    int u=q.front();q.pop_front();Q[u]=false;
    for(int j=0;j<g[u].size();j++){auto &a=g[u][j];if(a.cap&&D[a.v]>D[u]+a.c){
      D[a.v]=D[u]+a.c;P[a.v]=u;A[a.v]=j;
      if(!Q[a.v]){
       Q[a.v]=true;if(!q.empty()&&D[a.v]<D[q.front()])q.push_front(a.v);else q.push_back(a.v);
      }
    }}
   }
   if(P[dst]<0)break;
   for(int v=dst;v!=src;v=P[v]){auto&a=g[P[v]][A[v]];a.cap--;g[v][a.rev].cap++;}
   n++;
  }
  return n;
 }
 vector<int> selected(){
  vector<int> S;for(int u=0;u<N;u++){auto[a,b]=cell[u];if(a>=0&&!g[a][b].cap)S.push_back(u);}return S;
 }
};
void init(){
 int n=0;for(int x=0;x<24;x++)for(int y=0;y<24;y++)if((x+y)%2==0)p[n++]={x,y,(x+y)/2,(x-y+22)/2};
 map<array<int,3>,int> L;
 for(int i=1;i<N;i++)for(int j=0;j<i;j++){
  auto x=p[i],y=p[j];int a=x.y-y.y,b=y.x-x.x,g=gcd(a,b);a/=g;b/=g;if(a<0||(a==0&&b<0))a=-a,b=-b;
  array<int,3>K={a,b,a*x.x+b*x.y};if(L.count(K))continue;L[K]=1;
  vector<int>T;for(int u=0;u<N;u++)if(a*p[u].x+b*p[u].y==K[2])T.push_back(u);
  if(T.size()>=3){int j=geom.size();for(int u:T)inc[u].push_back(j);geom.push_back(T);}
 }
 if(geom.size()!=3519)abort();
}
void save(string name,const vector<int>&s){ofstream f(name);for(int u:s)f<<p[u].x<<" "<<p[u].y<<"\n";}
int direct(const vector<int>&s){
 if(s.size()!=37||set<int>(s.begin(),s.end()).size()!=37)abort();
 int n=0;for(int k=2;k<37;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++){
  auto a=p[s[i]],b=p[s[j]],c=p[s[k]];n+=(b.x-a.x)*(c.y-a.y)==(c.x-a.x)*(b.y-a.y);
 }
 return n;
}
string canonical(const vector<int>&s){
 string best(95,'3');
 for(int t=0;t<4;t++){
  string V(95,'0');
  for(int i:s){int x=p[i].x,y=p[i].y;if(t&1)swap(x,y);if(t&2)x=23-x,y=23-y;
   V[x]++;V[24+y]++;V[48+(x+y)/2]++;V[72+(x-y+22)/2]++;
  }
  best=min(best,V);
 }
 return best;
}
int main(int argc,char**argv){
 if(argc!=5&&argc!=6){cerr<<"usage: flow_scout allowed-SD.keys prefix seed seconds [closed-XYSD.keys]\n";return 2;}
 init();prefix=argv[2];rng.seed(stoul(argv[3]));int seconds=stoi(argv[4]);
 ifstream a(argv[1]);string S,D;vector<pair<string,string>>bank;
 while(a>>S>>D){if(S.size()!=24||D.size()!=23)abort();bank.emplace_back(S,D);}
 if(bank.empty())return 2;
 shuffle(bank.begin(),bank.end(),rng);
 set<string>xy_profiles,closed;
 if(argc==6){ifstream f(argv[5]);string x,y,s,d;while(f>>x>>y>>s>>d){
   if(x.size()!=24||y.size()!=24||s.size()!=24||d.size()!=23)abort();
   closed.insert(x+y+s+d);
 }}
 int skipped=0;
 int best=9999,eligible=0;
 auto t0=chrono::steady_clock::now(),last=t0;
 cout<<"FLOW START "<<bank.size()<<" source S/D roots"<<endl;
 for(int cyc=0;;cyc++){
  auto [S,D]=bank[cyc%bank.size()];
  array<int,48> mu{};vector<int> w(3519),lastq(3519);array<bool,N> old{};
  int tail=60+rnd(90);bool feasible=true;
  for(int z=0;z<tail;z++){
   Flow f;for(int k=0;k<24;k++)if(S[k]>'0')f.add(src,k,S[k]-'0',0);
   for(int v=0;v<23;v++)if(D[v]>'0')f.add(24+v,dst,D[v]-'0',0);
   for(int i=0;i<N;i++){
    auto q=p[i];
    if((q.x==0&&q.y==0)||(q.x==23&&q.y==23)||S[q.u]=='0'||D[q.v]=='0')continue;
    int c=3*(mu[q.x]+mu[24+q.y])+rnd(19);
    if(z>3)for(int j:inc[i])if(w[j])c+=w[j]*max(0,lastq[j]-(int)old[i]-1);
    f.add(q.u,24+q.v,1,c,i);
   }
   int n=f.send();trials++;
   if(n<37){
    feasible=false;
    if(chrono::duration<double>(chrono::steady_clock::now()-t0).count()>=seconds){
     cout<<"END trials "<<trials<<" full-flows "<<flows37<<" four-direction "<<four<<" full-frame "<<no_corner
         <<" xysd "<<xy_profiles.size()<<" known-profile-skips "<<skipped<<" best "<<best<<" roots "<<cyc+1<<" (after infeasible flow)"<<endl;return 0;
    }
    break;
   }flows37++;
   auto s=f.selected();if(s.size()!=37)abort();
   array<int,48> occ{};vector<int> Q(3519);
   old.fill(false);
   for(int i:s){auto q=p[i];occ[q.x]++;occ[24+q.y]++;old[i]=true;for(int j:inc[i])Q[j]++;}
   int q=0;
   for(int j=0;j<Q.size();j++){
    q+=tri(Q[j]);
    if(Q[j]>2)w[j]=min(w[j]+2,13);else if(z%5==1&&Q[j]<2)w[j]=max(0,w[j]-1);
   }
   lastq.swap(Q);
   bool good=*max_element(occ.begin(),occ.end())<=2;
   bool frame=occ[0]==2&&occ[23]==2&&occ[24]==2&&occ[47]==2;
   if(good)four++;
   if(good&&frame){
    no_corner++;string k=canonical(s);
    bool newProfile=!closed.count(k);
    if(newProfile)xy_profiles.insert(k);else skipped++;
    if(newProfile&&q<best){if(direct(s)!=q)abort();best=q;save(prefix+".near.txt",s);
     cout<<"NEW flow triples "<<q<<" after "<<trials<<" trials source "<<cyc%bank.size()<<endl;
     if(!q){save(prefix+".37.txt",s);return 0;}
    }
   }
   for(int k=0;k<48;k++){
     bool edge=k==0||k==23||k==24||k==47;
     if(edge)mu[k]=min(170,max(-170,mu[k]+5*(occ[k]-2)));
     else mu[k]=min(170,max(0,mu[k]+4*(occ[k]-2)));
   }
   if(z%29==28)for(int&k:mu)k=k*3/4;
   auto now=chrono::steady_clock::now();
   if(chrono::duration<double>(now-last).count()>=60){
    cout<<"progress "<<chrono::duration<double>(now-t0).count()<<" trials "<<trials<<" full-flows "<<flows37
        <<" four-direction "<<four<<" full-frame "<<no_corner<<" xysd "<<xy_profiles.size()<<" known-profile-skips "<<skipped<<" best "<<best<<" roots "<<cyc+1<<endl;last=now;
   }
   if(chrono::duration<double>(now-t0).count()>=seconds){
    cout<<"END trials "<<trials<<" full-flows "<<flows37<<" four-direction "<<four<<" full-frame "<<no_corner
        <<" xysd "<<xy_profiles.size()<<" known-profile-skips "<<skipped<<" best "<<best<<" roots "<<cyc+1<<endl;return 0;
   }
  }
  eligible+=feasible;
 }
}

