import {readFileSync} from 'node:fs';
function make(P){
const lines=new Map();function gcd(a,b){while(b)[a,b]=[b,a%b];return a}
for(let i=0;i<P.length;i++)for(let j=i+1;j<P.length;j++){let dx=P[j][0]-P[i][0],dy=P[j][1]-P[i][1],q=gcd(Math.abs(dx),Math.abs(dy));dx/=q;dy/=q;if(dx<0||dx===0&&dy<0){dx=-dx;dy=-dy}const k=[dx,dy,dx*P[i][1]-dy*P[i][0]].join();if(!lines.has(k))lines.set(k,new Set());lines.get(k).add(i);lines.get(k).add(j);}
const con=[...lines.values()].filter(s=>s.size>=3).map(s=>[...s]);return con;}
function lp(Q,F,N,con,cuts){
 const rem=Array.from(Q,(_,i)=>i).filter(i=>!F.has(i)&&!N.has(i));
 const valid=new Set(rem);for(const l of con){const f=l.filter(j=>F.has(j)).length;if(f>2)return {bad:true};if(f===2)for(const j of l)valid.delete(j);}
 const P=rem.filter(j=>valid.has(j));const map=new Map(P.map((x,j)=>[x,j]));
 const C=P.map((_,j)=>({b:1,row:[j]})); for(const l of con){const row=l.filter(j=>map.has(j)).map(j=>map.get(j)),b=2-l.filter(j=>F.has(j)).length;if(row.length>b)C.push({b,row});}
 for(const c of cuts){const b=c.b-c.ids.filter(j=>F.has(j)).length;const row=c.ids.filter(j=>map.has(j)).map(j=>map.get(j));if(b<0)return {bad:true,overlap:true};if(row.length>b)C.push({b,row,type:"overlap",id:c.id});}
 const adj=P.map(()=>new Set());for(const c of C)if(c.b===1&&c.row.length>1&&!c.type)for(const a of c.row)for(const b of c.row)if(a!==b)adj[a].add(b);
 const seenC=new Set();for(let x=0;x<P.length;x++)for(const y of adj[x])if(y>x)for(const z of adj[y])if(z>y&&adj[x].has(z)){
  const [a,b,c]=[P[x],P[y],P[z]].map(k=>Q[k]);
  if((b[0]-a[0])*(c[1]-a[1])===(b[1]-a[1])*(c[0]-a[0]))continue;
  const row=[x,y,z];for(const u of adj[x])if(!row.includes(u)&&row.every(v=>adj[u].has(v)))row.push(u);
  row.sort((a,b)=>a-b);const key=row.join();if(!seenC.has(key)){C.push({b:1,row,type:"clique"});seenC.add(key);}
 }
 if(F.size+P.length<37)return {bad:true,noInfinity:1};
 const m=C.length,n=P.length, t=C.map(({b,row})=>{const a=new Float64Array(n+1);for(const j of row)a[j]=1;a[n]=b;return a;});
const basis=C.map((_,i)=>n+i), cols=P.map((_,i)=>i),cost=new Float64Array(n+1).fill(-1);cost[n]=0;let piv=0;
for(;piv<10000;piv++){
 let j=-1,mx=-1e-8;for(let u=0;u<n;u++)if(cost[u]<mx){j=u;mx=cost[u];}if(j<0)break;
 let i=-1,r=Infinity;for(let v=0;v<m;v++)if(t[v][j]>1e-8){const x=t[v][n]/t[v][j];if(x<r-1e-10||Math.abs(x-r)<=1e-10&&(i<0||basis[v]<basis[i])){r=x;i=v;}}
 if(i<0)throw Error("unbounded");
 let T=t[i],c=T[j];T[j]=1;for(let z=0;z<=n;z++)T[z]/=c;
 for(let v=0;v<=m;v++){if(v===i)continue;const V=v===m?cost:t[v];const a=V[j];if(Math.abs(a)<1e-11){V[j]=0;continue;}V[j]=0;for(let z=0;z<=n;z++)V[z]-=a*T[z];}
 [basis[i],cols[j]]=[cols[j],basis[i]];
}
const w=new Array(m).fill(0);const den=1000000;for(let j=0;j<n;j++)if(cols[j]>=n)w[cols[j]-n]=Math.max(0,Math.ceil(cost[j]*den-1e-7));
const seen=P.map(_=>0);let num=0;
for(let i=0;i<m;i++){for(const j of C[i].row)seen[j]+=w[i];num+=C[i].b*w[i];}
for(let j=0;j<n;j++)if(seen[j]<den){const f=den-seen[j];w[j]+=f;num+=f;seen[j]+=f;}

 const mid=[];for(let i=0;i<m;i++)if(basis[i]<n){const p=t[i][n];if(p>1e-7&&p<1-1e-7)mid.push({j:P[basis[i]],p,dist:Math.abs(p-0.5)});}
 mid.sort((a,b)=>a.dist-b.dist||a.j-b.j);
 return {num:num+F.size*den,den,frac:mid,approx:cost[n]+F.size,basis,piv,certificate:w.map((v,i)=>[v,C[i].b,C[i].row.map(j=>P[j]),C[i].type??null,C[i].id??null]).filter(v=>v[0]>0),integer:[...F,...basis.flatMap((b,i)=>b<n&&t[i][n]>0.999999?[P[b]]:[])]};
}
function search(Q,cap=500,cuts=[],p=[]){const con=make(Q),out=[],stats={nodes:0,cap,timed:false,found:null,depth:0,noInfinity:0};function rec(F,N,path){if(stats.nodes>=cap){stats.timed=true;return false;}stats.nodes++;stats.depth=Math.max(path.length,stats.depth);
 const r=lp(Q,new Set(F),new Set(N),con,cuts);
 if(r.bad||r.num<37*r.den){out.push({path,cap:r.bad?"short":r.num,den:r.den,cert:r.certificate});stats.noInfinity+=r.noInfinity??0;return true;}
 if(!r.frac.length&&r.integer.length>=37){stats.found=r.integer.map(i=>Q[i]);return false;}
 if(!r.frac.length){stats.timed=true;return false;}
 const b=r.frac[0].j;
 return rec(F,[...N,b],[...path,[-1,b]])&&rec([...F,b],N,[...path,[1,b]]);}
 stats.closed=rec(p.filter(x=>x[0]===1).map(x=>x[1]),p.filter(x=>x[0]===-1).map(x=>x[1]),p);return {stats,leaves:out};}

function verifyLeaf(Q,path,cert,num,den,cuts=[]){
 const F=path.filter(e=>e[0]===1).map(e=>e[1]), N=path.filter(e=>e[0]===-1).map(e=>e[1]);
 if(F.length+N.length!==path.length||new Set([...F,...N]).size!==path.length||[...F,...N].some(j=>j<0||j>=Q.length))throw Error('path');
 const d=(a,b,c)=>(Q[b][0]-Q[a][0])*(Q[c][1]-Q[a][1])-(Q[b][1]-Q[a][1])*(Q[c][0]-Q[a][0]);
 let possible=Q.flatMap((_,i)=>F.includes(i)||N.includes(i)||F.some((a,r)=>F.slice(r+1).some(b=>!d(a,b,i)))?[]:[i]);const S=new Map(possible.map(i=>[i,0]));
 const invalid=F.some((a,r)=>F.slice(r+1).some((b,s)=>F.slice(r+s+2).some(c=>!d(a,b,c))))||cuts.some(c=>F.filter(j=>c.ids.includes(j)).length>c.b);
 if(num==="short"){if(invalid||possible.length+F.length<37)return true;throw Error("bad shortcut");}
 if(invalid)throw Error('unexpected inconsistent node');
 let n=den*F.length;
 for(const [w,b,ids,type,id] of cert){if(!Number.isSafeInteger(w)||w<=0||ids.some(i=>!S.has(i))||new Set(ids).size!==ids.length)throw Error('weights');
 if(type==="overlap"){const c=cuts.find(c=>c.id.join()===id.join());if(!c||ids.some(j=>!c.ids.includes(j))||b!==c.b-F.filter(j=>c.ids.includes(j)).length)throw Error('outside disabled cut');}
 else if(type==="clique"){if(b!==1||ids.length<3||ids.some((a,r)=>ids.slice(r+1).some(b=>!F.some(c=>!d(a,b,c)))))throw Error('not pairwise conflict');}
 else if(ids.length===1){if(b!==1)throw Error('bad cap');}
 else {const [a,b0]=ids;if(ids.some(c=>d(a,b0,c))||b!==2-F.filter(c=>!d(a,b0,c)).length)throw Error('line');}
 n+=w*b;for(const j of ids)S.set(j,S.get(j)+w);}
 if(n!==num||n>=37*den||[...S.values()].some(w=>w<den))throw Error('weak or invalid cover');
 return true;
}

const W=process.argv.slice(2).map(p=>p.endsWith('.json')?JSON.parse(readFileSync(p,'utf8')).points:readFileSync(p,'utf8').trim().split(/\n/).map(x=>x.trim().split(/\s+/).map(Number)));
if(W.length!==4)throw Error('four inputs');
const Q=[...new Map(W.flat().map(p=>[p.join(),p])).values()].sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
const ids=v=>v.map(p=>Q.findIndex(q=>q.join()===p.join()));
if(process.env.EXTENSIONS_ONLY === '1') {

const cases=[[0,[3,7],36812718],[0,[5,21],36665333],[0,[13,15],36692068],[0,[16,10],36977490],[2,[2,8],36932491],[2,[3,3],36757154],[3,[20,12],36973471]];
const con=make(Q),out=[];
for(const [i,p,expected] of cases){
 const triple=new Set(W.filter((_,k)=>k!==i).flat().map(x=>x.join()));
 const one=ids([p])[0], absent=ids(W[i].filter(x=>x.join()!==p.join()&&!triple.has(x.join())));
 if(one<0||triple.has(p.join())||absent.includes(one))throw Error("scope");
 const r=lp(Q,new Set([one]),new Set(absent),con,[]);
 if(r.bad||r.num!==expected||r.den!==1000000||!verifyLeaf(Q,[[1,one],...absent.map(j=>[-1,j])],r.certificate,r.num,r.den))throw Error("fixture");
 out.push({i,p,bound:r.num});
}
console.log(out);
} else {
const cuts=W.map((W,i)=>({id:[i,0],b:i===0?24:25,ids:ids(W)}));
const p=ids([[0,10],[13,3],[10,2],[10,4],[8,6],[13,1],[4,18]]).map(i=>[-1,i]);
const r=search(Q,400,cuts,p), t={};
for(const l of r.leaves){
 if(JSON.stringify(l.path.slice(0,p.length))!==JSON.stringify(p)||l.cert.some(c=>c[3]==='overlap'))throw Error('bad provenance');
 verifyLeaf(Q,l.path,l.cert,l.cap,l.den);
 let a=t;for(const [s,j] of l.path.slice(p.length)){if(a.end||a.j!==undefined&&a.j!==j)throw Error('split');a.j=j;a[s]??={};a=a[s];}if(a.end||a.j!==undefined)throw Error('duplicate');a.end=1;
}
const count=t=>t?.end?1:t?.[-1]&&t?.[1]?count(t[-1])+count(t[1]):NaN;
if(!r.stats.closed||Q.length!==112||count(t)!==169)throw Error('incomplete');
console.log('169 exact leaves: certified.');

}
