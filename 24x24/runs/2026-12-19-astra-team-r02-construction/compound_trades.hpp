// Composition of two (signed) exact four-cell exchanges; optional second native phase.
struct Trade6{array<int,6> p,m;};
vector<Trade6> t6;
vector<pair<int,bool>> t6Inc[N];
long long trade6Trials=0,trade6Feasible=0,trade6Accepted=0;

void initCompoundTrades(){
 const int sz=trades.size();
 vector<pair<array<int,4>,array<int,4>>> T;
 for(int k=0;k<2;k++)for(auto t:trades)T.push_back(k?make_pair(t.m,t.p):make_pair(t.p,t.m));
 vector<vector<int>> cache(576*576);
 set<pair<array<int,6>,array<int,6>>> S;
 auto index=[](int a,int b){if(a>b)swap(a,b);return a*576+b;};
 auto contains=[](auto a,int lo){return binary_search(a.begin(),a.end(),lo);};
 for(int j=0;j<T.size();j++){
  auto [P,Q]=T[j];array<int,8> sign;
  for(int k=0;k<4;k++){sign[k]=P[k];sign[k+4]=Q[k]+288;}
  for(int a=0;a<8;a++)for(int b=a+1;b<8;b++){
   int h=index((sign[a]+288)%576,(sign[b]+288)%576);
   for(int i:cache[h]){
    if(i%sz==j%sz)continue;
    auto [R,U]=T[i];bool incr=false;
    for(int p:P)if(contains(R,p))incr=true;
    for(int q:Q)if(contains(U,q))incr=true;
    if(incr)continue;
    array<int,8> pos{},neg{};int np=0,nq=0;
    for(int p:P)if(!contains(U,p))pos[np++]=p;
    for(int p:R)if(!contains(Q,p))pos[np++]=p;
    for(int q:Q)if(!contains(R,q))neg[nq++]=q;
    for(int q:U)if(!contains(P,q))neg[nq++]=q;
    if(np!=6||nq!=6)continue;
    array<int,6> x,y;copy_n(pos.begin(),6,x.begin());copy_n(neg.begin(),6,y.begin());
    sort(x.begin(),x.end());sort(y.begin(),y.end());if(x>y)swap(x,y);
    if(S.insert({x,y}).second)t6.push_back({x,y});
   }
   cache[index(sign[a],sign[b])].push_back(j);
  }
 }
 if(t6.size()!=114418)abort();
 for(int j=0;j<t6.size();j++){
  int balance[96]={};for(int u:t6[j].p){t6Inc[u].push_back({j,true});for(int k:rowOf[u])balance[k]++;}
  for(int u:t6[j].m){t6Inc[u].push_back({j,false});for(int k:rowOf[u])balance[k]--;}
  if(any_of(begin(balance),end(balance),[](int v){return v!=0;}))abort();
 }
 cout<<"compound four-direction 6-exchanges loaded "<<t6.size()<<endl;
}

bool tryTrade6(bool allowWorsen){
 trade6Trials++;
 int pt=-1;
 for(int i=0;i<8;i++){const auto &l=lines[bad[rnd(bad.size())]];if(l.q<=l.cap||l.cap!=2)continue;
  for(int h=0;h<8;h++){int v=l.v[rnd(l.v.size())];if(active[v]){pt=v;break;}}if(pt!=-1)break;}
 if(pt<0)pt=s[rnd(s.size())];
 int best=99999,bestIndex=-1;bool side=false;
 for(auto [t,remP]:t6Inc[pt]){
  const auto &A=remP?t6[t].p:t6[t].m;
  const auto &B=remP?t6[t].m:t6[t].p;
  if(!all_of(A.begin(),A.end(),[](int u){return active[u];})||!none_of(B.begin(),B.end(),[](int u){return active[u];}))continue;
  trade6Feasible++;
  vector<int> used;++testTicks;auto put=[&](int j,int d){if(tStamp[j]!=testTicks){used.push_back(j);tStamp[j]=testTicks;tDelta[j]=0;}tDelta[j]+=d;};
  for(int u:A)for(int j:inc[u])put(j,-1);
  for(int u:B)for(int j:inc[u])put(j,1);
  int delta=0;for(int j:used){L &l=lines[j];if(tDelta[j])delta+=l.w*(f(l.q+tDelta[j],l.m,l.cap)-f(l.q,l.m,l.cap));}
  if(delta<best||(delta==best&&rnd(2)==0)){best=delta;bestIndex=t;side=remP;}
 }
 if(bestIndex<0||best>(allowWorsen?3:0))return false;
 trade6Accepted++;
 const auto &A=side?t6[bestIndex].p:t6[bestIndex].m;
 const auto &B=side?t6[bestIndex].m:t6[bestIndex].p;
 for(int u:A){setv(u,-1);s.erase(find(s.begin(),s.end(),u));cool[u]=step;}
 for(int u:B){setv(u,1);s.push_back(u);cool[u]=step;}
 return true;
}
