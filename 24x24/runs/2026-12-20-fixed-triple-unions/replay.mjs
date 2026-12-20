import fs from 'node:fs';
const w=process.argv.slice(2).map(p=>p.endsWith('.json')?JSON.parse(fs.readFileSync(p,'utf8')).points:fs.readFileSync(p,'utf8').trim().split(/\n/).map(l=>l.trim().split(/\s+/).map(Number)));
if(w.length!==4)throw Error('Provide Cohen JSON, crop TXT, rotated TXT, stochastic TXT, in that order.');
const det=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
for(const W of w){if(W.length!==36||new Set(W.map(p=>p.join())).size!==36||W.some(p=>p.length!==2||p.some(x=>!Number.isInteger(x)||x<0||x>23)||(p[0]+p[1])%2))throw Error('bad witness');
for(let i=0;i<36;i++)for(let j=i+1;j<36;j++)for(let k=j+1;k<36;k++)if(!det(W[i],W[j],W[k]))throw Error('collinear witness');}
function make(P){
const lines=new Map();function gcd(a,b){while(b)[a,b]=[b,a%b];return a}
for(let i=0;i<P.length;i++)for(let j=i+1;j<P.length;j++){let dx=P[j][0]-P[i][0],dy=P[j][1]-P[i][1],q=gcd(Math.abs(dx),Math.abs(dy));dx/=q;dy/=q;if(dx<0||dx===0&&dy<0){dx=-dx;dy=-dy}const k=[dx,dy,dx*P[i][1]-dy*P[i][0]].join();if(!lines.has(k))lines.set(k,new Set());lines.get(k).add(i);lines.get(k).add(j);}
const con=[...lines.values()].filter(s=>s.size>=3).map(s=>[...s]);return con;}
function lp(Q,F,N,con){
 const rem=Array.from(Q,(_,i)=>i).filter(i=>!F.has(i)&&!N.has(i));
 const valid=new Set(rem);for(const l of con){const f=l.filter(j=>F.has(j)).length;if(f>2)return {bad:true};if(f===2)for(const j of l)valid.delete(j);}
 const P=rem.filter(j=>valid.has(j));const map=new Map(P.map((x,j)=>[x,j]));
 const C=P.map((_,j)=>({b:1,row:[j]})); for(const l of con){const row=l.filter(j=>map.has(j)).map(j=>map.get(j)),b=2-l.filter(j=>F.has(j)).length;if(row.length>b)C.push({b,row});}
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
 return {num:num+F.size*den,den,frac:mid,approx:cost[n]+F.size,basis,piv,certificate:w.map((v,i)=>[v,C[i].b,C[i].row.map(j=>P[j])]).filter(v=>v[0]>0),integer:[...F,...basis.flatMap((b,i)=>b<n&&t[i][n]>0.999999?[P[b]]:[])]};
}
function search(Q,cap=500){const con=make(Q),out=[],stats={nodes:0,cap,timed:false,found:null,depth:0,noInfinity:0};function rec(F,N,path){if(stats.nodes>=cap){stats.timed=true;return false;}stats.nodes++;stats.depth=Math.max(path.length,stats.depth);
 const r=lp(Q,new Set(F),new Set(N),con);
 if(r.bad||r.num<37*r.den){out.push({path,cap:r.bad?"short":r.num,den:r.den,cert:r.certificate});stats.noInfinity+=r.noInfinity??0;return true;}
 if(!r.frac.length&&r.integer.length>=37){stats.found=r.integer.map(i=>Q[i]);return false;}
 if(!r.frac.length){stats.timed=true;return false;}
 const b=r.frac[0].j;
 return rec(F,[...N,b],[...path,[-1,b]])&&rec([...F,b],N,[...path,[1,b]]);}
 stats.closed=rec([],[],[]);return {stats,leaves:out};}
function verify(Q,r){
 if(!r.stats.closed)throw Error('not complete');
 const det=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
 const root={};for(const l of r.leaves){let node=root,F=new Set(),N=new Set();for(const [sign,j] of l.path){if(j<0||j>=Q.length||F.has(j)||N.has(j)||![-1,1].includes(sign)||node.leaf||node.j!==undefined&&node.j!==j)throw Error('split');node.j=j;node[sign]??={};node=node[sign];(sign===1?F:N).add(j);}
 if(node.j!==undefined||node.leaf)throw Error('leaf overlap');node.leaf=true;
 if(l.cap==='short')throw Error('unexpected shortcut');
 let FF=[...F].map(i=>Q[i]),allow=new Set();for(let i=0;i<FF.length;i++)for(let j=i+1;j<FF.length;j++)for(let k=j+1;k<FF.length;k++)if(!det(FF[i],FF[j],FF[k]))throw Error('selected conflict');
 Q.forEach((p,i)=>{if(F.has(i)||N.has(i))return;for(let u=0;u<FF.length;u++)for(let v=u+1;v<FF.length;v++)if(!det(p,FF[u],FF[v]))return;allow.add(p.join());});
 const sums=new Map([...allow].map(k=>[k,0]));let num=F.size*l.den;
 for(const [w,b,ids] of l.cert){const sites=ids.map(i=>Q[i]);if(!Number.isSafeInteger(w)||w<=0||!sites.length||new Set(sites.map(p=>p.join())).size!==sites.length)throw Error('bad dual');
 if(sites.length===1){if(b!==1)throw Error('singleton');}
 else {const [x,y]=sites;if(sites.some(z=>det(x,y,z))||b!==2-FF.filter(z=>!det(x,y,z)).length)throw Error('bad line');}
 num+=w*b;
 for(const p of sites){const key=p.join();if(!allow.has(key))throw Error('outside');sums.set(key,sums.get(key)+w);}
 }
 if(!Number.isSafeInteger(num)||num!==l.cap||num>=37*l.den||[...sums.values()].some(v=>v<l.den))throw Error('not a certificate');
 }
 function walk(n){if(n.leaf)return 1;if(n.j===undefined||!n[-1]||!n[1])throw Error('missing branch');return walk(n[-1])+walk(n[1]);}
 return walk(root);
}
for(const [i,nExpected,lExpected] of [[[1,2,3],87,18],[[0,1,3],89,34],[[0,1,2],90,58],[[0,2,3],94,43]]){
 const Q=[...new Map(i.flatMap(k=>w[k]).map(p=>[p.join(),p])).values()].sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
 const r=search(Q,220);if(Q.length!==nExpected||verify(Q,r)!==lExpected)throw Error('fixture mismatch');
 console.log({i,n:Q.length,nodes:r.stats.nodes,leaves:lExpected,checked:true});
 if(process.env.EMIT_CERTS==='1')fs.writeFileSync('fixed-union-'+i.join('')+'.json',JSON.stringify({Q,...r}));
}
