// Constructive 37-cell walk, always four-direction-admissible inside the exact no-corner S/D cover.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;
constexpr int N=288,G=96;
struct Pt {int x,y,u,v;};
struct Line {vector<int> p;int q=0,w=1;};
struct Move {vector<int> a,b;array<int,G> occ;int score=0,raw=0;string root;};
array<Pt,N> P;
array<array<int,4>,N> groups;
array<array<int,24>,24> cell;
array<bool,N> bit;
array<int,G> occ{};
vector<Line>L;
vector<int> inc[N],s,stamp,delta;
unordered_set<string> allowed,rootseen,xyseen;
vector<vector<int>>bank;
mt19937 rng;
long long trials=0, admissible=0, application=0,familyA=0,familyB=0;
long long oldkey=0;
int rc=0, best=9999, clk=0;
string prefix;
int rnd(int n){return rng()%n;}
int tri(int k){return k>2?k*(k-1)*(k-2)/6:0;}

int board(int x,int y){return x<0||y<0||x>=24||y>=24?-1:cell[x][y];}
int target(int d,int a,int b){return d?board(a+b,a-b):board(a,b);}
pair<int,int> coord(int d,int i){return d?make_pair(P[i].u,P[i].v):make_pair(P[i].x,P[i].y);}
void init(){
 for(auto&r:cell)r.fill(-1);
 int n=0;
 for(int x=0;x<24;x++)for(int y=0;y<24;y++)if((x+y)%2==0){
   P[n]={x,y,(x+y)/2,(x-y)/2};groups[n]={x,24+y,48+(x+y)/2,72+(x-y+22)/2};cell[x][y]=n++;
 }
 if(n!=N)abort();
 map<array<int,3>,vector<int>> M;
 for(int i=0;i<N;i++)for(int j=0;j<i;j++){
   auto p=P[i],q=P[j];int a=p.y-q.y,b=q.x-p.x,g=gcd(a,b);a/=g;b/=g;
   if(a<0||(a==0&&b<0))a=-a,b=-b;
   array<int,3> k={a,b,a*p.x+b*p.y};
   if(M.count(k))continue;
   vector<int> T;for(int u=0;u<N;u++)if(a*P[u].x+b*P[u].y==k[2])T.push_back(u);
   M[k]=T;
   if(T.size()>=3){int j=L.size();for(int u:T)inc[u].push_back(j);L.push_back({T});}
 }
 if(L.size()!=3519)abort();
 stamp.resize(L.size());delta.resize(L.size());
}
string rootkey(const array<int,G>&c){
 string a,b;for(int k=0;k<24;k++)a+=char('0'+c[48+k]);
 for(int k=0;k<23;k++)b+=char('0'+c[72+k]);
 auto A=a,B=b;reverse(A.begin(),A.end());reverse(B.begin(),B.end());return max(a,A)+" "+max(b,B);
}
string profilekey(const vector<int>&s0){
 string bestkey(96,'3');
 for(int t=0;t<4;t++){string a(96,'0');
  for(int u:s0){
   int x=P[u].x,y=P[u].y;if(t&1)swap(x,y);if(t&2)x=23-x,y=23-y;
   for(int g:groups[cell[x][y]])a[g]++;
  }
  bestkey=min(bestkey,a);
 }
 return bestkey;
}
bool constraints(const array<int,G>&c){
 return c[0]==2&&c[23]==2&&c[24]==2&&c[47]==2&&
  all_of(c.begin(),c.end(),[](int q){return q>=0&&q<=2;})&&allowed.count(rootkey(c));
}
bool load(const string&name,vector<int>&v){
 ifstream f(name);int x,y;array<int,G> c{};set<int> used;
 while(f>>x>>y){
  int i=board(x,y);if(i<0||!used.insert(i).second||i==cell[0][0]||i==cell[23][23])return false;
  v.push_back(i);for(int g:groups[i])c[g]++;
 }
 return v.size()==37&&constraints(c);
}
void seed(const vector<int>&r){
 s=r;bit.fill(false);occ.fill(0);rc=0;for(auto &h:L)h.q=0,h.w=1;
 for(int u:s){bit[u]=true;for(int g:groups[u])occ[g]++;for(int j:inc[u])L[j].q++;}
 for(auto &h:L)rc+=tri(h.q);
 rootseen.insert(rootkey(occ));xyseen.insert(profilekey(s));
}
vector<int> affected(const Move&m){
 vector<int> use;++clk;
 auto add=[&](int j,int t){if(stamp[j]!=clk){stamp[j]=clk;delta[j]=0;use.push_back(j);}delta[j]+=t;};
 for(int u:m.a)for(int j:inc[u])add(j,-1);
 for(int u:m.b)for(int j:inc[u])add(j,1);
 return use;
}
bool eval(Move&m){
 sort(m.a.begin(),m.a.end());sort(m.b.begin(),m.b.end());
 if(m.a==m.b||adjacent_find(m.b.begin(),m.b.end())!=m.b.end())return false;
 m.occ=occ;
 for(int u:m.a)for(int g:groups[u])m.occ[g]--;
 for(int u:m.b){
  if(u==cell[0][0]||u==cell[23][23]||(bit[u]&&!binary_search(m.a.begin(),m.a.end(),u)))return false;
  for(int g:groups[u])m.occ[g]++;
 }
 if(!constraints(m.occ))return false;
 m.root=rootkey(m.occ);m.score=m.raw=0;
 for(int j:affected(m)){int d=tri(L[j].q+delta[j])-tri(L[j].q);m.score+=L[j].w*d;m.raw+=d;}
 admissible++;return true;
}
bool propose(int d,int focus,int shape,Move&m){
 int n=shape==1?3:shape==2?4:2;
 m.a={focus};
 while(m.a.size()<n){int u=s[rnd(37)];if(find(m.a.begin(),m.a.end(),u)==m.a.end())m.a.push_back(u);}
 vector<pair<int,int>> A;for(int u:m.a)A.push_back(coord(d,u));
 for(int i=0;i<n;i++){
  int j=shape==2?(i^1):(i+1)%n;
  int u=target(d,A[i].first,A[j].second);
  if(u<0)return false;m.b.push_back(u);
 }
 trials++;return eval(m);
}
void apply(Move&m){
 for(int j:affected(m))L[j].q+=delta[j];
 for(int u:m.a){bit[u]=false;s.erase(find(s.begin(),s.end(),u));}
 for(int u:m.b){bit[u]=true;s.push_back(u);}
 rc+=m.raw;occ=m.occ;
 if(s.size()!=37||!constraints(occ))abort();
 rootseen.insert(m.root);xyseen.insert(profilekey(s));application++;
}
void save(const string&file){
 vector<int>T=s;sort(T.begin(),T.end());ofstream f(file);
 for(int u:T)f<<P[u].x<<" "<<P[u].y<<"\n";
}
void validate_score(){
 if(s.size()!=37||set<int>(s.begin(),s.end()).size()!=37)abort();
 int n=0;for(int i=2;i<37;i++)for(int j=1;j<i;j++)for(int k=0;k<j;k++){
  auto a=P[s[i]],b=P[s[j]],c=P[s[k]];
  n+=(b.x-a.x)*(c.y-a.y)==(c.x-a.x)*(b.y-a.y);
 }
 if(n!=rc)abort();
}
int main(int argc,char**argv){
 if(argc<6){cerr<<"usage: rectwalk allow.keys prefix seed seconds candidates...\n";return 2;}
 init();prefix=argv[2];rng.seed(stoul(argv[3]));int seconds=stoi(argv[4]);
 ifstream allow(argv[1]);string a,b;
 while(allow>>a>>b){if(a.size()!=24||b.size()!=23)abort();allowed.insert(a+" "+b);}
 if(allowed.empty())return 2;
 set<vector<int>> seen;
 for(int k=5;k<argc;k++){
  vector<int>v;if(load(argv[k],v)){sort(v.begin(),v.end());if(seen.insert(v).second)bank.push_back(v);}
 }
 if(bank.empty())return 3;
 cout<<"loaded roots "<<allowed.size()<<" admissible distinct seeds "<<bank.size()<<endl;
 auto start=chrono::steady_clock::now(),last=start;long long turns=0;
 for(int cycle=1;;cycle++){
  seed(bank[rnd(bank.size())]);
  int noim=0,local=rc,maxturn=3200+rnd(5200);
  for(int i=0;i<maxturn;i++){
   if(rc<best){
    validate_score();best=rc;save(prefix+".near.txt");
    cout<<"NEW rectwalk triples "<<best<<" turns "<<turns<<" cycle "<<cycle<<endl;
    if(best==0){save(prefix+".37.txt");cout<<"SAT by rectwalk"<<endl;return 0;}
    if(bank.size()<256){auto key=s;sort(key.begin(),key.end());if(seen.insert(key).second)bank.push_back(key);}
   }
   Move chosen;int have=0,bestcost=99999,kind=0;
   vector<int>bad;for(int j=0;j<L.size();j++)if(L[j].q>2)bad.push_back(j);
   for(int j=0;j<90;j++){
    int u=s[rnd(37)];
    if(j%3!=0&&!bad.empty()){
     auto &l=L[bad[rnd(bad.size())]];int h=rnd(l.q);
     for(int v:l.p)if(bit[v]){if(!h){u=v;break;}h--;}
    }
    int d=rnd(2),r=rnd(9),shape=r<5?0:r<8?1:2;
    Move m;if(!propose(d,u,shape,m))continue;
    int val=m.score*16+rnd(16);
    if(val<bestcost){chosen=move(m);bestcost=val;have=1;kind=d;}
   }
   if(have&&(chosen.score<=0||rnd(77)==0||noim>220&&rnd(13)==0)){
     apply(chosen);if(kind)familyB++;else familyA++;
     if(rc==0){validate_score();save(prefix+".37.txt");cout<<"SAT by rectwalk"<<endl;return 0;}
   }else if(i%5==1)for(int j:bad)L[j].w=min(27,L[j].w+1);
   if(rc<local){local=rc;noim=0;}else noim++;
   if(++turns%256==0){
    auto now=chrono::steady_clock::now();
    if(chrono::duration<double>(now-last).count()>=60){
     cout<<"progress "<<chrono::duration<double>(now-start).count()<<" turns "<<turns<<" trials "<<trials
         <<" feasible "<<admissible<<" applied "<<application<<" roots "<<rootseen.size()<<" xysd "<<xyseen.size()
         <<" best "<<best<<" XY-moves "<<familyA<<" SD-moves "<<familyB<<endl;last=now;
    }
    if(chrono::duration<double>(now-start).count()>=seconds){
     cout<<"END turns "<<turns<<" trials "<<trials<<" feasible "<<admissible<<" applied "<<application
         <<" roots "<<rootseen.size()<<" xysd "<<xyseen.size()<<" best "<<best<<" XY-moves "<<familyA<<" SD-moves "<<familyB<<endl;
     return 0;
    }
   }
   if(noim>880&&rnd(29)==0)break;
  }
 }
}

