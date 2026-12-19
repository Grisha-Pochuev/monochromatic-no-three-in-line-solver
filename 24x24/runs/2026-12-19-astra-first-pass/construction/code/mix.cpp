#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <utility>
#include <vector>
#include <random>
using namespace std;using P=pair<int,int>;struct Row{vector<P> v;int w=0,u=2;};
int n,p,mode,c,d,goal,scale,budget;vector<P> pts;vector<vector<P>> orbs;vector<int> weight,sz;vector<Row> R;vector<int> priced;vector<vector<P>> belongs;mt19937 rng;long long nodes;bool stopped;vector<int> found;chrono::steady_clock::time_point deadline;
set<P> allowed;P transform(P q){auto[x,y]=q;if(mode==1)return {c-x,d-y};if(mode==2)return {y+c,x-c};if(mode==3)return {c-x,y};return {x,d-y};}
int wxy(int x,int y,int u,int v){static int a[]={80,63,48,35,24,15,8,3,0,0,0,0,0,0,0,0,3,8,15,24,35,48,63,80},s[]={0,0,0,0,0,0,26,0,48,0,66,0,80,0,93,0,106,0,118,0,126,0,130,0,130,0,126,0,118,0,106,0,93,0,80,0,66,0,48,0,26,0,0,0,0,0,0},t[]={0,0,0,0,0,0,0,24,0,44,0,60,0,72,0,85,0,99,0,109,0,115,0,117,0,115,0,109,0,99,0,85,0,72,0,60,0,44,0,24,0,0,0,0,0,0,0};if(x==u)return a[x];if(y==v)return a[y];if(x+y==u+v)return s[x+y];if(x-y==u-v)return t[x-y+23];return 0;}
int exc(P q){auto[x,y]=q;return wxy(x,y,x,y+1)+wxy(x,y,x+1,y)+wxy(x,y,x+1,y+1)+wxy(x,y,x+1,y-1)-scale;}
void init(){scale=213;budget=8046-goal*scale;map<P,int> ids;pts.clear();orbs.clear();sz.clear();weight.clear();R.clear();priced.clear();set<vector<P>> seen;
for(int x=0;x<24;x++)for(int y=0;y<24;y++)if((x+y)%2==p){P a={x,y};pts.push_back(a);if(!allowed.count(a))continue; P b=a;if(min(b.first,b.second)<0||max(b.first,b.second)>23||(b.first+b.second)%2!=p)continue;
 vector<P> o={a};if(b!=a)o.push_back(b);if(mode==1&&o.size()==1)continue;sort(o.begin(),o.end());if(seen.insert(o).second){int i=orbs.size();orbs.push_back(o);sz.push_back(o.size());int w=0;for(auto u:o){ids[u]=i;w+=exc(u);}weight.push_back(w);}}
n=orbs.size();map<array<int,3>,vector<int>> lines;for(int i=0;i<pts.size();i++)for(int j=0;j<i;j++){auto[x,y]=pts[i];auto[u,v]=pts[j];int a=y-v,b=u-x,g=gcd(a,b);a/=g;b/=g;if(a<0||(a==0&&b<0))a=-a,b=-b;auto &vec=lines[{a,b,a*x+b*y}];if(vec.empty()){for(int k=0;k<pts.size();k++)if(a*pts[k].first+b*pts[k].second==a*x+b*y)vec.push_back(k);}}
map<vector<P>,int> tables;for(auto& it:lines){auto &v=it.second;if(v.size()<3)continue;auto[x,y]=pts[v[0]];auto[u,z]=pts[v[1]];int w=wxy(x,y,u,z);map<int,int> count;for(int k:v){auto it=ids.find(pts[k]);if(it!=ids.end())count[it->second]++;}vector<P> t(count.begin(),count.end());int sum=0;for(auto [i,b]:t)sum+=b;if(sum<=2&&!w)continue;tables[t]+=w;}
for(auto &[v,w]:tables)R.push_back({v,w,2});for(int k=0;k<R.size();k++)if(R[k].w)priced.push_back(k);belongs.assign(n,{});for(int k=0;k<R.size();k++)for(auto [i,b]:R[k].v)belongs[i].push_back({k,b});}
struct State{vector<signed char> v;vector<short> mn,mx;int count=0,left=0,cost=0;};
void assign(State&s,int i,int f){if(s.v[i]!=-1)abort();s.v[i]=f;if(f){s.count+=sz[i];s.cost+=weight[i];}else s.left-=sz[i];for(auto [r,b]:belongs[i]){if(f)s.mn[r]+=b;else s.mx[r]-=b;}}
bool dfs(State s){nodes++;if(!(nodes%256)&&chrono::steady_clock::now()>=deadline)stopped=true;if(stopped)return false;vector<int> mins(R.size());while(true){if(s.count>goal||s.left<goal)return false;int slack=budget-s.cost;for(int k:priced)slack-=R[k].w*(2-min<int>(s.mx[k],2));if(slack<0)return false;for(int k:priced)mins[k]=max(0,min<int>(2,s.mx[k])-slack/R[k].w);
 bool change=false;for(int i=0;i<n;i++)if(s.v[i]<0){if(s.count+sz[i]>goal||weight[i]>slack){assign(s,i,0);change=true;}else if(s.left-sz[i]<goal){assign(s,i,1);change=true;}}
 for(int r=0;r<R.size();r++){if(s.mn[r]>2||s.mx[r]<mins[r])return false;if(s.mx[r]==s.mn[r])continue;
 if(s.mn[r]==0&&s.mx[r]>=mins[r]+2)continue;
 for(auto [i,b]:R[r].v)if(s.v[i]<0){if(s.mn[r]+b>2){assign(s,i,0);change=true;}else if(s.mx[r]-b<mins[r]){assign(s,i,1);change=true;}}}
 if(!change)break;}
 if(s.count==goal){if(any_of(s.mn.begin(),s.mn.end(),[](int v){return v>2;}))abort();found.clear();for(int i=0;i<n;i++)if(s.v[i]==1)found.push_back(i);return true;} double best=-1;int who=-1;vector<double> scores(n);
 for(int r=0;r<R.size();r++){if(s.mx[r]<=2&&s.mn[r]>=mins[r])continue;int free=s.mx[r]-s.mn[r],need=max(0,mins[r]-s.mn[r]);double v=need? (40.0+R[r].w*0.0001)/(1.+free-need):(s.mn[r]==1?1.0:.01)/(1.+free);
 for(auto[i,b]:R[r].v)if(s.v[i]<0)scores[i]+=v*b;}
 for(int i=0;i<n;i++)if(s.v[i]<0){scores[i]*=0.99+0.02*(rng()%1000)/1000.;if(scores[i]>best){best=scores[i];who=i;}}
 if(who<0)return false;State t=s;assign(t,who,1);if(dfs(move(t)))return true;assign(s,who,0);return dfs(move(s));}
int main(int argc,char**argv){if(argc!=5)return 2;vector<set<P>> sources(4);for(int h=0;h<4;h++){ifstream f(argv[1+h]);int x,y;while(f>>x>>y){if(x<0||y<0||x>=24||y>=24||(x+y)%2)return 3;sources[h].insert({x,y});}if(sources[h].size()!=36)return 4;}int nr=0;for(int u=0;u<4;u++)for(int v=u;v<4;v++)for(int k=0;k<4;k++)if(u!=v||k){allowed=sources[u];for(auto pt:sources[v]){auto[x,y]=pt;if(k&1)swap(x,y);if(k&2)x=23-x,y=23-y;allowed.insert({x,y});}
p=0;mode=0;c=d=0;goal=37;rng.seed(20261222);init();State st;st.v.assign(n,-1);st.mn.assign(R.size(),0);st.mx.assign(R.size(),0);for(int r=0;r<R.size();r++)for(auto [i,b]:R[r].v)st.mx[r]+=b;st.left=accumulate(sz.begin(),sz.end(),0);nodes=0;stopped=false;deadline=chrono::steady_clock::now()+chrono::seconds(2);bool ok=dfs(move(st));cout<<"pair "<<u<<" "<<v<<" symmetry "<<k<<" union "<<n<<" nodes "<<nodes<<" status "<<(ok?"SAT":stopped?"UNKNOWN":"EXHAUSTED")<<endl;if(ok){for(int i:found)for(auto [x,y]:orbs[i])cout<<x<<" "<<y<<endl;return 0;}nr+=(!stopped);}cout<<"ALL "<<nr<<"/36"<<endl;}
