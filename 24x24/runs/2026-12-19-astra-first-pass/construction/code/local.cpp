#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <chrono>
#include <iostream>
#include <fstream>
#include <vector>
#include <string>
using namespace std; const int T=36,M=252; using P=pair<int,int>;using B=bitset<M>; using U=uint64_t;
struct Hit {short q,other;};P p[T],q[M];vector<Hit> aff[T];int bad[M];B avail; U cant[M][M];B nline[M][M];
int goal;long long subsets,pass,dfsNodes,hist[M+1];int maxEligible;vector<int> s; bool found;U keep,full=(1ull<<T)-1;
bool col(P x,P y,P z){return (x.first-z.first)*(y.second-z.second)==(y.first-z.first)*(x.second-z.second);}
void ext(B a){dfsNodes++;if(found)return;unsigned num=goal-s.size();if(a.count()<num)return;if(!num){found=true;cout<<"SAT ";for(int i=0;i<T;i++)if(keep>>i&1)cout<<p[i].first<<","<<p[i].second<<" ";for(int j:s)cout<<q[j].first<<","<<q[j].second<<" ";cout<<endl;return;}while(a.count()>=num){int u=a._Find_first();a.reset(u);B b=a;for(int v=b._Find_first();v<M;v=b._Find_next(v)){if(cant[u][v]&keep)b.reset(v);}for(int i:s)b&=~nline[u][i];s.push_back(u);ext(b);s.pop_back();if(found)return;}}
void enumerate(U del,int start,int remaining){if(found)return;if(!remaining){subsets++;auto m=avail.count();hist[m]++;maxEligible=max(maxEligible,(int)m);if(m>=goal){pass++;keep=full^del;ext(avail);}return;} for(int i=start;i<=T-remaining;i++){for(Hit h:aff[i])if(!(del>>h.other&1)){if(--bad[h.q]==0)avail.set(h.q);}enumerate(del|(1ull<<i),i+1,remaining-1);for(Hit h:aff[i])if(!(del>>h.other&1)){if(bad[h.q]++==0)avail.reset(h.q);}if(found)return;}}
int main(int argc,char**argv){ifstream f(argv[1]);for(auto& a:p)if(!(f>>a.first>>a.second))return 2;for(int i=0;i<T;i++)for(int j=0;j<i;j++)for(int k=0;k<j;k++)if(col(p[i],p[j],p[k]))return 3;int n=0;for(int x=0;x<24;x++)for(int y=0;y<24;y++)if((x+y)%2==0&&find(begin(p),end(p),P{x,y})==end(p))q[n++]={x,y};if(n!=M)return 4;for(int k=0;k<M;k++){for(int i=0;i<T;i++)for(int j=0;j<i;j++)if(col(p[i],p[j],q[k])){bad[k]++;aff[i].push_back({short(k),short(j)});aff[j].push_back({short(k),short(i)});}if(!bad[k])avail.set(k);for(int j=0;j<k;j++){U mask=0;for(int h=0;h<T;h++)if(col(q[k],q[j],p[h]))mask|=1ull<<h;cant[k][j]=cant[j][k]=mask;B ls;for(int h=0;h<M;h++)if(col(q[k],q[j],q[h]))ls.set(h);nline[k][j]=nline[j][k]=ls;}}for(int d=atoi(argv[2]);d<=atoi(argv[3]);d++){auto t=chrono::steady_clock::now();fill(begin(hist),end(hist),0);subsets=pass=dfsNodes=maxEligible=0;goal=d+1;enumerate(0,0,d);cout<<"d "<<d<<" subsets "<<subsets<<" capacity-pass "<<pass<<" max-candidates "<<maxEligible<<" search-nodes "<<dfsNodes<<" hist ";for(int h=0;h<=M;h++)if(hist[h])cout<<h<<":"<<hist[h]<<",";cout<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<" status "<<(found?"SAT":"NO-WITNESS-WITH-EXACTLY-d-DELETIONS")<<endl;if(found)return 0;}}
