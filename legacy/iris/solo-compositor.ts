export type ID='CH0335'|'NP0070';
type Eye={anchor:number[],geometryOrigin:number[],geometryScale:number,aperture:string};
export type Plate={clean:HTMLImageElement; shadow:HTMLImageElement; raw:HTMLImageElement;
 background:HTMLCanvasElement; pupil:HTMLCanvasElement; pivot:[number,number]; eye:Eye; opening:Path2D};
const make=()=>Object.assign(document.createElement('canvas'),{width:512,height:512});
export function prepare(id:ID,clean:HTMLImageElement,shadow:HTMLImageElement,raw:HTMLImageElement,matte:HTMLImageElement,eye:Eye):Plate{
 const opening=new Path2D(),k=eye.geometryScale;opening.addPath(new Path2D(eye.aperture),new DOMMatrix([k,0,0,k,...eye.geometryOrigin]));
 const pivot:[number,number]=id==='CH0335'?[256.5,254]:[258.5,250];
 const background=make(),ctx=background.getContext('2d',{willReadFrequently:true})!;
 ctx.drawImage(raw,0,0);
 const rawPixels=ctx.getImageData(0,0,512,512),fill=ctx.createImageData(512,512);fill.data.set(rawPixels.data);
 const pupil=make(),q=pupil.getContext('2d',{willReadFrequently:true})!;q.drawImage(matte,0,0);const mask=q.getImageData(0,0,512,512).data;
 const pix=(x:number,y:number,j:number)=>rawPixels.data[(512*y+x)*4+j];
 const sample=(x:number,y:number,j:number)=>{const t=Math.floor(y);return pix(x,t,j)*(1-y+t)+pix(x,t+1,j)*(y-t)};
 for(let y=137;y<357;y++){
  let lo=512,hi=-1;for(let x=184;x<330;x++)if(mask[(512*y+x)*4+3]){lo=Math.min(lo,x);hi=x}
  if(hi<lo)continue;
  const L=lo-3,R=hi+3;
  // Continue the two existing color fields behind the shrinking pupil. The violet
  // upper-band edge is a shallow arc. Everything outside the pupil matte is untouched.
  const bend=(x:number)=>id==='NP0070'?.00093*(x-251)**2:0;
  for(let x=lo;x<=hi;x++){const n=(512*y+x)*4,alpha=mask[n+3]/255,f=(x-L)/(R-L);
   for(let j=0;j<3;j++){const a=sample(L,y+bend(L)-bend(x),j),b=sample(R,y+bend(R)-bend(x),j);
    fill.data[n+j]=rawPixels.data[n+j]*(1-alpha)+(a*(1-f)+b*f)*alpha}
  }
 }
 ctx.putImageData(fill,0,0);q.globalCompositeOperation='source-in';q.drawImage(raw,0,0);q.globalCompositeOperation='source-over';
 return {clean,shadow,raw,background,pupil,pivot,eye,opening};
}
// Measured entrance trajectories: x/y shift in shot space, signed screen rotation,
// scale relative to settled head, pupil dilation, body-only entrance softening.
const A=[
 [106,-11.5,-2.11,1.028,.43,6.5],[60,-4.8,-1.19,1.019,.83,2.1],[41,-2.5,-.66,1.012,.96,.55],[32.6,-2,-.38,1.007,1.025,.12],
 [28.8,-1.77,-.23,1.004,1.043,0],[26.8,-1.52,-.126,1.002,1.047,0],[25.7,-1.34,-.082,1.001,1.043,0],[25.1,-1.35,-.053,1.001,1.04,0],
 [24.45,-1.25,-.023,1.001,1.035,0],[23.85,-1.20,-.017,1,1.03,0],[21.61,-.97,0,1,1.02,0],[16.65,-.76,0,1,1.012,0],[9.52,-.46,0,1,1.004,0],[0,0,0,1,1,0]];
const B=[
 [86,5.73,1.77,1.026,.36,6.6],[37.1,2.08,1.00,1.017,.76,2.25],[16.65,.88,.56,1.010,.905,.60],
 [7.92,.27,.32,1.006,.95,.14],[3.92,.23,.178,1.003,.983,0],[1.96,.093,.077,1.001,1,0],[.80,.018,.019,1,1,0],[0,0,0,1,1,0]];
// Shape-preserving cubic interpolation between measured 29.97-Hz samples.
const slope=(a:number,b:number)=>a*b>0?2*a*b/(a+b):0;
export function pose(which:0|1,phase:number){
 const a=which===0?A:B,z=Math.max(0,Math.min(a.length-1,phase)),i=Math.min(a.length-2,Math.floor(z)),t=z-i;
 return a[i].map((v,j)=>{const w=a[i+1][j],d=w-v,p=i===0?d:slope(v-a[i-1][j],d),q=i+2===a.length?d:slope(d,a[i+2][j]-w);
 return (2*t**3-3*t*t+1)*v+(t**3-2*t*t+t)*p+(-2*t**3+3*t*t)*w+(t**3-t*t)*q});
}
export type Style={anchorX:number;anchorY:number;irisWidth:number;headMovement:number;bodyBlur:number;labels:boolean;showGuides:boolean;pulse:number;frameRate:number};
export function paint(g:CanvasRenderingContext2D,a:Plate,id:ID,f:number,len:number,which:0|1,p:Style,name:string,rendering:boolean){
 const [dx,dy,deg,z,q,blur]=pose(which,f*(which===0?14:8)/len);
 const X=p.anchorX,Y=p.anchorY,scale=p.irisWidth/432,unit=p.headMovement;
 const baseline=id==='CH0335'?{zoom:4.23,tilt:-8,ax:13,ay:0}:{zoom:4.67,tilt:10,ax:4,ay:-1};
 const m=new DOMMatrix().translate(X+baseline.ax+dx*unit,Y+baseline.ay+dy*unit)
 .rotate(baseline.tilt+deg*unit).scale(baseline.zoom*(1+(z-1)*unit)).translate(-a.eye.anchor[0],-a.eye.anchor[1]);
 g.setTransform(1,0,0,1,0,0);g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';g.fillStyle=id==='CH0335'?'#e9e7ef':'#e5ecf5';g.fillRect(0,0,1080,1440);
 const moving=(im:HTMLImageElement)=>{g.save();g.setTransform(m);g.filter=blur*p.bodyBlur>.12?'blur('+(blur*p.bodyBlur).toFixed(2)+'px)':'none';g.drawImage(im,0,0);g.restore()};
 moving(a.clean);g.save();g.setTransform(m);g.clip(a.opening);
 const [cx,cy]=a.pivot;g.setTransform(scale,0,0,scale,X-scale*cx,Y-scale*cy);
 const s=1+(q-1)*p.pulse;
 if(Math.abs(s-1)<.00001)g.drawImage(a.raw,0,0); // exact approved bitmap, no internal remap
 else{g.drawImage(a.background,0,0);g.translate(cx,cy);g.scale(s,s);g.drawImage(a.pupil,-cx,-cy)}
 g.restore();moving(a.shadow);
 if(p.labels){
  g.save();g.textAlign='center';g.textBaseline='middle';g.font='700 72px "Trebuchet MS", Arial, sans-serif';g.lineJoin='round';
  const labelX=500+dx*.08,labelY=1225+dy*.08;g.strokeStyle=id==='CH0335'?'#862948':'#4a446b';g.lineWidth=6;g.strokeText(name,labelX,labelY);
  g.fillStyle=id==='CH0335'?'#ffc6db':'#dcd5ff';g.fillText(name,labelX,labelY);g.restore()
 }
 if(p.showGuides&&!rendering){g.save();g.setTransform(m);g.lineWidth=.65;g.strokeStyle='#34c89c';g.stroke(a.opening);g.restore();g.save();g.strokeStyle='#f42872';g.lineWidth=2;g.beginPath();g.moveTo(X-15,Y);g.lineTo(X+15,Y);g.moveTo(X,Y-15);g.lineTo(X,Y+15);g.stroke();g.restore()}
}
