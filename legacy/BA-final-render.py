from pathlib import Path
import json,zipfile,math,subprocess,sys,re,os
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.interpolate import PchipInterpolator
D=Path('/mnt/data'); W,H=1080,1440; X,Y=500,793; S=round(512*306/432); IX=X-S//2; IY=Y-S//2
cv2.setNumThreads(2)
BATCH=['BA-precise-3','BA-precise-5','BA-redo-3-v2','BA-redo-5-v3','BA-precise-17-19','BA-precise-20-22-v2','BA-final-23-26']
manifest=json.loads((D/'BA-iris-library/manifest.json').read_text()); lookup={m['source_filename']:m for m in manifest}; CAST={}
for b in BATCH:
 for pp in (D/b).glob('*/placement.json'):
  p=json.loads(pp.read_text()); m=lookup[p['source_filename']]; CAST[m['id']]=(pp.parent,p,m)
assert len(CAST)==26
old=zipfile.ZipFile(D/'SingleEye-project.zip').read('solo/compositor.ts').decode(); curves=[]
for k in 'AB':
 s=re.search(r'const '+k+r'=\s*(\[.*?\]);',old,re.S).group(1); a=np.array(eval(s,{'__builtins__':{}}));curves.append((len(a),PchipInterpolator(np.arange(len(a)),a,axis=0)))
order=[3,15,12,22,4,18,5,2,6,14,21,7,8,9,11,10,13,1,26,16,19,20,23,24,25,12,18,3,26,17]
assert len(order)==30 and len(set(order))==26
z=zipfile.ZipFile(D/'BA25-repaired-project.zip'); cuts=[2*i for i in json.loads(z.read('02-reference/video-cuts.json'))['cuts']];shots=[dict(id=i,start=a,end=b) for i,a,b in zip(order,cuts,cuts[1:])]
labels={3:'Arona',12:'Arisu',25:'',9:'',10:'',16:'',19:'',20:'',24:''};font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',66)
def over(dst,src):
 a=src[:,:,3:4].astype(np.uint16);return ((dst.astype(np.uint16)*(255-a)+src[:,:,:3].astype(np.uint16)*a+127)//255).astype(np.uint8)
def rgba(path):return np.array(Image.open(path).convert('RGBA'))
def irisload(i):
 f,p,m=CAST[i];ir=D/'BA-iris-library'/m['asset_folder'];return [rgba(ir/(n+'.png')) for n in ['iris-base','pupil','iris']]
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
if __name__=='__main__':
 if '--check' in sys.argv:
  sheet=Image.new('RGB',(6*216,5*320),'#eee');d=ImageDraw.Draw(sheet)
  for n,s in enumerate(shots):
   a=load(s['id']);fr=render(a,s['id'],s['end']-s['start']-1,s['end']-s['start'],n);img=Image.fromarray(fr).resize((216,288),Image.Resampling.LANCZOS);x=n%6*216;y=n//6*320;sheet.paste(img,(x,y+25));d.text((x+4,y+4),f"{n+1}: {s['id']:02d} {a['name']}",fill='black')
  sheet.save(D/'BA-final-shot-review.jpg',quality=95);sys.exit(0)
 (D/'BA-final-timeline.json').write_text(json.dumps(dict(fps=60,width=W,height=H,frames=808,anchor=[X,Y],introEnd=cuts[0],outroStart=cuts[-1],shots=shots,labels={str(i):labels.get(i,m['role_id']) for i,(f,p,m) in CAST.items()},notes='Four reprises; original audio; A full beat, B half beat'),ensure_ascii=False,indent=2))
 audio=D/'BA-final-audio.m4a';audio.write_bytes(z.read('03-project/public/production/original-audio.m4a'))
 cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-i',str(audio),'-map','0:v','-map','1:a','-c:v','libx264','-threads','3','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart','-t',str(808/60),str(D/'BA-SingleEye-Final.mp4')]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE);intro=irisload(order[0])[2];outro=irisload(order[-1])[2];n=-1
 for f in range(808):
  if f<cuts[0]:fr=terminal(f,True,intro)
  elif f>=cuts[-1]:fr=terminal(f,False,outro)
  else:
   if n<0 or f>=shots[n]['end']:
    n+=1;s=shots[n];a=load(s['id']);print(f,s['id'],a['name'],flush=True)
   fr=render(a,s['id'],f-s['start'],s['end']-s['start'],n)
  proc.stdin.write(fr.tobytes())
 proc.stdin.close();assert proc.wait()==0;print('DONE',flush=True)
