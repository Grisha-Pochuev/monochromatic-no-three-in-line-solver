// Exact feasibility in one fixed four-direction fibre, one core (C++17).
#include <algorithm>
#include <array>
#include <bitset>
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
constexpr int N=288,G=96;
using Mask=bitset<N>;
using Cell=pair<int,int>;
array<Cell,N> pt;
array<array<int,4>,N> groups;
Mask gm[G],bad[N][N];
array<signed char,G> target{};
array<array<int,24>,24> cell;
int corner0,corner1;
chrono::steady_clock::time_point deadline;
unsigned long long nodes=0,leaves=0,forced=0;
bool stopped=false;
vector<int> solution;
bool col(Cell a,Cell b,Cell c){
 return (b.first-a.first)*(c.second-a.second)==(c.first-a.first)*(b.second-a.second);
}
struct State {Mask F;array<signed char,G> occ{};vector<int> s;};
bool put(State &S,int i){
 if(!S.F[i])return false;
 S.F.reset(i);
 for(int j:S.s)S.F&=~bad[i][j];
 S.s.push_back(i);
 if(i==corner0)S.F.reset(corner1);
 if(i==corner1)S.F.reset(corner0);
 for(int g:groups[i]){
  if(++S.occ[g]>target[g])return false;
  if(S.occ[g]==target[g])S.F&=~gm[g];
 }
 return true;
}
bool dfs(State S){
 nodes++;
 if((nodes&511)==0 && chrono::steady_clock::now()>=deadline)stopped=true;
 if(stopped)return false;
 while(true){
  if(S.s.size()==37){
   if(S.occ!=target)abort();
   solution=S.s;return true;
  }
  if(S.s.size()+S.F.count()<37){leaves++;return false;}
  int branch=-1,score=1000000,needed=0;
  bool update=false;
  for(int g=0;g<G;g++){
   int need=target[g]-S.occ[g];
   if(need<=0)continue;
   Mask M=gm[g]&S.F;
   const int k=M.count();
   if(k<need){leaves++;return false;}
   if(k==need){
    int i=M._Find_first();
    if(i==N||!put(S,i)){leaves++;return false;}
    update=true; forced++;break;
   }
   int q=need==1?k:k*(k-1)/2;
   if(q<score){branch=g;score=q;needed=need;}
  }
  if(update)continue;
  if(branch<0){leaves++;return false;}
  Mask M=gm[branch]&S.F;
  for(int i=M._Find_first();i<N;i=M._Find_next(i)){
   State A=S;
   if(!put(A,i))continue;
   if(needed==1){
    if(dfs(A))return true;
   }else{
    Mask H=M&A.F;
    for(int j=H._Find_next(i);j<N;j=H._Find_next(j)){
     State B=A;
     if(put(B,j)&&dfs(B))return true;
     if(stopped)return false;
    }
   }
   if(stopped)return false;
  }
  return false;
 }
}
int main(int argc,char**argv){
 if(argc!=4){cerr<<"usage: fibre profile.txt seconds output.txt\n";return 2;}
 auto t=chrono::steady_clock::now();deadline=t+chrono::seconds(stoi(argv[2]));
 for(auto& row:cell)row.fill(-1);
 int n=0;for(int x=0;x<24;x++)for(int y=0;y<24;y++)if((x+y)%2==0){
  pt[n]={x,y};cell[x][y]=n;
  groups[n]={x,24+y,48+(x+y)/2,72+(x-y+22)/2};
  for(int g:groups[n])gm[g].set(n);
  n++;
 }
 if(n!=N)abort();
 corner0=cell[0][0];corner1=cell[23][23];
 ifstream file(argv[1]);int x,y;Mask original;
 while(file>>x>>y){
  if(x<0||y<0||x>=24||y>=24||cell[x][y]<0||original[cell[x][y]])return 2;
  int i=cell[x][y]; original.set(i);for(int g:groups[i])target[g]++;
 }
 if(!file.eof()||original.count()!=37)return 2;
 if(any_of(target.begin(),target.end(),[](int g){return g>2;})){
  cout<<"INVALID-PROFILE: a direction already exceeds capacity two."<<endl;return 0;
 }
 for(int i=0;i<N;i++)for(int j=0;j<i;j++){
  Mask M;for(int k=0;k<N;k++)if(k!=i&&k!=j&&col(pt[i],pt[j],pt[k]))M.set(k);
  bad[i][j]=bad[j][i]=M;
 }
 State S;S.F.set();
 for(int g=0;g<G;g++)if(!target[g])S.F&=~gm[g];
 bool yes=dfs(S);
 cout<<(yes?"SAT":stopped?"UNKNOWN":"EXHAUSTED")<<" nodes "<<nodes<<" leaves "<<leaves<<" forced "<<forced
     <<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<endl;
 if(yes){
  if(solution.size()!=37)abort();
  for(int i=0;i<37;i++)for(int j=0;j<i;j++)for(int k=0;k<j;k++)if(col(pt[solution[i]],pt[solution[j]],pt[solution[k]]))abort();
  ofstream out(argv[3]);for(int i:solution)out<<pt[i].first<<" "<<pt[i].second<<"\n";
 }
}
