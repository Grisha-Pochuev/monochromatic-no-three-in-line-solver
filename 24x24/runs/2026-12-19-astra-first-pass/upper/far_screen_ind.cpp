/* Independent exact screen for one edge with both extreme allowed cells.
   Coordinates, triples, and four disjoint families built separately. Reads
   checked integer weights of the 4 directions as 4*47 integers at z+23.
   Outputs sorted point IDs of each not-excluded complete boundary frame. */
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <tuple>
using namespace std;
struct Pt{int x,y;};
int wt[4][71],cost[288],cl[288][4],pin[24][24];
vector<Pt> pt; vector<int> fam[4][71], groups[4];
int main(){
 for(int d=0;d<4;++d)for(int z=-23;z<=46;++z)if(!(cin>>wt[d][z+23]))return 2;
 for(int x=0;x<24;++x)for(int y=0;y<24;++y)if((x+y)%2==0){
   int i=pt.size();pt.push_back({x,y});pin[x][y]=i;
   int t[4]={x,y,x+y,x-y};cost[i]=-213;
   for(int d=0;d<4;d++){int k=cl[i][d]=t[d]+23;cost[i]+=wt[d][k];fam[d][k].push_back(i);}
   if(cost[i]<0)return 3;
 }
 for(int d=0;d<4;d++)for(int k=0;k<70;k++)if(!fam[d][k].empty())groups[d].push_back(k);
 if(cost[pin[0][0]]+cost[pin[0][22]]!=124)return 4;
 int cnt=0,passed=0;
 for(int b=2;b<=22;b+=2)for(int ra=1;ra<=21;ra+=2)for(int rb=ra+2;rb<=21;rb+=2)
 for(int ta=1;ta<=21;ta+=2)for(int tb=ta+2;tb<=21;tb+=2){
  cnt++;array<int,7> ff={pin[0][0],pin[0][22],pin[b][0],pin[23][ra],pin[23][rb],pin[ta][23],pin[tb][23]};sort(ff.begin(),ff.end());
  int sc=0;for(int i:ff)sc+=cost[i];if(sc>165)continue;
  auto col=[](const Pt&a,const Pt&b,const Pt&t){return (b.x-a.x)*(t.y-a.y)==(b.y-a.y)*(t.x-a.x);};
  bool valid=true;for(int i=0;i<7&&valid;i++)for(int j=0;j<i&&valid;j++)for(int k=0;k<j;k++)if(col(pt[ff[i]],pt[ff[j]],pt[ff[k]]))valid=false;
  if(!valid)continue;
  bool avail[288]={};for(size_t m=0;m<pt.size();m++){
   const Pt&t=pt[m];if(!t.x||!t.y||t.x==23||t.y==23||sc+cost[m]>165)continue;
   bool ok=true;for(int i=0;i<7&&ok;i++)for(int j=0;j<i;j++)if(col(pt[ff[i]],pt[ff[j]],t))ok=false;
   avail[m]=ok;
  }
  int lost[4]={},proj[4]={};
  for(int d=0;d<4;d++){
   array<int,31> dp;dp.fill(100000);dp[0]=0;
   for(int k:groups[d]){
    int cap=2;for(int i:ff)cap-=(cl[i][d]==k);
    int s1=100000,s2=100000,num=0;
    for(int i:fam[d][k])if(avail[i]){
     num++;int z=cost[i];if(z<s1){s2=s1;s1=z;}else if(z<s2)s2=z;
    }
    int w=wt[d][k];lost[d]+=max(0,cap-num)*w;
    array<int,31> n;for(int q=0;q<31;q++){
     n[q]=dp[q]+w*cap;
     if(cap>=1&&q>=1&&num>=1)n[q]=min(n[q],dp[q-1]+s1+(cap-1)*w);
     if(cap==2&&q>=2&&num>=2)n[q]=min(n[q],dp[q-2]+s1+s2);
    }
    dp=n;
   }
   proj[d]=dp[30];
  }
  int L=lost[0]+lost[1]+lost[2]+lost[3];
  for(int d=0;d<4;d++)if(sc+L-lost[d]+proj[d]>165)valid=false;
  if(!valid)continue;
  passed++;for(int q=0;q<7;q++)cout<<(q?",":"")<<ff[q];cout<<"\n";
 }
 cerr<<"Raw "<<cnt<<"; passing "<<passed<<"\n";return cnt!=33275;
}

