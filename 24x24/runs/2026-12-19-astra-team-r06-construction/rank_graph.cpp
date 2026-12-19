// Fixed degree-two row/column incidence types, with global parity-preserving rank changes.
#define main r02_base_repair_only
#include "../2026-12-19-astra-team-r02-construction/global_repair.cpp"
#undef main
#include <cmath>
#include <cassert>
#include <deque>
#include <filesystem>
#include <sstream>
namespace rr {
using Board=array<int,37>;
using Ranks=array<array<int,24>,2>;
vector<pair<int,int>> swaps;
array<int,3519> occ{},w{};
vector<vector<int>> foundations;
int rawscore=0,score=0,allbest=10000;
long long trials=0,accepted=0,blocks=0,enumerated=0,new36=0;
string out;
chrono::steady_clock::time_point deadline;
struct Seed{Board a;int quality;int control;string key;};
set<vector<int>> valid36;
int triangles(int q){return q<=2?0:q*(q-1)*(q-2)/6;}
int direct(const Board& s){
 int n=0;
 for(int k=2;k<37;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++){
  auto [x,y]=pts[s[i]];auto [u,v]=pts[s[j]];auto [r,h]=pts[s[k]];
  n+=(u-x)*(h-y)==(r-x)*(v-y);
 }
 return n;
}
Ranks identity(){Ranks q;for(auto&r:q)iota(r.begin(),r.end(),0);return q;}
Board image(const Seed&a,const Ranks&r){
 Board b;for(int i=0;i<37;i++){auto[x,y]=pts[a.a[i]];b[i]=id[r[0][x]][r[1][y]];}return b;
}
string type(const Board& q){
 vector<int> A[48];int parity[48];for(int i=0;i<48;i++)parity[i]=(i%24)&1;
 for(int p:q){auto[x,y]=pts[p];A[x].push_back(24+y);A[24+y].push_back(x);}
 bool done[48]={};
 vector<array<int,4>> s;
 for(int u=0;u<48;u++)if(!done[u]){
  int p=parity[u],left=0,right=0,edges=0;deque<int> queue={u};done[u]=true;
  while(!queue.empty()){
   int j=queue.front();queue.pop_front();if(parity[j]!=p||A[j].size()>2)abort();
   (j<24?left:right)++;edges+=A[j].size();
   for(int k:A[j])if(!done[k]){done[k]=true;queue.push_back(k);}
  }
  s.push_back({p,left,right,edges/2});
 }
 sort(s.begin(),s.end());ostringstream b;
 for(auto k:s)b<<k[0]<<","<<k[1]<<","<<k[2]<<","<<k[3]<<";";
 return b.str();
}
vector<int> canon36(vector<int> a){
 vector<int> c(36,N);
 for(int t=0;t<4;t++){
  vector<int> b;
  for(int j:a){auto[x,y]=pts[j];if(t&1)swap(x,y);if(t&2)x=23-x,y=23-y;b.push_back(id[x][y]);}
  sort(b.begin(),b.end());c=min(c,b);
 }
 return c;
}
void touch(int u,int delta){
 for(int j:inc[u]){
  int before=occ[j],after=before+delta;
  if(after<0)abort();occ[j]=after;
  int d=triangles(after)-triangles(before);
  rawscore+=d;score+=d*w[j];
 }
}
void jump(const Board&a,const Board&b){
 for(int i=0;i<37;i++)if(a[i]!=b[i])touch(a[i],-1);
 for(int i=0;i<37;i++)if(a[i]!=b[i])touch(b[i],1);
}
void reset(const Board&a){
 occ.fill(0);w.fill(1);rawscore=score=0;
 for(int x:a)touch(x,1);
 if(direct(a)!=rawscore)abort();
}
void logsave(const string& f,const Board& a){
 vector<int> p(a.begin(),a.end());sort(p.begin(),p.end());save(f,p);
}
bool report(const Board&a,const Seed&k){
 if(rawscore<allbest){
  if(set<int>(a.begin(),a.end()).size()!=37||direct(a)!=rawscore)abort();
  allbest=rawscore;logsave(out+".near.txt",a);
  cout<<"NEW exact triples "<<allbest<<" trials "<<trials<<" input "<<k.control
      <<" type "<<k.key<<endl;
 }
 if(!rawscore){logsave(out+".37.txt",a);return true;}
 if(rawscore<=3){
  vector<int> failed;
  for(int j=0;j<3519;j++)if(occ[j]>2)failed.push_back(j);
  for(int i=0;i<37;i++){
   bool shared=true;
   for(int j:failed)if(occ[j]!=3||find(inc[a[i]].begin(),inc[a[i]].end(),j)==inc[a[i]].end()){shared=false;break;}
   if(!shared)continue;
   vector<int> b(a.begin(),a.end());b.erase(b.begin()+i);
   if(!check(b))abort();
   auto z=canon36(b);
   if(valid36.insert(z).second){
    ++new36;save(out+".joined36."+to_string(new36)+".txt",z);
    cout<<"NEW radius-independent 36 file "<<new36<<" input "<<k.control<<endl;
   }
  }
 }
 return false;
}
vector<Seed> prepare(){
 map<string,Seed> seen;
 for(int i=0;i<3;i++){
  const auto& base=foundations[i];set<int> used(base.begin(),base.end());
  int ax[24]={},ay[24]={};
  for(int q:base){auto[x,y]=pts[q];ax[x]++;ay[y]++;}
  for(int p=0;p<N;p++)if(!used.count(p)&&ax[pts[p].first]<2&&ay[pts[p].second]<2){
   Seed z;copy(base.begin(),base.end(),z.a.begin());z.a[36]=p;z.control=i+1;
   z.quality=direct(z.a);z.key=type(z.a);
   auto k=seen.find(z.key);if(k==seen.end()||z.quality<k->second.quality)seen[z.key]=z;
  }
 }
 vector<Seed> V;for(auto& x:seen)V.push_back(x.second);
 sort(V.begin(),V.end(),[](auto&a,auto&b){return make_pair(a.quality,a.key)<make_pair(b.quality,b.key);});
 return V;
}
void reweight(){
 score=0;for(int i=0;i<3519;i++){
   if(occ[i]>2)w[i]=min(w[i]+2,23);
   else if(rnd(12)==0)w[i]=max(1,w[i]-1);
   score+=w[i]*triangles(occ[i]);
 }
}
bool nowdone(){return chrono::steady_clock::now()>=deadline;}
}
int main(int argc,char**argv){
 using namespace rr;
 if(argc!=7){cerr<<"usage: rank_graph prefix seed seconds three-36-files\n";return 2;}
 init();out=argv[1];rng.seed(stoul(argv[2]));int seconds=stoi(argv[3]);
 for(int i=4;i<7;i++){
  vector<int> a;int x,y;ifstream f(argv[i]);
  while(f>>x>>y){
   if(x<0||x>=24||y<0||y>=24||(x+y)%2)return 2;
   a.push_back(id[x][y]);
  }
  if(a.size()!=36||set<int>(a.begin(),a.end()).size()!=36||!check(a))return 2;
  sort(a.begin(),a.end());foundations.push_back(a);valid36.insert(canon36(a));
 }
 for(int i=0;i<24;i++)for(int j=i+2;j<24;j+=2)swaps.push_back({i,j});
 assert(swaps.size()==132);
 auto bank=prepare();if(bank.empty())return 2;
 auto start=chrono::steady_clock::now(),last=start;deadline=start+chrono::seconds(seconds);
 cout<<"START "<<bank.size()<<" distinct coloured incidence types; seed best "<<bank[0].quality<<endl;
 // For each different source which has the representative of at least one type,
 // examine the entire finite Cartesian product of one same-parity X and Y swap.
 for(int c=1;c<=3;c++){
  auto i=find_if(bank.begin(),bank.end(),[&](const Seed&a){return a.control==c;});
  if(i==bank.end())continue;
  const auto&z=*i;
  long long amount=0;
  reset(z.a);
  if(report(z.a,z))return 0;
  for(auto[a,b]:swaps)for(auto[c,d]:swaps){
   Ranks r=identity();swap(r[0][a],r[0][b]);swap(r[1][c],r[1][d]);auto q=image(z,r);
   jump(z.a,q);if(report(q,z))return 0;jump(q,z.a);
   amount++;trials++;
   if(trials%512==0&&nowdone()){cout<<"CAP finite two-swap source "<<z.control<<" tested "<<amount<<endl;return 0;}
  }
  enumerated+=amount;
  cout<<"EXHAUSTED finite two-swap type "<<z.key<<" source "<<c<<" tried "<<amount<<endl;
 }
 long long epochs=0;
 while(!nowdone()){
  const Seed& where=bank[(epochs%bank.size())];Ranks r=identity();
  Board a=where.a;reset(a);epochs++;
  for(int step=0;step<12000&&!nowdone();step++){
   Ranks s=r;
   const int action=rnd(12),d=rnd(2);
   if(action<9){auto[i,j]=swaps[rnd(swaps.size())];swap(s[d][i],s[d][j]);}
   else if(action<11){for(int w=0;w<2;w++){auto[i,j]=swaps[rnd(swaps.size())];swap(s[w][i],s[w][j]);}}
   else {
    const int parity=rnd(2);
    vector<int> labels;for(int i=parity;i<24;i+=2)labels.push_back(i);
    shuffle(labels.begin(),labels.end(),rng);
    int l=3+rnd(6);vector<int> ranks;
    for(int i=0;i<l;i++)ranks.push_back(s[d][labels[i]]);
    shuffle(ranks.begin(),ranks.end(),rng);
    for(int i=0;i<l;i++)s[d][labels[i]]=ranks[i];
    blocks++;
   }
   Board b=image(where,s);int old=score;
   jump(a,b);int delta=score-old;trials++;
   const double temp=.38+1.6*(1.-(step%1000)/1000.);
   bool accept=delta<=0||generate_canonical<double,53>(rng)<exp(-delta/temp);
   if(accept){r=s;a=b;accepted++;if(report(a,where))return 0;}else jump(b,a);
   if(step%113==112)reweight();
   if(trials%16384==0&&chrono::duration<double>(chrono::steady_clock::now()-last).count()>=60){
    cout<<"progress "<<trials<<" accepted "<<accepted<<" block offers "<<blocks<<" epochs "<<epochs<<" best "<<allbest<<endl;last=chrono::steady_clock::now();
   }
  }
 }
 cout<<"END trials "<<trials<<" accepted "<<accepted<<" block offers "<<blocks<<" finite swaps "<<enumerated
     <<" epochs "<<epochs<<" best "<<allbest<<" new local 36 "<<new36
     <<" elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
