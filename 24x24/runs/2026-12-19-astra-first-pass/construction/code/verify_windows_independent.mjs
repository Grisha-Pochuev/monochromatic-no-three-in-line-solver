import {readFileSync} from "node:fs";import {join} from "node:path";import {createHash} from "node:crypto";import assert from "node:assert/strict";
function validateCorpusAndPrimitive(rows0,N,d){let seen=new Set(),dups=0,bad=0,minDisjoint=100;
for(let txt of rows0){let P=Array.from(txt.slice(1),(ch,j)=>[j>>1,parseInt(ch,36)]),n=P.length;if(n!=2*N)throw Error('wrong point count');let enc=[];for(let k=0;k<8;k++){let a=P.map(([x,y])=>{if(k&1)[x,y]=[y,x];if(k&2)x=N-1-x;if(k&4)y=N-1-y;return N*x+y;}).sort((x,y)=>x-y);enc.push(String.fromCharCode(...a.map(v=>v+128)));}let canon=enc.sort()[0];if(seen.has(canon))dups++;seen.add(canon);let used=new Uint8Array(n),ntri=0;for(let i=0;i<n;i++){let [x,y]=P[i],directions=new Set;for(let j=0;j<i;j++){let [u,v]=P[j],a=x-u,b=y-v,g=a,h=Math.abs(b);while(h){let v=g%h;g=h;h=v;}a/=g;b/=g;if(a==0&&b<0)b=-b;let z=(a+N)*(2*N+1)+b+N;if(directions.has(z))bad++;directions.add(z);}}
for(let j=0;j<n;j++)if(!used[j])for(let i=0;i<j&&!used[j];i++)if(!used[i])for(let k=0;k<i&&!used[i]&&!used[j];k++)if(!used[k]){let [x,y]=P[j],[v,w]=P[i],[h,f]=P[k];if(Math.abs((v-x)*(f-y)-(h-x)*(w-y))==1){used[i]=used[j]=used[k]=1;ntri++;}}minDisjoint=Math.min(ntri,minDisjoint);}if(dups||bad||minDisjoint<=d)throw Error('corpus or affine lattice certificate failed');return {orbits:seen.size,minDisjoint};}
function enumerateAffineCrops(rows,N,d){
let m=N*2,target=m-d,shapeMap=new Map(),num=0,coeffPairs=0,totalOrigins=0,unimodBad=0,minTri=99;
for(let txt of rows){let p=Array.from(txt.slice(1),(ch,j)=>[j>>1,parseInt(ch,36)]),xx=Array.from({length:N},()=>[]),yy=Array.from({length:N},()=>[]);for(let [x,y] of p){xx[x].push(y);yy[y].push(x);}let bound=a=>Math.floor(23/a.map(z=>Math.abs(z[1]-z[0])).sort((x,y)=>y-x)[d]);let ma=bound(yy),mb=bound(xx),dir=[[],[],[],[]];
for(let a=0;a<=ma;a++)for(let b=-mb;b<=mb;b++)if(a||b>0){let z=p.map(([x,y])=>a*x+b*y),t=[...z].sort((a,b)=>a-b),oh=[];for(let lo=t[target-1]-23;lo<=t[d];lo++){let c=0;for(let v of z)if(v>=lo&&v-lo<24)c++;if(c>=target)oh.push(lo);}if(oh.length)dir[(a&1)*2+(b&1)].push({a,b,z,oh});}
for(let D of dir)for(let i=0;i<D.length;i++)for(let j=0;j<i;j++){let A=D[i],B=D[j];if(A.a*B.b==A.b*B.a)continue;coeffPairs++;
for(let ox of A.oh)for(let oy of B.oh){let z=[];for(let k=0;k<m;k++)if(A.z[k]>=ox&&A.z[k]-ox<24&&B.z[k]>=oy&&B.z[k]-oy<24)z.push([A.z[k]-ox,B.z[k]-oy]);if(z.length<target)continue;totalOrigins++;let canon=null,canonP=null;for(let k=0;k<8;k++){let a=z.map(([x,y])=>{if(k&1)[x,y]=[y,x];if(k&2)x=23-x;if(k&4)y=23-y;return 24*x+y;}).sort((x,y)=>x-y);if((((a[0]/24)|0)+(a[0]%24))%2)continue;let key=String.fromCharCode(...a.map(v=>v+128));if(canon==null||key<canon){canon=key;canonP=a;}}if(!shapeMap.has(canon))shapeMap.set(canon,{N,txt,A:[A.a,A.b],B:[B.a,B.b],ox,oy,p:canonP});}}num++;}
let hist={};for(let z of shapeMap.values())hist[z.p.length]=(hist[z.p.length]||0)+1;return {num,d,coeffPairs,totalOrigins,hist,shapes:[...shapeMap.values()]};}
function completeLocalCrops(shapes,t){const n=288,xy=[],id=new Int16Array(576),ls=Array(n*n);for(let x=0;x<24;x++)for(let y=0;y<24;y++)if(!((x+y)&1)){id[24*x+y]=xy.length;xy.push([x,y]);}
for(let i=0;i<n;i++)for(let j=0;j<i;j++){let g=[],[x,y]=xy[i],[u,v]=xy[j];for(let k=0;k<n;k++)if(k!=i&&k!=j){let [h,s]=xy[k];if((u-x)*(s-y)==(h-x)*(v-y))g.push(k);}ls[i*n+j]=ls[j*n+i]=g;}
let tested=0,passed=0,witness=null,countsByFixed={},nodeCount=0,candMax=0;const covered=new Uint8Array(n),fixed=new Uint8Array(n);
function add(zz,need,start){nodeCount++;if(!need){witness=Array.from(fixed,(v,k)=>v?k:-1).filter(k=>k>=0).map(k=>xy[k]);return true;}for(let i=start;i<=zz.length-need;i++){let p=zz[i];let next=[];for(let j=i+1;j<zz.length;j++){let q=zz[j],ok=true;for(let h of ls[p*n+q])if(fixed[h]){ok=false;break;}if(ok)next.push(q);}if(next.length+1<need)continue;fixed[p]=1;if(add(next,need-1,0))return true;fixed[p]=0;}return false;}
for(let shape of shapes){let C=shape.p.map(z=>id[z]),k=C.length,d=k-t,blocks=Array.from({length:n},()=>[]);covered.fill(0);for(let c of C)covered[c]=1;
for(let i=0;i<k;i++)for(let j=0;j<i;j++)for(let q of ls[C[i]*n+C[j]])blocks[q].push(i,j);
let ess=[];for(let i=0;i<n;i++)if(!covered[i]&&blocks[i].length<=2*d)ess.push(i);
let deleted=Array(k).fill(false),z=[];
function dfs(from,remaining,r){if(remaining){for(let h=from;h<=k-remaining;h++){deleted[h]=true;if(dfs(h+1,remaining-1,r))return true;deleted[h]=false;}return false;}
tested++;countsByFixed[k-r]=(countsByFixed[k-r]||0)+1;let need=37-k+r;z.length=0;for(let q of ess){let pairs=blocks[q];if(pairs.length>2*r)continue;let ok=true;for(let h=0;h<pairs.length;h+=2)if(!deleted[pairs[h]]&&!deleted[pairs[h+1]]){ok=false;break;}if(ok)z.push(q);}candMax=Math.max(candMax,z.length);if(z.length<need)return false;passed++;fixed.fill(0);for(let h=0;h<k;h++)if(!deleted[h])fixed[C[h]]=1;return add(z,need,0);}
for(let r=0;r<=d;r++)if(dfs(0,r,r))return {witness,tested,passed,shape};
}
return {t,shapes:shapes.length,tested,countsByFixed,passed,nodeCount,candMax,witness};}
function independentThres(shapes,t){
let pts=[],ids=new Int16Array(576),dir=[],gcd=(a,b)=>{while(b){let c=a%b;a=b;b=c}return a},known=[],tot=0,passed=0,positive=[];
for(let x=0;x<24;x++)for(let y=0;y<24;y++)if((x+y)%2==0){ids[24*x+y]=pts.length;pts.push([x,y])}
for(let [x,y] of pts){let row=new Int16Array(288);for(let j=0;j<288;j++){let [u,v]=pts[j],a=u-x,b=v-y;if(!a&&!b){row[j]=-1;continue;}let g=gcd(Math.abs(a),Math.abs(b));a/=g;b/=g;if(a<0||(!a&&b<0))a=-a,b=-b;row[j]=(a+24)*48+b+24;}dir.push(row);}
let stamp=new Int32Array(2500),pos=new Int8Array(2500),clk=0;
function audit(q){let wrong=[];for(let i=0;i<q.length;i++)for(let j=0;j<i;j++)for(let k=0;k<j;k++){let [x,y]=q[i],[u,v]=q[j],[a,b]=q[k];if((u-a)*(y-b)==(x-a)*(v-b))wrong.push([i,j,k]);}return wrong;}
for(let shp of shapes){let C=shp.p.map(i=>ids[i]),m=C.length,r=m-t,member=new Uint8Array(288);for(let i of C)member[i]=1;let viable=[];
for(let q=0;q<288;q++)if(!member[q]){let pairs=[];clk++;for(let j=0;j<m;j++){let d=dir[q][C[j]];if(stamp[d]==clk){pairs.push([pos[d],j]);if(pairs.length>r)break;}else{stamp[d]=clk;pos[d]=j;}}if(pairs.length<=r)viable.push([q,pairs]);}
let chosen=new Uint8Array(m),xtra=[];
function choose(l,b,k){if(b){for(let j=l;j<=m-b;j++){chosen[j]=1;choose(j+1,b-1,k);chosen[j]=0;}return;}
tot++;let needed=37-m+k;let ava=[];for(let [q,pairs] of viable){if(pairs.length>k)continue;let ok=true;for(let [a,b] of pairs)if(!chosen[a]&&!chosen[b]){ok=false;break;}if(ok)ava.push(q);}if(ava.length<needed)return;passed++;let base=C.filter((_,i)=>!chosen[i]),hit={source:shp.txt,origin:[shp.ox,shp.oy],projection:[shp.A,shp.B],boardSubset:base.map(i=>pts[i]),available:ava.map(i=>pts[i]),needed,checks:[]};
function comb(l,b){if(b==0){let s=base.concat(xtra).map(i=>pts[i]),w=audit(s);hit.checks.push({indices:[...xtra],badTripleCount:w.length,firstBadTriple:w.length?w[0].map(i=>s[i]):null});if(!w.length)positive.push(s);return;}for(let j=l;j<=ava.length-b;j++){xtra.push(ava[j]);comb(j+1,b-1);xtra.pop();}}comb(0,needed);known.push(hit);}
for(let k=0;k<=r;k++)choose(0,k,k);}
return {t,shapes:shapes.length,tot,passed,known,positive};
}
function independentWindows(rows,N,t){
const m=N*2,d=m-t,unique=new Set();let count=0;
function pc(x){x=x-((x>>>1)&0x55555555);x=(x&0x33333333)+((x>>>2)&0x33333333);return (((x+(x>>>4))&0x0F0F0F0F)*0x01010101)>>>24;}
function signedCaps(g){let a=[];for(let i=0;i<24;i++)if(g.reduce((s,v)=>s+(Math.abs(i*v)>23),0)<=d)a.push(i);return a;}
for(const word of rows){let p=[];for(let i=1;i<word.length;i++)p.push([(i-1)>>1,parseInt(word[i],36)]);
let h=Array.from({length:N},()=>[]),v=Array.from({length:N},()=>[]);for(let z of p){h[z[0]].push(z[1]);v[z[1]].push(z[0]);}let as=signedCaps(v.map(c=>c[0]-c[1])),bs=signedCaps(h.map(c=>c[0]-c[1])),D=[[],[],[],[]];
for(let aa of as)for(let b of bs)for(let a of aa==0?[0]:(b==0?[aa]:[-aa,aa])){if(!a&&!b)continue;let zs=p.map(([x,y])=>a*x+b*y),lo0=Math.min(...zs)-23,hi0=Math.max(...zs),e=new Int16Array(hi0-lo0+26);for(let z of zs){e[z-23-lo0]++;e[z+1-lo0]--;}let count=0;
for(let lo=lo0;lo<=hi0;lo++){count+=e[lo-lo0];if(count<t)continue;let M0=0,M1=0;for(let i=0;i<m;i++)if(zs[i]-lo>=0&&zs[i]-lo<=23){if(i<32)M0|=1<<i;else M1|=1<<(i-32);}D[(a&1)*2+(b&1)].push({a,b,zs,lo,M0,M1});}}
for(let group of D)for(let i=0;i<group.length;i++)for(let j=0;j<i;j++){let A=group[i],B=group[j];if(A.a*B.b==A.b*B.a)continue;let w=A.M0&B.M0,z=A.M1&B.M1;if(pc(w)+pc(z)<t)continue;count++;let raw=[];for(let k=0;k<m;k++)if((k<32?w&(1<<k):z&(1<<(k-32)))){let x=A.zs[k]-A.lo,y=B.zs[k]-B.lo;raw.push([x,y]);}
if((raw[0][0]+raw[0][1])%2)raw=raw.map(([x,y])=>[23-x,y]);let keys=[];for(let k=0;k<4;k++){let a=raw.map(([x,y])=>{if(k&1)[x,y]=[y,x];if(k&2)x=23-x,y=23-y;return x*24+y;}).sort((x,y)=>x-y);keys.push(String.fromCharCode(...a));}unique.add(keys.sort()[0]);}}
return {count,unique};}
const fs=process.argv[2]||".";const counts={18:{iden:18853,rot2:328,dia1:14,rot4:7,dia2:2},19:{iden:31967,rot2:592,dia1:16,rct4:2}};const mark={iden:".",rot2:":",dia1:"/",rot4:"o",dia2:"x",rct4:"c"};const expected={18:[19204,41025,1421942,4,6],19:[32577,31760,678318,1,7]};for(let N of [18,19]){let rs=[];for(let [cl,n] of Object.entries(counts[N])){let raw=readFileSync(join(fs,`n${N}_${cl}`),"utf8").trimEnd().split(/\r?\n/);assert.equal(raw.length,n);assert(raw.every(x=>x[0]==mark[cl]&&x.length==N*2+1&&Array.from(x.slice(1)).every(y=>Number.isInteger(parseInt(y,36))&&parseInt(y,36)<N)));if(N==19&&cl=="iden")assert.equal(createHash("sha256").update(raw.join("\n")+"\n").digest("hex"),"4b049d39a9e0ea47fc06b21ff991fc68b74b0fd455c35feefacd390f946f13dc");rs.push(...raw);}
let d=2*N-32;let first=enumerateAffineCrops(rs,N,d);let other=new Set(first.shapes.map(s=>String.fromCharCode(...s.p)));let second=independentWindows(rs,N,32);assert.equal(first.totalOrigins,second.count);assert.equal(other.size,second.unique.size);for(const shape of other)assert(second.unique.has(shape));console.log(JSON.stringify({N,placements:second.count,unique:second.unique.size,symmetricDifference:0}));}
