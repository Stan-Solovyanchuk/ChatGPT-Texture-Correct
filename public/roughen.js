//CORE_START
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const perlinCache={};
function getPerlin(seed){
  if(perlinCache[seed])return perlinCache[seed];
  const rnd=mulberry32(seed*7919+13);
  const p=new Uint8Array(512),a=[];
  for(let i=0;i<256;i++)a.push(i);
  for(let i=255;i>0;i--){const j=(rnd()*(i+1))|0;const t=a[i];a[i]=a[j];a[j]=t}
  for(let i=0;i<512;i++)p[i]=a[i&255];
  const gx=new Float32Array(8),gy=new Float32Array(8);
  for(let i=0;i<8;i++){const t=i*Math.PI/4+0.3;gx[i]=Math.cos(t);gy[i]=Math.sin(t)}
  const f=function(x,y){
    const xf=Math.floor(x),yf=Math.floor(y),X=xf&255,Y=yf&255,dx=x-xf,dy=y-yf;
    const u=dx*dx*dx*(dx*(dx*6-15)+10),v=dy*dy*dy*(dy*(dy*6-15)+10);
    const aa=p[p[X]+Y]&7,ab=p[p[X]+Y+1]&7,ba=p[p[X+1]+Y]&7,bb=p[p[X+1]+Y+1]&7;
    const n00=gx[aa]*dx+gy[aa]*dy,n10=gx[ba]*(dx-1)+gy[ba]*dy,n01=gx[ab]*dx+gy[ab]*(dy-1),n11=gx[bb]*(dx-1)+gy[bb]*(dy-1);
    const a0=n00+u*(n10-n00),a1=n01+u*(n11-n01);
    return(a0+v*(a1-a0))*1.41;
  };
  perlinCache[seed]=f;return f;
}
function boxBlurF(src,w,h,r){
  // separable box blur, edge-clamped, Float32 in/out
  const tmp=new Float32Array(w*h),out=new Float32Array(w*h),d=2*r+1;
  for(let y=0;y<h;y++){
    const o=y*w;let s=0;
    for(let i=-r;i<=r;i++)s+=src[o+Math.min(w-1,Math.max(0,i))];
    for(let x=0;x<w;x++){
      tmp[o+x]=s/d;
      s+=src[o+Math.min(w-1,x+r+1)]-src[o+Math.max(0,x-r)];
    }
  }
  for(let x=0;x<w;x++){
    let s=0;
    for(let i=-r;i<=r;i++)s+=tmp[Math.min(h-1,Math.max(0,i))*w+x];
    for(let y=0;y<h;y++){
      out[y*w+x]=s/d;
      s+=tmp[Math.min(h-1,y+r+1)*w+x]-tmp[Math.max(0,y-r)*w+x];
    }
  }
  return out;
}
function featherMask(alpha,w,h,r){
  const m=new Float32Array(w*h);
  for(let i=0;i<m.length;i++)m[i]=alpha[i]/255;
  if(r<1)return m;
  let o=boxBlurF(m,w,h,r);o=boxBlurF(o,w,h,Math.max(1,Math.round(r*0.7)));
  return o;
}
function maskBBox(mask,w,h,pad){
  let x0=w,y0=h,x1=-1,y1=-1;
  for(let y=0;y<h;y++){const o=y*w;for(let x=0;x<w;x++){if(mask[o+x]>0.004){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;y1=y}}}
  if(x1<0)return null;
  return{x0:Math.max(0,x0-pad),y0:Math.max(0,y0-pad),x1:Math.min(w,x1+1+pad),y1:Math.min(h,y1+1+pad)};
}
const hpCache=new WeakMap();
function getHP(src,r){
  let mp=hpCache.get(src);if(!mp){mp=new Map();hpCache.set(src,mp)}
  if(mp.has(r))return mp.get(r);
  const w=src.width,h=src.height,d=src.data,lum=new Float32Array(w*h);
  for(let i=0,j=0;i<lum.length;i++,j+=4)lum[i]=0.299*d[j]+0.587*d[j+1]+0.114*d[j+2];
  const bl=boxBlurF(boxBlurF(lum,w,h,r),w,h,r);
  for(let i=0;i<lum.length;i++)lum[i]-=bl[i];
  mp.set(r,lum);return lum;
}
// src: {data,width,height}; mask: Float32 (0..1, already feathered); P: params; cs: src pixels per full-res pixel
function roughen(src,mask,P,cs,bb){
  const w=src.width,h=src.height,sd=src.data;
  const out=new Uint8ClampedArray(sd);
  if(!bb)return{data:out,width:w,height:h};
  const x0=bb.x0,y0=bb.y0,bw=bb.x1-bb.x0,bh=bb.y1-bb.y0,pw=bw+2;
  const perlin=getPerlin(P.seed|0);
  const maxDim=Math.max(w,h)/cs;
  const lambda=Math.max(1.5,P.scale*maxDim/1500);
  const f0=1/lambda;
  const oct=3+Math.round(P.density*5);
  const gain=0.42+0.2*P.density;
  const ang=P.angle*Math.PI/180,ca=Math.cos(ang),sa=Math.sin(ang);
  const stretch=1/(1+P.stretch*6);
  const irr=P.irregularity;
  const Hh=new Float32Array(pw*(bh+2));
  let k=0;
  for(let y=-1;y<bh+1;y++){
    const fy=(y0+y)/cs;
    for(let x=-1;x<bw+1;x++,k++){
      const fx=(x0+x)/cs;
      let u=(fx*ca+fy*sa)*stretch,v=-fx*sa+fy*ca;
      if(irr>0){
        const wx=perlin(u*f0*0.35+31.7,v*f0*0.35+7.1),wy=perlin(u*f0*0.35+93.2,v*f0*0.35+51.9);
        u+=wx*irr*lambda*0.45;v+=wy*irr*lambda*0.45;
      }
      let sum=0,amp=1,fr=f0,norm=0;
      for(let o=0;o<oct;o++){
        const ra=o*0.83,cr=Math.cos(ra),sr=Math.sin(ra);let n=perlin((u*cr-v*sr)*fr+o*17.3,(u*sr+v*cr)*fr+o*9.1);
        if(P.style==='ridged'){n=1-Math.abs(n)*1.2;n=n*n*2-1}
        sum+=amp*n;norm+=amp;amp*=gain;fr*=2.03;
      }
      sum/=norm;
      if(P.style==='pitted'){const pit=Math.max(0,-sum-0.12);sum=sum*0.7-pit*(P.softpit?1.3:2.2)}
      if(irr>0){const am=Math.max(0.15,1+irr*1.1*perlin(u*f0*0.22+100,v*f0*0.22+50));sum*=am}
      Hh[k]=sum;
    }
  }
  // normalise using statistics of the masked area (so scale/resolution don't change the look)
  let sg=0,sh=0,sh2=0,cnt=0;
  for(let y=0;y<bh;y+=2){for(let x=0;x<bw;x+=2){
    if(mask[(y0+y)*w+x0+x]<0.05)continue;
    const hi=(y+1)*pw+x+1,gx=(Hh[hi+1]-Hh[hi-1])*0.5,gy=(Hh[hi+pw]-Hh[hi-pw])*0.5,hv=Hh[hi];
    sg+=gx*gx+gy*gy;sh+=hv;sh2+=hv*hv;cnt++;
  }}
  if(!cnt)return{data:out,width:w,height:h};
  const grms=Math.sqrt(sg/cnt)||1,hm=sh/cnt,hs=Math.sqrt(Math.max(1e-9,sh2/cnt-hm*hm))||1;
  const lx=-0.6,ly=-0.8;
  const factor=P.intensity*(0.05+0.24*P.depth);
  let hp=null,ox=0,oy=0;
  if(P.borrow>0){
    const rr=Math.max(1,Math.round(1.6*lambda*cs*0.5));
    hp=getHP(src,rr);
    const rnd=mulberry32((P.seed|0)*31+5);
    ox=(rnd()*w)|0;oy=(rnd()*h)|0;
  }
  let gr=null;
  if(P.grain>0){
    const rg=mulberry32((P.seed|0)*57+11),n1=new Float32Array(bw*bh),n2=new Float32Array(bw*bh);
    for(let i=0;i<n1.length;i++){n1[i]=rg()-0.5;n2[i]=rg()-0.5}
    const b1=boxBlurF(n1,bw,bh,1),b2=boxBlurF(boxBlurF(n2,bw,bh,2),bw,bh,2);
    gr=new Float32Array(bw*bh);
    for(let i=0;i<gr.length;i++)gr[i]=b1[i]*2.6+b2[i]*9;
  }
  let hc=null;
  if(P.calm>0){hc=getHP(src,Math.max(1,Math.round(P.calmR>0?P.calmR*Math.max(w,h)/1500:lambda*cs*0.3)))}
  for(let y=0;y<bh;y++){
    const yy=y0+y;
    for(let x=0;x<bw;x++){
      const xx=x0+x,m=mask[yy*w+xx]*P.blend;
      if(m<0.003)continue;
      const hi=(y+1)*pw+x+1;
      const gx=(Hh[hi+1]-Hh[hi-1])*0.5,gy=(Hh[hi+pw]-Hh[hi-pw])*0.5;
      let s=-(gx*lx+gy*ly)/grms,hv=(Hh[hi]-hm)/hs;
      s=s>2.2?2.2:(s<-2.2?-2.2:s);hv=hv>2.2?2.2:(hv<-2.2?-2.2:hv);
      let mult=1+factor*(s*0.9+hv*0.5);
      if(hv<-0.8)mult*=1-(P.softpit?0.06:0.14)*P.depth*P.intensity*Math.min(2,-hv-0.8);
      if(mult<(P.softpit?0.5:0.2))mult=P.softpit?0.5:0.2;
      let add=(mult-1)*14;
      if(hp){add+=hp[((yy+oy)%h)*w+((xx+ox)%w)]*P.borrow*1.1}
      const j=(yy*w+xx)*4;
      for(let c=0;c<3;c++){
        const o=sd[j+c],t=(hc?o-hc[yy*w+xx]*P.calm:o)*(gr?mult*(1+gr[y*bw+x]*P.grain*0.5):mult)+add;
        out[j+c]=o+(t-o)*m;
      }
    }
  }
  return{data:out,width:w,height:h};
}
