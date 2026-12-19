// Fixed modular fragments, rebuilt by all-line exact search.  One native CPU.
#define main r02_positional_repair_driver
#include "../2026-12-19-astra-team-r02-construction/global_repair.cpp"
#undef main
#include <filesystem>
namespace residues {
using namespace std;
array<Bits,4> cellset;
int paint[N];array<array<int,N>,4> isometry;
vector<int> frozen,chosen,hit;
array<int,96> taken;
array<Bits,N> preblock;
array<int,N> branchWeight;
long long visits=0,limit=0;
chrono::steady_clock::time_point deadline;
bool capped=false;
struct Job {int keep; vector<int> p; int priority;};
int residue(int x,int y){
 int u=(x+y)/2,v=(x-y)/2;
 return 2*(u%2) + ((v%2+2)%2);
}
void selfcheck(){
 init();initRepair();
 for(int q=0;q<N;q++){
  auto [x,y]=pts[q];paint[q]=residue(x,y);cellset[paint[q]].set(q);
  for(int t=0;t<4;t++){
   int a=x,b=y;if(t&1)swap(a,b);if(t&2)a=23-a,b=23-b;
   isometry[t][q]=id[a][b];
  }
 }
 for(const auto& l:lines){
  unsigned r=0;for(int u:l.v)r|=1u<<paint[u];
  if(__builtin_popcount(r)>2)abort();
 }
 if(int(cellset[0].count()+cellset[1].count()+cellset[2].count()+cellset[3].count())!=N)abort();
 for(int t=0;t<4;t++)for(int k=0;k<4;k++){
  int j=paint[isometry[t][cellset[k]._Find_first()]];
  for(int u=cellset[k]._Find_first();u<N;u=cellset[k]._Find_next(u))if(paint[isometry[t][u]]!=j)abort();
 }
}
vector<int> readfile(const string& filename){
 ifstream f(filename);vector<int> v;int x,y;
 while(f>>x>>y){
  if(x<0||x>=24||y<0||y>=24||(x+y)%2)return {};
  v.push_back(id[x][y]);
 }
 sort(v.begin(),v.end());
 if(!f.eof()||v.size()!=36||adjacent_find(v.begin(),v.end())!=v.end()||!check(v))return {};
 return v;
}
pair<int,vector<int>> canonical(int keep,const vector<int>&p){
 pair<int,vector<int>> best={16,{}};
 for(int t=0;t<4;t++){
  vector<int> A;int k=0;
  for(int h=0;h<4;h++)if(keep>>h&1)
    k|=1<<paint[isometry[t][cellset[h]._Find_first()]];
  for(int u:p)A.push_back(isometry[t][u]);
  sort(A.begin(),A.end());best=min(best,make_pair(k,A));
 }
 return best;
}
int corners(int u){
 if(u==id[0][0])return id[23][23];
 if(u==id[23][23])return id[0][0];
 return -1;
}
bool dfs(Bits b,int cost){
 if(++visits>limit || (visits%1024==0&&chrono::steady_clock::now()>=deadline)){capped=true;return false;}
 int need=37-frozen.size()-chosen.size();
 if(!need){hit=frozen;hit.insert(hit.end(),chosen.begin(),chosen.end());if(!check(hit))abort();return true;}
 if((int)b.count()<need||cost>165)return false;
 int m[96]={},tot[4]={},lower;
 bool trimmed;
 do {
  trimmed=false;fill(tot,tot+4,0);lower=cost;
  for(int g=0;g<96;g++){
   int avail=(b&part[g]).count();m[g]=min(2-taken[g],avail);
   lower+=price[g]*(2-taken[g]-m[g]);tot[g/24]+=m[g];
  }
  if(lower>165||*min_element(tot,tot+4)<need)return false;
  int slack=165-lower;
  for(int u=b._Find_first();u<N;u=b._Find_next(u))
     if(exc[u]>slack){b.reset(u);trimmed=true;}
 } while(trimmed);
 // An arbitrary completion decomposes into residue classes. Each residue
 // separately obeys the free capacity in every line family.
 int separated=0;
 for(int k=0;k<4;k++){
  Bits bk=b&cellset[k];
  if(bk.none())continue;
  int C[4]={};
  for(int g=0;g<96;g++)C[g/24]+=min(m[g],(int)(bk&part[g]).count());
  separated+=*min_element(C,C+4);
 }
 if(separated<need)return false;
 Bits focus=b;
 int least=999,slack=165-lower;
 for(int g=0;g<96;g++)if(m[g]>0){
  int mandatory=max(m[g]+need-tot[g/24],price[g]?m[g]-slack/price[g]:0);
  if(mandatory>0){
   Bits q=b&part[g];int n=q.count();
   if(n<mandatory)return false;
   int t=(2*n)/(1+mandatory);
   if(t<least){least=t;focus=q;}
  }
 }
 int pivot=-1,score=-1000000;
 for(int u=focus._Find_first();u<N;u=focus._Find_next(u)){
  int s=branchWeight[u]-5*exc[u];
  for(int g:rowOf[u])s+=min(40,price[g])*(3-taken[g])/(1+(int)(b&part[g]).count());
  if(s>score){pivot=u;score=s;}
 }
 if(pivot<0)return false;
 b.reset(pivot);
 Bits next=b&~preblock[pivot];
 for(int u:chosen)next&=~geo(pivot,u);
 int v=corners(pivot);if(v>=0)next.reset(v);
 for(int g:rowOf[pivot]){++taken[g];if(taken[g]==2)next&=~part[g];}
 chosen.push_back(pivot);
 if(dfs(next,cost+exc[pivot]))return true;
 chosen.pop_back();for(int g:rowOf[pivot])--taken[g];
 if(capped)return false;
 return dfs(b,cost);
}
string bitword(int mask){string t;for(int i=0;i<4;i++)t+=char('0'+(mask>>i&1));return t;}
int search(const Job& j){
 frozen=j.p;chosen.clear();taken.fill(0);visits=0;capped=false;
 Bits b;int cost=0;
 for(int k=0;k<4;k++)if(!(j.keep>>k&1))b|=cellset[k];
 if(!check(frozen))abort();
 for(int q:frozen){
  if(corners(q)>=0){b.reset(corners(q));if(find(frozen.begin(),frozen.end(),corners(q))!=frozen.end())return 0;}
  cost+=exc[q];for(int g:rowOf[q])taken[g]++;
 }
 for(int g=0;g<96;g++)if(taken[g]==2)b&=~part[g];
 for(size_t x=1;x<frozen.size();x++)for(size_t y=0;y<x;y++)b&=~geo(frozen[x],frozen[y]);
 for(int u=b._Find_first();u<N;u=b._Find_next(u)){
  preblock[u].reset();branchWeight[u]=rnd(81);
  for(int v:frozen)preblock[u]|=geo(u,v);
  // A line with one fixed and one free cell cannot meet a third residue.
  if((b&preblock[u]&~cellset[paint[u]]).any())abort();
 }
 if(dfs(b,cost))return 1;
 return capped?-1:0;
}
}
int main(int argc,char**argv){
 using namespace residues;
 if(argc<7){cerr<<"usage: residue_rebuild prefix seed seconds nodes witnesses...\n";return 2;}
 string pre=argv[1];rng.seed(stoul(argv[2]));
 int seconds=stoi(argv[3]);limit=stoll(argv[4]);if(seconds<1||limit<1)return 2;
 selfcheck();
 array<set<vector<int>>,4> fragments;
 set<vector<int>> seen_board;
 int nfile=0;
 for(int a=5;a<argc;a++){
  auto S=readfile(argv[a]);if(S.empty()){cerr<<"bad input "<<filesystem::path(argv[a]).filename().string()<<"\n";return 2;}
  nfile++;if(!seen_board.insert(S).second)continue;
  for(int t=0;t<4;t++){
   array<vector<int>,4> f;
   for(int u:S){int v=isometry[t][u];f[paint[v]].push_back(v);}
   for(int r=0;r<4;r++){sort(f[r].begin(),f[r].end());fragments[r].insert(f[r]);}
  }
 }
 if(const char* list=getenv("RESIDUE_RELAXED_LIST")){
  ifstream f(list);if(!f)return 2;
  string name;int used=0,full=0,dropped=0;
  while(getline(f,name)){
   if(name.empty())continue;
   ifstream g(name);int x,y;vector<int> raw;
   while(g>>x>>y){
    if(x<0||x>=24||y<0||y>=24||(x+y)%2)abort();
    raw.push_back(id[x][y]);
   }
   if(!g.eof()||raw.size()<36||raw.size()>38||set<int>(raw.begin(),raw.end()).size()!=raw.size())abort();
   used++;
   for(int t=0;t<4;t++){
    array<vector<int>,4> ff;
    for(int u:raw){int v=isometry[t][u];ff[paint[v]].push_back(v);}
    for(int r=0;r<4;r++){
     auto &q=ff[r];sort(q.begin(),q.end());
     if(check(q)){full+=fragments[r].insert(q).second;continue;}
     // One deletion in the residue itself is permitted; no invalid fragment is ever added.
     for(size_t i=0;i<q.size();i++){
      vector<int> h=q;h.erase(h.begin()+i);
      if(check(h))dropped+=fragments[r].insert(h).second;
     }
    }
   }
  }
  cout<<"RELAXED source boards "<<used<<" clean whole fragments newly added "<<full
      <<" clean deletion fragments newly added "<<dropped<<endl;
 }
 vector<vector<int>> bank4[4];
 for(int i=0;i<4;i++)bank4[i].assign(fragments[i].begin(),fragments[i].end());
 vector<vector<bool>> adjacency[4][4];
 set<pair<int,vector<int>>> prior;
 if(const char* old=getenv("RESIDUE_EXHAUSTED_LEDGER")){
  ifstream f(old);if(!f)return 2;
  string line;while(getline(f,line)){
   istringstream in(line);string bits,state,z;int n;long long k;
   if(!(in>>bits>>n)||bits.size()!=4||n<1||n>36)abort();
   int mask=0;for(int i=0;i<4;i++){if(bits[i]!='0'&&bits[i]!='1')abort();if(bits[i]=='1')mask|=1<<i;}
   vector<int> p;
   for(int a=0;a<n;a++){
    if(!(in>>z))abort();size_t c=z.find(',');if(c==string::npos)abort();
    int x=stoi(z.substr(0,c)),y=stoi(z.substr(c+1));if(x<0||x>=24||y<0||y>=24||(x+y)%2)abort();
    p.push_back(id[x][y]);if(!(mask>>paint[p.back()]&1))abort();
   }
   if(!(in>>state>>k))abort();
   if(state=="EXHAUSTED"||(state=="UNKNOWN"&&getenv("RESIDUE_SKIP_UNFINISHED"))){
    if(canonical(mask,p)!=make_pair(mask,p))abort();prior.insert({mask,p});
   }
  }
 }
 set<pair<int,vector<int>>> used;
 vector<Job> jobs[2];
 long long pairs=0,compatible_pairs=0;
 for(int i=0;i<4;i++){
  for(auto &a:fragments[i]){
   auto C=canonical(1<<i,a);if(!prior.count(C)&&used.insert(C).second)jobs[1].push_back({C.first,C.second,0});
  }
  for(int j=i+1;j<4;j++){
   adjacency[i][j].assign(bank4[i].size(),vector<bool>(bank4[j].size()));
   for(size_t u=0;u<bank4[i].size();u++)for(size_t v=0;v<bank4[j].size();v++){
    auto&a=bank4[i][u];auto&b=bank4[j][v];
    pairs++;vector<int> f=a;f.insert(f.end(),b.begin(),b.end());
    if(!check(f))continue;
    compatible_pairs++;
    adjacency[i][j][u][v]=true;
    sort(f.begin(),f.end());
    auto C=canonical((1<<i)|(1<<j),f);
    if(!prior.count(C)&&used.insert(C).second)jobs[0].push_back({C.first,C.second,2*(int)C.second.size()+rnd(20)});
   }
  }
 }
 long long cliques=0;size_t mx=0;int discovered=0;
 set<vector<int>> lower;
 for(const auto& q:seen_board)lower.insert(canonical(15,q).second);
 for(size_t a=0;a<bank4[0].size();a++)for(size_t b=0;b<bank4[1].size();b++)if(adjacency[0][1][a][b])
  for(size_t c=0;c<bank4[2].size();c++)if(adjacency[0][2][a][c]&&adjacency[1][2][b][c])
   for(size_t d=0;d<bank4[3].size();d++)if(adjacency[0][3][a][d]&&adjacency[1][3][b][d]&&adjacency[2][3][c][d]){
    cliques++;
    size_t n=bank4[0][a].size()+bank4[1][b].size()+bank4[2][c].size()+bank4[3][d].size();
    mx=max(mx,n);
    if(n>=36){
     vector<int> all;
     for(auto q:{pair<int,size_t>{0,a},{1,b},{2,c},{3,d}})
       all.insert(all.end(),bank4[q.first][q.second].begin(),bank4[q.first][q.second].end());
     sort(all.begin(),all.end());if(!check(all))abort();
     if(n>=37){all.resize(37);save(pre+".37.txt",all);cout<<"SAT by direct four-part join"<<endl;return 0;}
     auto k=canonical(15,all).second;
     if(lower.insert(k).second){discovered++;save(pre+".joined36."+to_string(discovered)+".txt",all);}
    }
   }
 cout<<"JOIN compatible four-part tuples "<<cliques<<" largest "<<mx<<" new inequivalent 36 "<<discovered<<endl;
 stable_sort(jobs[0].begin(),jobs[0].end(),[](const auto&a,const auto&b){return a.priority>b.priority;});
 shuffle(jobs[1].begin(),jobs[1].end(),rng);
 cout<<"START files "<<nfile<<" distinct boards "<<seen_board.size()<<" fragments";
 for(auto&f:fragments)cout<<" "<<f.size();
 cout<<" tested pairs "<<pairs<<" compatible "<<compatible_pairs<<" unique pair jobs "<<jobs[0].size()
     <<" unique one-residue jobs "<<jobs[1].size()<<" prior-exhausted skip ledger "<<prior.size()<<endl;
 auto start=chrono::steady_clock::now();deadline=start+chrono::seconds(seconds);
 ofstream ledger(pre+".cases.log");
 size_t ix[2]={};long long total=0,closed=0,unknown=0;
 for(int step=0;chrono::steady_clock::now()<deadline;step++){
  int a=step%5>=4;
  if(ix[a]>=jobs[a].size())a=1-a;
  if(ix[a]>=jobs[a].size())break;
  const auto& j=jobs[a][ix[a]++];
  int state=search(j);
  ledger<<bitword(j.keep)<<" "<<j.p.size();
  for(int q:j.p)ledger<<" "<<pts[q].first<<","<<pts[q].second;
  ledger<<" "<<(state==1?"SAT":state==0?"EXHAUSTED":"UNKNOWN")<<" "<<visits<<endl;
  total+=visits;closed+=state==0;unknown+=state<0;
  if(state==1){
   if(hit.size()!=37||!check(hit))abort();
   sort(hit.begin(),hit.end());save(pre+".37.txt",hit);
   cout<<"SAT "<<hit.size()<<" fixed "<<j.p.size()<<" nodes "<<visits<<endl;return 0;
  }
 }
 cout<<"END pair jobs "<<ix[0]<<" one-residue jobs "<<ix[1]<<" exhausted "<<closed<<" unknown "<<unknown
     <<" nodes "<<total<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
