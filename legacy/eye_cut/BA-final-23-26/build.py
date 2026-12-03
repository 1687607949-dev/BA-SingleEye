from trace import O,P,layers
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,zipfile,io,json,shutil,sys
D=O.parent
meta=json.loads(zipfile.ZipFile(D/'BA-HD-camera-audit.zip').read('files.json'))
z=zipfile.ZipFile(D/'高清化图像_4x.zip')
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25)
for idx in map(int,sys.argv[1:]):
 p=P[idx];m=meta[idx-1];x,y=m['anchor'];iw=m['estimated_iris_width'];box=(round((x-iw*1.6)*4),round((y-iw*1.05)*4),round((x+iw*1.6)*4),round((y+iw*1.05)*4))
 src=Image.open(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith('/'+m['name']))))); patch=src.crop(box).convert('RGB'); w,h=patch.size
 # Ensure actual source crop is identical to the coordinate reference.
 assert np.array_equal(np.asarray(patch.resize((960,630),Image.Resampling.LANCZOS)),np.asarray(Image.open(O/f'{idx}-ref.png').convert('RGB')))
 a,wi,clean,shadow,blank=layers(patch,p);folder=O/f'{idx}-{p["role"]}';folder.mkdir(exist_ok=True)
 # Preserve source alpha if present.
 full=src.copy(); clean_native=clean.convert(src.mode)
 if 'A' in src.getbands():clean_native.putalpha(src.crop(box).getchannel('A'))
 full.paste(clean_native,box[:2]);full.save(folder/'clean.png',compress_level=1)
 Image.fromarray(np.rint(a*255).astype('uint8')).save(folder/'aperture.png');Image.fromarray(np.rint(wi*255).astype('uint8')).save(folder/'wipe.png');shadow.save(folder/'shadow.png');blank.save(folder/'blank-detail.png')
 # Pixel preservation verification inside ROI outside aperture.
 aa=np.rint(a*255).astype('uint8'); assert np.array_equal(np.asarray(clean)[aa==0],np.asarray(patch)[aa==0]); assert np.array_equal(np.asarray(blank)[aa==0],np.asarray(patch)[aa==0])
 full.paste(blank.convert(src.mode),box[:2]);full.thumbnail((1254,1254));full.save(folder/'blank-overview.png')
 (folder/'placement.json').write_text(json.dumps(dict(source_filename=m['name'],source_size=list(src.size),roi_box=box,mask_coordinate_space='native ROI; paste at roi_box[0:2]',source_anchor=[x*4,y*4],zoom=m['zoom']/4,screen_anchor=[500,793],iris_width=306,fixed_iris=True,viewbox=[960,630],wipe_note='iris region; clean also rebuilds sclera within aperture to separate shadow',**p),ensure_ascii=False,indent=2))
 result=Image.new('RGB',(1920,675),'#eee');d=ImageDraw.Draw(result);d.text((12,7),f'{idx} {p["role"]} | Original',font=font,fill='black');d.text((972,7),'Iris removed + eyelid shadow',font=font,fill='black');result.paste(patch.resize((960,630),Image.Resampling.LANCZOS),(0,45));result.paste(blank.resize((960,630),Image.Resampling.LANCZOS),(960,45));result.save(O/f'{idx}-compare.png');result.save(folder/'compare.png')
 for f in ['grid','path','test']:shutil.copy2(O/f'{idx}-{f}.png',folder/f'{f}.png')
 print(idx,src.size,src.mode,'verified',flush=True)
