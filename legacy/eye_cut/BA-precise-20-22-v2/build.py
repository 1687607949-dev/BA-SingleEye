from trace import D,O,P,meta,layers,trace
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,zipfile,io,json,shutil
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25)
z=zipfile.ZipFile(D/'高清化图像_4x.zip')
for idx,p in P.items():
 m=meta[idx-1];x,y=m['anchor'];iw=m['estimated_iris_width'];box=(round((x-iw*1.6)*4),round((y-iw*1.05)*4),round((x+iw*1.6)*4),round((y+iw*1.05)*4))
 src=Image.open(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith('/'+m['name']))))).convert('RGB'); patch=src.crop(box); w,h=patch.size
 a,clean,shadow,blank=layers(patch,p);folder=O/f'{idx}-{p["role"]}';folder.mkdir(exist_ok=True)
 full=src.copy();full.paste(clean,box[:2]);full.save(folder/'clean.png',compress_level=1)
 am=Image.fromarray(np.rint(a*255).astype('uint8'));am.save(folder/'aperture.png');am.save(folder/'wipe.png');shadow.save(folder/'shadow.png');blank.save(folder/'blank-detail.png')
 full.paste(blank,box[:2]);full.thumbnail((1254,1254));full.save(folder/'blank-overview.png')
 (folder/'placement.json').write_text(json.dumps(dict(source_filename=m['name'],source_size=list(src.size),roi_box=box,mask_coordinate_space='native ROI; paste at roi_box[0:2]',source_anchor=[x*4,y*4],zoom=m['zoom']/4,screen_anchor=[500,793],iris_width=306,fixed_iris=True,viewbox=[960,630],**p),ensure_ascii=False,indent=2))
 result=Image.new('RGB',(1920,675),'#eee');d=ImageDraw.Draw(result);d.text((12,7),f'{idx} {p["role"]} | Original',font=font,fill='black');d.text((972,7),'Iris removed + eyelid shadow',font=font,fill='black');result.paste(patch.resize((960,630),Image.Resampling.LANCZOS),(0,45));result.paste(blank.resize((960,630),Image.Resampling.LANCZOS),(960,45));result.save(O/f'{idx}-compare.png');result.save(folder/'compare.png')
 for f in ['grid','path','test']:shutil.copy2(O/f'{idx}-{f}.png',folder/f'{f}.png')
 print(idx,src.size,flush=True)
