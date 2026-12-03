from trace import P, svgmask, O
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np, zipfile, io, json
D=Path('/mnt/data'); meta=json.loads(zipfile.ZipFile(D/'BA-HD-camera-audit.zip').read('files.json')); z=zipfile.ZipFile(D/'高清化图像_4x.zip')
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25)
for idx,p in P.items():
 m=meta[idx-1]; x,y=m['anchor']; w0=m['estimated_iris_width']; box=(round((x-w0*1.6)*4),round((y-w0*1.05)*4),round((x+w0*1.6)*4),round((y+w0*1.05)*4)); src=Image.open(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith('/'+m['name']))))).convert('RGB'); patch=src.crop(box); w,h=patch.size
 a=svgmask(p['opening'],w,h); sha=np.minimum(svgmask(p['shadow'],w,h),a)*p['alpha']; orig=np.asarray(patch,dtype=np.float32); clean=np.rint(orig*(1-a[...,None])+np.array(p['white'])*a[...,None]).astype('uint8')
 # Erase red remnants along the lower iris boundary of 10 only, preserving the black eyelash pixels.
 if idx==10:
  yy,xx=np.ogrid[:h,:w]; xx=xx*960/w; yy=yy*630/h
  region=(xx>365)&(xx<620)&(yy>363)&(yy<385)&(orig[:,:,0]>orig[:,:,1]+30)&(orig[:,:,0]>orig[:,:,2]+22)&(orig[:,:,0]>45)
  # Limit to the narrow manually identified lower iris edge, not general dilation.
  clean[region]=p['white']; a[region]=1
 sh=np.zeros((h,w,4),dtype='uint8');sh[:,:,:3]=p['shade'];sh[:,:,3]=np.rint(sha*255).astype('uint8'); clean_img=Image.fromarray(clean); shadow=Image.fromarray(sh); blank=Image.alpha_composite(clean_img.convert('RGBA'),shadow).convert('RGB')
 folder=O/f'{idx:02}-{p["role"]}';folder.mkdir(exist_ok=True);full=src.copy();full.paste(clean_img,box[:2]);full.save(folder/'clean.png',compress_level=1)
 Image.fromarray(np.rint(a*255).astype('uint8')).save(folder/'aperture.png');Image.fromarray(np.rint(a*255).astype('uint8')).save(folder/'wipe.png');shadow.save(folder/'shadow.png');blank.save(folder/'blank-detail.png');full.paste(blank,box[:2]);full.thumbnail((1254,1254));full.save(folder/'blank-overview.png')
 (folder/'placement.json').write_text(json.dumps(dict(source_filename=m['name'],source_size=list(src.size),roi_box=box,mask_coordinate_space='native ROI; paste at roi_box[0:2]',source_anchor=[x*4,y*4],zoom=m['zoom']/4,screen_anchor=[500,793],iris_width=306,fixed_iris=True,viewbox=[960,630],**p),ensure_ascii=False,indent=2))
 result=Image.new('RGB',(1920,675),'#eee');d=ImageDraw.Draw(result);d.text((12,7),f'{idx:02} {p["role"]} | Original',font=font,fill='black');d.text((972,7),'Iris removed + eyelid shadow',font=font,fill='black');result.paste(patch.resize((960,630),Image.Resampling.LANCZOS),(0,45));result.paste(blank.resize((960,630),Image.Resampling.LANCZOS),(960,45));result.save(O/f'{idx:02}-compare.png'); print(idx,src.size,flush=True)
