#include <algorithm>
#include <array>
#include <bitset>
#include <iostream>
#include <fstream>
#include <vector>
#include <numeric>
using namespace std;const int N=132,L=60;using B=bitset<N>;using P=pair<int,int>;
int axis[24]={80,63,48,35,24,15,8,3,0,0,0,0,0,0,0,0,3,8,15,24,35,48,63,80};
int sw[24]={0,0,0,26,48,66,80,93,106,118,126,130,130,126,118,106,93,80,66,48,26,0,0,0};
int dw[12]={117,115,109,99,85,72,60,44,24,0,0,0};
int sCost[N],limit,Lw[L],j,n,group[N][4];B member[L],ban2[N],ban3[N][N];P cells[N][2];long long nodes;
bool col(P a,P b,P c){return (b.first-a.first)*(c.second-a.second)==(c.first-a.first)*(b.second-a.second);}
bool ok(vector<P> s){for(int i=0;i<s.size();i++)for(int k=0;k<i;k++)for(int h=0;h<k;h++)if(col(s[i],s[k],s[h]))return false;return true;}
struct St {B free;vector<int> s;array<int,L> occ;int spent=0;};
void take(St &v,int a){v.spent+=sCost[a];v.free.reset(a);v.free&=~ban2[a];for(int c:v.s)v.free&=~ban3[a][c];v.s.push_back(a);for(int g:group[a])v.occ[g]++;}
int capacity(int g){return g<24?(2-(g==j)):(g<48?1-(g-24==j):2);}
bool solve(St v){nodes++;while(true){if(v.s.size()+v.free.count()<18||v.spent>limit)return false;
for(int g=0;g<L;g++){if(v.occ[g]>capacity(g))return false;if(v.occ[g]==capacity(g))v.free&=~member[g];}
if(v.s.size()+v.free.count()<18)return false;if(v.s.size()==18){vector<P> selected={{j,j}};for(int i:v.s)for(P a:cells[i])selected.push_back(a);if(!ok(selected))abort();for(auto p:selected)cout<<p.first<<","<<p.second<<" ";cout<<endl;return true;}
int slack=limit-v.spent;int maxfin[L];for(int g=0;g<L;g++){int m=v.occ[g]+(v.free&member[g]).count();maxfin[g]=min(capacity(g),m);slack-=(capacity(g)-maxfin[g])*Lw[g];}if(slack<0)return false;B old=v.free;for(int i=v.free._Find_first();i<n;i=v.free._Find_next(i))if(sCost[i]>slack)v.free.reset(i);if(old!=v.free)continue;
B focus=v.free;int best=10000,forced=-1;for(int g=0;g<L;g++)if(Lw[g]){int req=maxfin[g]-slack/Lw[g]-v.occ[g];if(req<=0)continue;B cand=v.free&member[g];int count=cand.count();if(count<req)return false;if(count==req){forced=cand._Find_first();break;}if(count<best){best=count;focus=cand;}}
if(forced>=0){take(v,forced);continue;}int choice=-1,score=-1;for(int i=focus._Find_first();i<n;i=focus._Find_next(i)){int z=2*(ban2[i]&v.free).count();for(int k:v.s)z+=(ban3[i][k]&v.free).count();if(z>score){choice=i;score=z;}}if(choice<0)return false;St u=v;take(u,choice);if(solve(u))return true;v.free.reset(choice);}}
int main(){for(int x=0;x<24;x++)for(int y=x+1;y<24;y++)if((x+y)%2==0){cells[n][0]={x,y};cells[n][1]={y,x};group[n][0]=x;group[n][1]=y;group[n][2]=24+(x+y)/2;group[n][3]=48+(y-x)/2;sCost[n]=axis[x]+axis[y]+sw[(x+y)/2]+dw[(y-x)/2]-213;if(sCost[n]<0)abort();for(int g:group[n])member[g].set(n);n++;}if(n!=N)abort();for(int g=0;g<L;g++)Lw[g]=g<24?axis[g]:(g<48?sw[g-24]:dw[g-48]);Lw[48]=0;
for(int a=0;a<n;a++)for(int b=0;b<a;b++)for(int c=0;c<b;c++){bool bad=false;for(P A:cells[a])for(P B:cells[b])for(P C:cells[c])if(col(A,B,C))bad=true;if(bad){ban3[a][b].set(c);ban3[b][a].set(c);ban3[c][a].set(b);ban3[a][c].set(b);ban3[b][c].set(a);ban3[c][b].set(a);}}
for(j=0;j<12;j++){limit=72-axis[j]-sw[j];if(limit<0){cout<<"fixed "<<j<<" budget "<<limit<<" UNSAT arithmetic"<<endl;continue;}St s;s.free.set();s.occ.fill(0);for(int a=0;a<n;a++){ban2[a].reset();if(!ok({{j,j},cells[a][0],cells[a][1]}))s.free.reset(a);}for(int a=0;a<n;a++)for(int b=0;b<a;b++)if(!ok({{j,j},cells[a][0],cells[a][1],cells[b][0],cells[b][1]})){ban2[a].set(b);ban2[b].set(a);}
nodes=0;bool yes=solve(s);cout<<"fixed "<<j<<" budget "<<limit<<" nodes "<<nodes<<(yes?" SAT":" UNSAT")<<endl;if(yes)return 0;}}
