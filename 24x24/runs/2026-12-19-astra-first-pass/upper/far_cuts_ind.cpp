/* Replay only: rebuild all maximal lines via determinants, verify every integer
 cover or contradiction and every claimed root status. No optimizer/framework. */
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;const int N=288;using Mask=bitset<N>;using W=vector<pair<int,long long>>;
vector<vector<int>>rr;vector<Mask>mm;vector<int>edge;array<pair<int,int>,N>pt;
struct Box{Mask yes,can;vector<int>L,U;};
bool prop(Box&q){
 for(int i=0;i<(int)rr.size();i++)if(q.L[i]>q.U[i])return false;
 for(;;){
  if((q.yes&~q.can).any()||q.yes.count()>37||q.can.count()<37)return false;
  Mask next=q.yes,allow=q.can;
  for(int i=0;i<(int)rr.size();i++){
   auto fixed=(mm[i]&q.yes);if(q.L[i]==0&&q.U[i]==2&&fixed.none())continue;
   auto avail=mm[i]&q.can;int a=fixed.count(),b=avail.count();
   if(a>q.U[i]||b<q.L[i])return false;
   if(a==q.U[i])allow&=~(mm[i]&~q.yes);
   if(b==q.L[i])next|=avail;
  }
  if(q.yes.count()==37)allow&=q.yes;if(q.can.count()==37)next|=q.can;
  if(next==q.yes&&allow==q.can)return true;q.yes=next;q.can=allow;
 }
}
bool dual(Box&q,const W&ws,int scale){
 array<long long,N>v;v.fill(scale);long long rhs=0;
 for(auto[k,w]:ws){assert(k>=0&&k<(int)rr.size()&&llabs(w)<1000000000);rhs+=w*(w>=0?q.U[k]:q.L[k]);for(int i:rr[k])v[i]-=w;}
 for(int i=0;i<N;i++){if(q.yes[i])rhs+=v[i];else if(q.can[i]&&v[i]>0)rhs+=v[i];}
 long long spare=rhs-37LL*scale;if(spare<0)return false; bool keep=q.yes.any();(void)keep;
 for(auto[k,w]:ws){if(w>0)q.L[k]=max<long long>(q.L[k],q.U[k]-spare/w);if(w<0)q.U[k]=min<long long>(q.U[k],q.L[k]+spare/(-w));}
 for(int i=0;i<N;i++)if(q.can[i]&&!q.yes[i]){if(v[i]>spare)q.yes.set(i);if(-v[i]>spare)q.can.reset(i);}
 return true;
}
W weights(){int m;cin>>m;assert(m>=0&&m<4000);W w;set<int>s;while(m--){int k;long long v;cin>>k>>v;assert(s.insert(k).second);w.push_back({k,v});}return w;}
int main(){
 int n=0;for(int x=0;x<24;x++)for(int y=0;y<24;y++)if((x+y)%2==0)pt[n++]={x,y};assert(n==288);
 set<vector<int>>lines;
 for(int i=0;i<N;i++)for(int j=0;j<i;j++){
  vector<int>l;auto[x,y]=pt[i];auto[u,v]=pt[j];for(int k=0;k<N;k++){auto[X,Y]=pt[k];if((X-x)*(v-y)==(Y-y)*(u-x))l.push_back(k);}
  if(l.size()>=3)lines.insert(l);
 }
 rr.assign(lines.begin(),lines.end());assert(rr.size()==3519);mm.resize(rr.size());
 for(int k=0;k<(int)rr.size();k++){for(int i:rr[k])mm[k].set(i);
  bool e=true;for(int i:rr[k]){auto[x,y]=pt[i];if(x!=0&&y!=0&&x!=23&&y!=23)e=false;}
  if(e&&rr[k].size()==12)edge.push_back(k);
 }assert(edge.size()==4);
 W base=weights();int ub=0;vector<int>cov(N);set<int>count;
 for(auto[k,w]:base){assert(k>=0&&k<(int)rr.size()&&w>=0);ub+=2*w;for(int i:rr[k])cov[i]+=w;if(w==80)count.insert(k);}
 assert(ub==8046&&*min_element(cov.begin(),cov.end())>=213);
 for(int k:edge)assert(count.count(k));assert(cov[0]+cov[11]-2*213==124&&cov[N-1]-213==64);
 int total;cin>>total; int exclusions=0;
 for(int z=0;z<total;z++){
  array<int,7>f;for(auto&i:f)cin>>i;int result,nw;cin>>result>>nw;assert(nw>=0&&nw<100);
  Box q={Mask(),~Mask(),vector<int>(rr.size(),0),vector<int>(rr.size(),2)};
  assert(dual(q,base,213));Mask fm;for(int i:f){assert(i>=0&&i<N);fm.set(i);}assert(fm.count()==7&&fm[0]&&fm[11]&&!fm[N-1]);
  for(int k:edge){auto m=mm[k]&fm;assert(m.count()==2);q.L[k]=2;q.yes|=m;q.can&=~(mm[k]&~m);}
  bool alive=prop(q)&&dual(q,base,213);
  for(int j=0;j<nw;j++){auto w=weights();if(alive)alive=prop(q)&&dual(q,w,1000000);}
  if(alive)alive=prop(q);
  assert(result==alive);exclusions+=!alive;
  for(int i=0;i<7;i++)cout<<(i?",":"")<<f[i];cout<<" "<<int(alive)<<"\n";
 }
 cerr<<"ROOT replay "<<total<<" checked, contradictions "<<exclusions<<"\n";assert(!cin.fail());
}

