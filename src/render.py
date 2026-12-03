from pathlib import Path
import json,zipfile,math,subprocess,sys,re,os
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.interpolate import PchipInterpolator
ROOT=Path(__file__).resolve().parents[1]
D=ROOT; W,H=1080,1440; X,Y=500,793; S=round(512*306/432); IX=X-S//2; IY=Y-S//2
cv2.setNumThreads(2)
config=json.loads((ROOT/'config/timeline.json').read_text()); shots=config['shots']; order=[s['id'] for s in shots]; cuts=[s['start'] for s in shots]+[shots[-1]['end']]
labels={int(k):v for k,v in config['labels'].items()}
CAST={}
for m in json.loads((ROOT/'config/cast.json').read_text()):
 f=ROOT/'assets/characters'/m['character_folder']; p=json.loads((ROOT/'config'/f"character-{m['id']:02d}.json").read_text()); m['asset_folder']=m['iris_folder']; m['role_id']=m['name']; CAST[m['id']]=(f,p,m)
c=json.loads((ROOT/'config/curves.json').read_text()); curves=[]
for k in 'AB':
 a=np.array(c[k]); curves.append((len(a),PchipInterpolator(np.arange(len(a)),a,axis=0)))
def get_font():
 candidates=[os.environ.get('BA_FONT'), 'DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 'C:/Windows/Fonts/arialbd.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf']
 for f in candidates:
  if f:
   try:return ImageFont.truetype(f,66)
   except OSError:pass
 raise RuntimeError('Install DejaVu Sans Bold or set BA_FONT to a local font file.')
font=get_font()
def over(dst,src):
 a=src[:,:,3:4].astype(np.uint16);return ((dst.astype(np.uint16)*(255-a)+src[:,:,:3].astype(np.uint16)*a+127)//255).astype(np.uint8)
def rgba(path):return np.array(Image.open(path).convert('RGBA'))
def irisload(i):
 f,p,m=CAST[i];ir=D/'assets/irises'/m['asset_folder'];return [rgba(ir/(n+'.png')) for n in ['iris-base','pupil','iris']]
def load(i):
 f,p,m=CAST[i];box=p['roi_box'];ax,ay=p['source_anchor'];s=p['zoom'];im=Image.open(f/'clean.png').convert('RGB');l=max(0,int(ax-850/s));t=max(0,int(ay-1120/s));r=min(im.width,int(ax+950/s));b=min(im.height,int(ay+1100/s));body=np.array(im.crop((l,t,r,b)))
 mask=np.array(Image.open(f/'aperture.png').convert('L'));sh=rgba(f/'shadow.png');assert mask.shape==sh.shape[:2]==(box[3]-box[1],box[2]-box[0]),(i,mask.shape,sh.shape,box)
 base,pupil,iris=irisload(i); name=labels.get(i,m['role_id'].capitalize() if not m['role_id'].startswith('CH') else m['role_id']);label=Image.new('RGBA',(800,110));d=ImageDraw.Draw(label)
 if name:d.text((400,55),name,font=font,anchor='mm',fill='#fff0e1',stroke_width=4,stroke_fill='#795766')
 return dict(body=body,origin=(l,t),box=box,mask=mask,sh=sh,base=base,pupil=pupil,iris=iris,p=p,label=np.array(label),name=name)
def matrix(a,dx,dy,deg,z,origin):
 p=a['p'];s=p['zoom']*z;th=math.radians(deg);c=math.cos(th)*s;sn=math.sin(th)*s;ax,ay=p['source_anchor'];ox,oy=origin;ax-=ox;ay-=oy
 return np.array([[c,-sn,X+dx-c*ax+sn*ay],[sn,c,Y+dy-sn*ax-c*ay]],np.float32)
def render(a,i,f,L,n):
 ll,curve=curves[0 if L>=24 else 1];dx,dy,deg,z,q,blur=curve(min(ll-1,f*ll/L))
 M=matrix(a,dx,dy,deg,z,a['origin']);out=cv2.warpAffine(a['body'],M,(W,H),flags=cv2.INTER_LINEAR,borderValue=(248,248,248))
 if blur>.12:out=cv2.GaussianBlur(out,(0,0),float(blur))
 if abs(q-1)<.0001:ir=a['iris'].copy()
 else:
  pupil=cv2.warpAffine(a['pupil'],np.float32([[q,0,256*(1-q)],[0,q,256*(1-q)]]),(512,512));ir=a['base'].copy();ir[:,:,:3]=over(ir[:,:,:3],pupil)
 ir=cv2.resize(ir,(S,S),interpolation=cv2.INTER_AREA)
 if i==25:ir[:,:,:3]=np.rint(ir[:,:,:3]*.82+np.array([119,126,184])*.18).astype(np.uint8)
 M=matrix(a,dx,dy,deg,z,a['box'][:2]);mm=M.copy();mm[:,2]-=[IX,IY];mask=cv2.warpAffine(a['mask'],mm,(S,S),flags=cv2.INTER_LINEAR);ir[:,:,3]=(ir[:,:,3].astype(np.uint16)*mask.astype(np.uint16)//255).astype(np.uint8)
 out[IY:IY+S,IX:IX+S]=over(out[IY:IY+S,IX:IX+S],ir)
 l,r,t,b=40,960,360,1220;mm=M.copy();mm[:,2]-=[l,t];sh=cv2.warpAffine(a['sh'],mm,(r-l,b-t),flags=cv2.INTER_LINEAR)
 if blur>.12:sh=cv2.GaussianBlur(sh,(0,0),float(blur))
 out[t:b,l:r]=over(out[t:b,l:r],sh)
 if a['name']:out[1170:1280,100:900]=over(out[1170:1280,100:900],a['label'])
 return out
def terminal(f,intro,iris):
 out=np.full((H,W,3),248,np.uint8);t=np.clip((f-48)/(cuts[0]-49) if intro else (f-cuts[-1])/25,0,1);e=t*t*(3-2*t);w=e if intro else 1-e;x=round(260+240*e) if intro else X
 im=cv2.resize(iris,(S,S),interpolation=cv2.INTER_AREA);im[:,:,:3]=np.rint(im[:,:,:3]*w+8*(1-w)).astype(np.uint8);l=x-S//2;out[IY:IY+S,l:l+S]=over(out[IY:IY+S,l:l+S],im);return out

import io, cairosvg
PARAMS=json.loads((ROOT/'config/shadow.json').read_text())
def pathmask(path,w,h,stroke=False):
 attr='fill="none" stroke="white" stroke-width="1.0"' if stroke else 'fill="white"'
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="630" viewBox="0 0 960 630" preserveAspectRatio="none"><path d="{path}" {attr}/></svg>'
 im=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=w*3,output_height=h*3))).convert('RGBA').getchannel('A')
 return np.array(im.resize((w,h),Image.Resampling.BOX),dtype=np.float32)/255

def new_shadow(a):
 p=a['p']; ap=a['mask'].astype(np.float32)/255;h,w=ap.shape
 shape=np.minimum(pathmask(p['shadow'],w,h),ap)
 sigma=PARAMS['sigma_screen_px']/p['zoom']; blur=lambda z:cv2.GaussianBlur(z,(0,0),sigma,borderType=cv2.BORDER_CONSTANT)
 strength=np.clip(PARAMS['opacity_offset']+PARAMS['opacity_scale']*p['alpha'],PARAMS['opacity_min'],PARAMS['opacity_max'])
 # Preserve the original faint shade on Arona rather than impose a dark stripe.
 if p['alpha']<.08: strength=.16
 alpha=np.clip(blur(shape)/np.maximum(blur(ap),1e-6),0,1)*ap*strength
 sh=np.zeros((h,w,4),np.uint8);sh[:,:,:3]=PARAMS['color'];sh[:,:,3]=np.rint(alpha*255).astype(np.uint8)
 im=Image.fromarray(sh)
 if 'hair' in p:
  for path,col,op,stroke in [(p['hair'],p['haircolor'],p['hairalpha'],False),(p['hairline'],[55,49,68],.48,True)]:
   hm=np.minimum(pathmask(path,w,h,stroke),ap)*op
   rgba=np.zeros((h,w,4),np.uint8);rgba[:,:,:3]=col;rgba[:,:,3]=np.rint(hm*255).astype(np.uint8);im=Image.alpha_composite(im,Image.fromarray(rgba))
 return np.array(im)



def main():
 import argparse, gc
 ap=argparse.ArgumentParser(description='Single-eye meme renderer, V3 labels and V2 shadow')
 ap.add_argument('--output',type=Path,default=ROOT/'output/rebuilt.mp4')
 ap.add_argument('--start',type=int,default=0);ap.add_argument('--end',type=int,default=config['frames'])
 ap.add_argument('--no-audio',action='store_true');ap.add_argument('--audio',type=Path,default=ROOT/'assets/audio/original-audio.m4a')
 ap.add_argument('--preview',type=int,help='Render one frame to PNG instead of MP4')
 ap.add_argument('--crf',type=int,default=17);ap.add_argument('--preset',default='veryfast')
 args=ap.parse_args();args.output.parent.mkdir(parents=True,exist_ok=True)
 if args.preview is not None: args.start,args.end=args.preview,args.preview+1
 if not 0<=args.start<args.end<=config['frames']:ap.error('Invalid frame range')
 intro=irisload(order[0])[2];outro=irisload(order[-1])[2];last=None;a=None
 def frame(f):
  nonlocal last,a
  if f<cuts[0]:return terminal(f,True,intro)
  if f>=cuts[-1]:return terminal(f,False,outro)
  n,shot=next((n,s) for n,s in enumerate(shots) if s['start']<=f<s['end'])
  if last!=n:
   a=None;gc.collect();a=load(shot['id']);a['sh']=new_shadow(a);last=n;print('Shot',n+1,a['name'],flush=True)
  return render(a,shot['id'],f-shot['start'],shot['end']-shot['start'],n)
 if args.preview is not None:
  Image.fromarray(frame(args.preview)).save(args.output.with_suffix('.png'));return
 cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-']
 if not args.no_audio:cmd+=['-ss',str(args.start/60),'-i',str(args.audio),'-map','0:v','-map','1:a','-c:a','aac','-b:a','192k']
 else:cmd+=['-an']
 cmd+=['-c:v','libx264','-threads','3','-preset',args.preset,'-crf',str(args.crf),'-pix_fmt','yuv420p','-movflags','+faststart','-t',str((args.end-args.start)/60),str(args.output)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for f in range(args.start,args.end):
   proc.stdin.write(frame(f).tobytes())
  proc.stdin.close()
  if proc.wait():raise RuntimeError('FFmpeg failed')
 except BaseException:
  proc.kill();proc.wait();raise
if __name__=='__main__':main()
