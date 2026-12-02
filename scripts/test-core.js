const fs=require('fs');eval(fs.readFileSync(''+require('path').join(__dirname,'..','public','roughen.js')+'','utf8')+';global.R={roughen,featherMask,maskBBox}');
function img(w,h,v){const d=new Uint8ClampedArray(w*h*4);for(let i=0;i<w*h;i++){d[i*4]=v;d[i*4+1]=v-6;d[i*4+2]=v-14;d[i*4+3]=255}return{data:d,width:w,height:h}}
const P0={seed:3,style:'concrete',scale:10,depth:.65,density:1,intensity:.27,grain:.45,calm:1,calmR:9,borrow:0,blend:1,irregularity:0,stretch:0,angle:0};
let fail=0;const ok=(c,m)=>{console.log((c?'PASS ':'FAIL ')+m);if(!c)fail++};
for(const [w,h] of [[400,300],[994,724],[1536,1024],[2400,1600]]){
  const src=img(w,h,128),m=new Float32Array(w*h);
  for(let y=h*.25|0;y<h*.75;y++)for(let x=w*.25|0;x<w*.75;x++)m[y*w+x]=1;
  const bb=R.maskBBox(m,w,h,2),t=Date.now(),o=R.roughen(src,m,P0,1,bb).data,dt=Date.now()-t;
  let outside=0,sum=0,sum2=0,n=0,mn=255,mx=0;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4,inside=m[y*w+x]>0;
    if(!inside){if(o[i]!==128||o[i+1]!==122||o[i+2]!==114)outside++}
    else if(x>w*.3&&x<w*.7&&y>h*.3&&y<h*.7){const v=o[i];sum+=v;sum2+=v*v;n++;if(v<mn)mn=v;if(v>mx)mx=v}}
  const mean=sum/n,sd=Math.sqrt(sum2/n-mean*mean);
  ok(outside===0,`${w}x${h}: outside mask unchanged (${outside} changed px)`);
  ok(Math.abs(mean-128)<4,`${w}x${h}: mean preserved ${mean.toFixed(1)}`);
  ok(sd/mean>0.03&&sd/mean<0.16,`${w}x${h}: local contrast ${(100*sd/mean).toFixed(1)}% (target 3-16%)`);
  ok(mn>40&&mx<235,`${w}x${h}: range ${mn}-${mx} no clipping/black holes; ${dt}ms`);
}
// determinism + seed change
const s=img(300,300,128),mm=new Float32Array(90000).fill(1),bb=R.maskBBox(mm,300,300,2);
const a=R.roughen(s,mm,P0,1,bb).data,b=R.roughen(s,mm,P0,1,bb).data,c=R.roughen(s,mm,{...P0,seed:4},1,bb).data;
let same=0,diff=0;for(let i=0;i<a.length;i++){if(a[i]!==b[i])same++;if(a[i]!==c[i])diff++}
ok(same===0,'deterministic for same seed');ok(diff>1000,'different seed gives different texture');
// feather: edge pixels blend
const mf=new Float32Array(90000);for(let y=50;y<250;y++)for(let x=50;x<250;x++)mf[y*300+x]=1;
const fm=R.featherMask(Uint8Array.from(mf,v=>v*255),300,300,6),bbf=R.maskBBox(fm,300,300,2),of=R.roughen(s,fm,P0,1,bbf).data;
ok(of[(150*300+30)*4]===128,'feathered: far outside untouched');
console.log(fail?'FAILURES: '+fail:'ALL PASS');
