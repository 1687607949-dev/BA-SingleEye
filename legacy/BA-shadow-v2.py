from pathlib import Path
import runpy, numpy as np, cv2, json, io, cairosvg
from PIL import Image,ImageDraw,ImageFont
D=Path('/mnt/data'); R=runpy.run_path(str(D/'BA-final-render.py')); O=D/'BA-shadow-v2-preview';O.mkdir(exist_ok=True)
# Use existing hand-traced shadow shape. Blur only its intensity, normalized by aperture.
# Retain separate translucent hair reconstruction in 20 and 22.
PARAMS={'color':[12,10,16],'sigma_screen_px':16.0,'opacity_min':.19,'opacity_max':.34,'opacity_scale':.24,'opacity_offset':.16}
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

if __name__=='__main__':
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
 for i in [12,25,26]:
  a=R['load'](i);old=R['render'](a,i,20,28,0);a['sh']=new_shadow(a);new=R['render'](a,i,20,28,0)
  crop=(120,460,900,1060);before=Image.fromarray(old).crop(crop);after=Image.fromarray(new).crop(crop)
  sheet=Image.new('RGB',(1560,646),'#eeeeee');d=ImageDraw.Draw(sheet);d.text((12,9),f'{i:02d}  V1 shadow',font=font,fill='black');d.text((792,9),'V2  dark / feathered shadow',font=font,fill='black');sheet.paste(before,(0,46));sheet.paste(after,(780,46));sheet.save(O/f'{i:02d}-compare.png');Image.fromarray(new).save(O/f'{i:02d}-frame.png')
  print(i,flush=True)
 (O/'parameters.json').write_text(json.dumps(PARAMS,indent=2))
