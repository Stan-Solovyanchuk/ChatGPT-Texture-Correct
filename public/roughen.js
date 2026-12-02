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
  const cs=new Float32Array(w);
  for(let i=-r;i<=r;i++){const o=Math.min(h-1,Math.max(0,i))*w;for(let x=0;x<w;x++)cs[x]+=tmp[o+x]}
  for(let y=0;y<h;y++){
    const o=y*w,a1=Math.min(h-1,y+r+1)*w,a0=Math.max(0,y-r)*w;
    for(let x=0;x<w;x++){out[o+x]=cs[x]/d;cs[x]+=tmp[a1+x]-tmp[a0+x]}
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

function upBilinear(a,sw,sh,w,h){
  const o=new Float32Array(w*h),fx=sw/w,fy=sh/h;
  for(let y=0;y<h;y++){
    const yy=Math.min(sh-1.001,Math.max(0,(y+0.5)*fy-0.5)),y0=yy|0,ty=yy-y0;
    for(let x=0;x<w;x++){
      const xx=Math.min(sw-1.001,Math.max(0,(x+0.5)*fx-0.5)),x0=xx|0,tx=xx-x0,i=y0*sw+x0;
      o[y*w+x]=(a[i]*(1-tx)+a[i+1]*tx)*(1-ty)+(a[i+sw]*(1-tx)+a[i+sw+1]*tx)*ty;
    }
  }
  return o;
}
// gaussian-filtered white noise; large sigmas are generated at reduced resolution and upsampled
function gnoise(rnd,w,h,sigma){
  const f=sigma>=12?4:(sigma>=2.5?2:1);
  const sw=Math.ceil(w/f),sh=Math.ceil(h/f),a=new Float32Array(sw*sh);
  for(let i=0;i<a.length;i++)a[i]=rnd()+rnd()+rnd()-1.5;
  const b=gblur(a,sw,sh,sigma/f);
  return f===1?b:upBilinear(b,sw,sh,w,h);
}
function gblur(a,w,h,sigma){
  const bw=Math.max(1,Math.round((Math.sqrt(4*sigma*sigma+1)-1)/2));
  let o=a;for(let i=0;i<3;i++)o=boxBlurF(o,w,h,bw);return o;
}
function normF(a){let m=0,v=0;const n=a.length;for(let i=0;i<n;i++)m+=a[i];m/=n;for(let i=0;i<n;i++){const d=a[i]-m;v+=d*d}const sd=Math.sqrt(v/n)||1;for(let i=0;i<n;i++)a[i]=(a[i]-m)/sd;return a}
// Procedural concrete: blurred white noise at several scales (no lattice), bug holes, aggregate speckle.
let cfCache=null;
function concreteFields(pw,ph,x0,y0,k,P,seed){
  const key=[pw,ph,k,P.scale,P.density,seed].join('|');
  if(cfCache&&cfCache.key===key)return cfCache.val;
  const val=concreteFields0(pw,ph,x0,y0,k,P,seed);cfCache={key,val};return val;
}
function concreteFields0(pw,ph,x0,y0,k,P,seed){
  const rnd=mulberry32(seed*131+17),n=pw*ph,sc=Math.max(0.3,P.scale/10);
  
  const sand=normF(gnoise(rnd,pw,ph,Math.max(0.5,0.55*k*sc)));
  const grit=normF(gnoise(rnd,pw,ph,Math.max(0.9,1.2*k*sc)));
  const mid=normF(gnoise(rnd,pw,ph,Math.max(1.8,2.8*k*sc)));
  const big=normF(gnoise(rnd,pw,ph,Math.max(4,22*k*sc)));
  const H=new Float32Array(n),A=new Float32Array(n);
  const nz=normF(gnoise(rnd,pw,ph,Math.max(8,60*k*sc)));
  for(let i=0;i<n;i++){
    const g=0.65+0.7/(1+Math.exp(-1.6*nz[i]));
    H[i]=g*(0.9*sand[i]+0.8*grit[i])+0.22*mid[i]+0.08*big[i];
    A[i]=g*(0.08*sand[i]+0.07*grit[i])+0.03*mid[i]+0.03*big[i];
  }
  // bug holes: power-law sizes, elliptical bowls with a darker core and slightly raised rim
  const area=pw*ph/(k*k*sc*sc),N=Math.round(P.density*area*0.00085);
  for(let p=0;p<N;p++){
    const cx=rnd()*pw,cy=rnd()*ph,u=rnd();
    let r=(1.5+2.4*(Math.pow(1-u,-0.6)-1))*1.7*k*sc;if(r>7*k*sc*1.7)r=7*k*sc*1.7;if(r<1.1)r=1.1;
    const asp=0.6+0.8*rnd(),th=(rnd()<0.7?(rnd()-0.5)*1.05:rnd()*Math.PI),ct=Math.cos(th),st=Math.sin(th);
    const dpt=(0.5+0.5*rnd())*(0.6+r/(3*k*sc)),R=Math.ceil(r*1.5)+1;
    for(let y=Math.max(0,Math.floor(cy-R));y<Math.min(ph,cy+R);y++)for(let x=Math.max(0,Math.floor(cx-R));x<Math.min(pw,cx+R);x++){
      const dx=x-cx,dy=y-cy,ex=(dx*ct+dy*st)/(r*asp),ey=(-dx*st+dy*ct)/r,d2=ex*ex+ey*ey;
      if(d2<1){const b=Math.sqrt(1-d2);H[y*pw+x]-=dpt*b*2.2;A[y*pw+x]-=0.30*b*b*b}
      else if(d2<2.2){const q=(d2-1)/1.2;H[y*pw+x]+=dpt*0.18*Math.sin(q*Math.PI)}
    }
  }
  // pale aggregate flecks: small bright blobs
  const NF=Math.round(P.density*area*0.0013);
  for(let p=0;p<NF;p++){
    const cx=rnd()*pw,cy=rnd()*ph,r=(0.8+1.6*rnd())*Math.max(0.8,k*sc),R=Math.ceil(r)+1,amp=0.04+0.06*rnd();
    for(let y=Math.max(0,Math.floor(cy-R));y<Math.min(ph,cy+R);y++)for(let x=Math.max(0,Math.floor(cx-R));x<Math.min(pw,cx+R);x++){
      const dx=x-cx,dy=y-cy,d2=(dx*dx+dy*dy)/(r*r);if(d2<1){A[y*pw+x]+=amp*(1-d2);H[y*pw+x]+=0.5*(1-d2)}
    }
  }
  return{H,A};
}
function calmSub(v){const a=Math.abs(v)/40;return v/(1+a*a*a*a)}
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
  let AL=null;
  if(P.style==='concrete'){const cf=concreteFields(pw,bh+2,x0,y0,Math.max(w,h)/1500,P,P.seed|0);Hh.set(cf.H);AL=cf.A}
  let k=0;
  for(let y=-1;y<bh+1&&P.style!=='concrete';y++){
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
  let DT=null,tsc=1,tox=0,toy=0,tox2=0,toy2=0;
  if(P.photo>0&&P.detail){
    DT=P.detail;const rr=mulberry32((P.seed|0)*17+3);tox=rr()*1024;toy=rr()*1024;tox2=rr()*1024;toy2=rr()*1024;
    tsc=Math.max(w,h)/cs/1000*Math.max(0.3,P.scale/10)/ (P.photoScale||1);
  }
  const dsmp=(u,v)=>{const nx=DT.nx,ny=DT.ny,nx2=nx*2,ny2=ny*2;
    let fu=Math.floor(u),fv=Math.floor(v);const tu=u-fu,tv=v-fv;
    const ix=i=>{i=((i%nx2)+nx2)%nx2;return i>=nx?nx2-1-i:i},iy=i=>{i=((i%ny2)+ny2)%ny2;return i>=ny?ny2-1-i:i};
    const x0=ix(fu),x1=ix(fu+1),y0=iy(fv),y1=iy(fv+1),d=DT.d;
    return (d[y0*nx+x0]*(1-tu)+d[y0*nx+x1]*tu)*(1-tv)+(d[y1*nx+x0]*(1-tu)+d[y1*nx+x1]*tu)*tv};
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
      if(DT){const px=xx/cs/tsc,py=yy/cs/tsc;let dv=(dsmp(px+tox,py+toy)+dsmp((px*0.62-py*0.45)+tox2,(px*0.45+py*0.62)+toy2))*0.7071;dv=dv>3?3:(dv<-3?-3:dv);let bs=0;if(P.bump>0){const hh=0.6/tsc,u1=px+tox,v1=py+toy;bs=-((dsmp(u1+hh,v1)-dsmp(u1-hh,v1))*lx+(dsmp(u1,v1+hh)-dsmp(u1,v1-hh))*ly)*0.5;bs=bs>3?3:(bs<-3?-3:bs)}
        mult*=1+P.photo*(0.11*dv+P.bump*0.09*bs)}
      if(AL){let al=AL[hi]*(P.grain>0?P.grain:1);if(al>0.22)al=0.22;mult*=1+al}
      if(hv<-0.8)mult*=1-(P.softpit?0.06:0.14)*P.depth*P.intensity*Math.min(2,-hv-0.8);
      if(mult<(P.softpit||AL?0.5:0.2))mult=(P.softpit||AL)?0.5:0.2;
      let add=(mult-1)*14;
      const j=(yy*w+xx)*4;
      for(let c=0;c<3;c++){
        const o=sd[j+c],t=(hc?o-calmSub(hc[yy*w+xx])*P.calm:o)*(gr?mult*(1+gr[y*bw+x]*P.grain*0.5):mult)+add;
        out[j+c]=o+(t-o)*m;
      }
    }
  }
  return{data:out,width:w,height:h};
}
