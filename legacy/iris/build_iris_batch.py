from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json, shutil, math, io, zipfile
import cairosvg
D=Path('/mnt/data'); O=D/'BA-iris-library'; O.mkdir(exist_ok=True)
R=json.loads((D/'ba-hd-review/files.json').read_text())
# Each entry manually art-directed against the corresponding source eye crop.
# rim, upper, lower, reflection, pupil, pupil geometry, pattern, highlights
S={
1: ('reisa','#23223c','#34304f','#635e93','#a299fd','#55527d',(36,51),'mountain',[(121,126,32,44,-20,'#fff'),(169,164,10,14,0,'#fff'),(362,284,10,6,20,'#f6dd65')]),
2: ('karin','#52220d','#8d4b15','#f5b62b','#ffe435','#401b16',(24,101),'yellow_band',[]),
3: ('arona','#293b6d','#444d89','#416db1','#19d5ef','#15d6ed',(24,43),'arona',[(409,100,51,38,35,'#fff'),(110,381,14,8,-34,'#c5c9d9')]),
4: ('CH0058','#703b28','#8c6754','#e5b86f','#fff4a0','#ffdf91',(37,49),'gold_arcs',[(111,112,43,30,-25,'#fff'),(158,166,12,7,-35,'#fff'),(436,298,25,9,-16,'#fff8e0')]),
5: ('CH0204','#171b42','#272b5b','#7a84cf','#a6b1f4','#131a38',(53,71),'blue_rings',[(100,319,50,35,-18,'#fff')]),
6: ('hanako','#555329','#586b30','#b5d94f','#e2f5a0','#f8ffdf',(31,54),'green_wave',[(91,155,23,18,-25,'#d8f48b'),(416,177,32,24,25,'#fff')]),
7: ('CH0225','#20201e','#292825','#5a5651','#9b958a','#242321',(31,52),'gray_flower',[(247,280,20,21,0,'#fff')]),
8: ('CH0230','#6b285d','#9a357c','#cf72c5','#f0a4e9','#9e4c9c',(19,80),'pink_rings',[(405,310,33,18,0,'#fff')]),
9: ('source09','#593a29','#755039','#d5a63c','#ffdd70','#50362b',(24,64),'gold_lobe',[(409,129,29,29,0,'#fff'),(355,152,13,12,0,'#69cb76'),(380,175,9,7,0,'#ebf2d7')]),
10:('source10','#300e17','#97171f','#c22c2d','#d63b42','#4e101b',(25,97),'plain',[]),
11:('chiaki','#662338','#873146','#bc4b73','#fc78ab','#3a1726',(16,85),'round_bottom',[(116,105,44,23,-24,'#fff')]),
12:('aris',),
13:('mari','#244f68','#3d799b','#71bddb','#9bdded','#4e8eaa',(34,64),'aqua_petals',[(110,116,28,17,-25,'#e9ffff'),(151,95,8,17,15,'#e5ffff')]),
14:('saori','#182c63','#899be5','#d5e4ff','#f3f8ff','#1d3679',(25,43),'pale_blue',[(100,313,31,19,-18,'#fff')]),
15:('shiroko','#243448','#15465f','#53cbd8','#84f0ec','#1c3c63',(28,68),'teal_flame',[(69,233,44,29,-12,'#fff'),(450,298,22,13,0,'#fff')]),
16:('source16','#1b224a','#44466f','#9e8ed5','#c6b9ff','#42436b',(47,70),'lavender_rays',[(104,105,40,27,-8,'#fff')]),
17:('kei','#5c1034','#a81045','#ff3c91','#ff8fc1','#ffc2de',(28,45),'neon_rings',[(132,162,16,16,0,'#fff'),(117,200,13,19,0,'#fff'),(399,370,19,17,-15,'#fff')]),
18:('kayoko',),
19:('source19','#641c32','#74142f','#ae2854','#e55c83','#fff2f4',(26,42),'rose_lobe',[(434,195,34,19,-16,'#fff')]),
20:('source20','#292153','#473a89','#7362c4','#9eaeff','#d33688',(14,59),'blue_wave',[(105,115,28,24,-12,'#fff'),(418,381,17,13,14,'#fff')]),
21:('maki','#192b44','#132944','#2465b5','#65caf4','#fbfcff',(44,65),'ocean_wave',[(119,100,40,40,0,'#fff'),(421,318,21,19,0,'#fff')]),
22:('hikari','#803207','#d98a29','#ffc147','#ffeb91','#9b641f',(40,65),'gold_circle',[(297,92,26,11,-34,'#fff'),(98,309,44,29,-30,'#fff')]),
23:('nozomi','#7e3e13','#d58c2c','#ffc54b','#ffeb93','#9d6829',(42,67),'gold_circle',[(94,236,47,32,0,'#fff'),(434,287,18,12,-12,'#fff')]),
24:('source24','#241e3d','#494478','#9586d1','#d9ccff','#24201e',(25,49),'purple_crescent',[(318,110,12,8,0,'#fff'),(418,205,47,34,30,'#fff')]),
25:('source25','#252e52','#36416a','#858dbd','#a5afd8','#2d385c',(34,59),'lens_blue',[]),
26:('kazusa','#4d1017','#85242c','#c64e57','#f28b92','#4b151b',(24,77),'round_bottom',[(122,121,33,25,-26,'#fff')]),
27:('momoi','#602442','#94285e','#ed4b9c','#ff8db7','#6c214d',(28,52),'momoi',[(257,88,36,37,0,'#fff'),(257,157,15,16,0,'#fff')])}

def ellipse(x,y,rx,ry,fill,extra=''):
 return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" {extra}/>'
def path(d,fill,extra=''):
 return f'<path d="{d}" fill="{fill}" {extra}/>'
def ring(rx,ry,color,width,opacity=1):
 return ellipse(256,256,rx,ry,'none',f'stroke="{color}" stroke-width="{width}" opacity="{opacity}"')
def wave(color,depth=365,extra=''):
 return path(f'M30 420 Q118 {depth-85} 190 {depth} Q256 {depth+86} 322 {depth} Q394 {depth-85} 482 420 V520 H30Z',color,extra)
def grad(id,a,b): return f'<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
def svg(body):return '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">'+body+'</svg>'
def render(s):
 return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode(),output_width=1536,output_height=1536))).convert('RGBA').resize((512,512),Image.Resampling.LANCZOS)
def make(i,s,folder):
 name,rim,top,bottom,reflect,pc,pr,kind,high=s
 defs='<defs><clipPath id="disc"><ellipse cx="256" cy="256" rx="216" ry="243"/></clipPath>'+grad('main',top,bottom)+grad('reflect',reflect,reflect)+'</defs>'
 body=ellipse(256,256,216,243,'url(#main)');pupil=''
 # bespoke lower reflections and eye motifs, based on visible source
 if kind=='mountain':
  body+=path('M74 418 Q118 321 166 320 Q206 321 256 362 Q313 303 353 321 Q404 333 448 422 L475 520 H37Z',reflect)
  body+=path('M72 470 Q163 438 256 360 Q355 438 455 470 V520 H72Z','#d5cfff','opacity=".65"')
 elif kind=='yellow_band':
  body+=path('M40 303 Q256 288 472 303 V520 H40Z',reflect);body+=ellipse(256,228,46,96,'#9b3520')
 elif kind=='arona':
  body+=ellipse(256,444,116,88,reflect)+ellipse(256,256,48,83,'#3b4d8b','stroke="#334479" stroke-width="3"')
 elif kind=='gold_arcs':
  body+=ellipse(256,444,148,122,reflect)+path('M91 280 Q75 360 157 407 L177 386 Q114 349 120 292Z','#ffdc83')+path('M392 275 Q439 342 366 400 L345 377 Q400 337 373 295Z','#ffdc83')
 elif kind=='blue_rings':
  body+=ellipse(256,411,139,96,reflect,'opacity=".72"')+ring(125,145,'#4c568f',5,.85)
 elif kind=='green_wave':
  body+=wave(reflect,359)+ellipse(256,447,158,104,'#d0ec74','opacity=".75"')
 elif kind=='gray_flower':
  body+=wave(reflect,355)+ellipse(256,428,126,86,'#73716a','opacity=".8"')
 elif kind=='pink_rings':
  body+=ring(171,196,'#e29ddd',24,.64)+ring(104,145,'#f0a4e9',29,.82)
 elif kind=='gold_lobe':
  body+=ellipse(256,415,172,120,reflect)+ellipse(215,113,39,35,'#a78051','opacity=".55"')
 elif kind=='round_bottom':
  body+=ellipse(256,447,166,122,reflect)
 elif kind=='aqua_petals':
  body+=path('M82 470 Q107 367 181 347 Q209 332 256 389 Q300 332 331 347 Q414 372 430 470 V520 H82Z',reflect,'opacity=".68"')
 elif kind=='pale_blue':
  body+=ellipse(256,426,149,98,reflect,'opacity=".72"')+ring(174,196,'#9cacdf',8,.6)
 elif kind=='teal_flame':
  body+=path('M60 460 Q104 390 157 326 Q174 405 256 435 Q336 402 351 326 Q407 390 452 460 L480 520 H36Z',reflect,'opacity=".55"')
 elif kind=='lavender_rays':
  body+=ellipse(256,414,173,119,reflect)
  for a in [-56,-28,0,28,56]:body+=ellipse(256,416,9,35,'#e1d6ff',f'opacity=".55" transform="rotate({a} 256 330)"')
 elif kind=='neon_rings':
  body+=ellipse(256,436,160,108,reflect,'opacity=".68"')+ring(164,184,'#ff94cb',16,.73)+ring(104,120,'#ffb1df',13,.78)
 elif kind=='rose_lobe':
  body+=ellipse(256,405,165,130,reflect,'opacity=".7"')+ellipse(256,418,70,39,'#f47a98')
 elif kind=='blue_wave':
  body+=wave(reflect,350)+ellipse(256,256,44,80,'#343080','opacity=".85"')
 elif kind=='ocean_wave':
  body+=wave('#3188dd',342)+ellipse(256,448,119,83,reflect)
 elif kind=='gold_circle':
  body+=ellipse(256,434,163,120,reflect)+ellipse(256,256,pr[0]+5,pr[1]+5,'#794617')
 elif kind=='purple_crescent':
  body+=ellipse(256,421,162,132,reflect)+path('M115 292 Q123 348 154 368 Q136 328 145 299Z','#3d326b')+path('M397 292 Q389 348 358 368 Q376 328 367 299Z','#3d326b')
 elif kind=='lens_blue':
  body+=ellipse(256,395,167,117,reflect,'opacity=".55"')
 elif kind=='momoi':
  body+=ellipse(256,420,154,116,reflect)+ellipse(256,256,57,101,'#ae3a80')
 # independent inner pupil; highlights remain static except Momoi's tiny internal dot
 if kind=='teal_flame':pupil=path('M256 184 Q308 252 256 328 Q204 252 256 184Z',pc,'stroke="#18374c" stroke-width="4"')
 else:pupil=ellipse(256,256,*pr,pc)
 if kind in ['mountain','blue_rings','lavender_rays']: pupil=ellipse(256,256,*pr,pc,'stroke="'+rim+'" stroke-width="4"')
 if kind=='ocean_wave':pupil=ellipse(256,256,*pr,pc,'stroke="#172940" stroke-width="9"')
 if kind=='arona':pupil=ellipse(256,256,*pr,pc)
 for x,y,rx,ry,a,c in high:body+=ellipse(x,y,rx,ry,c,f'transform="rotate({a} {x} {y})"')
 body+=ellipse(256,256,212,239,'none',f'stroke="{rim}" stroke-width="8"')
 base=defs+'<g clip-path="url(#disc)">'+body+'</g>'
 for k,b in [('iris-base',base),('pupil',pupil),('iris',base+pupil)]:
  text=svg(b);(folder/(k+'.svg')).write_text(text);render(text).save(folder/(k+'.png'))
 Image.alpha_composite(Image.open(folder/'iris-base.png'),Image.open(folder/'pupil.png')).save(folder/'iris.png')

manifest=[]
for i,s in S.items():
 folder=O/f'{i:02}_{s[0]}';folder.mkdir(exist_ok=True)
 if i in [12,18]:
  old=D/('BA-Arisu-iris-code' if i==12 else 'BA-red-iris-test')
  for f in old.glob('*'):
   if f.suffix in ['.png','.svg','.py','.json']:shutil.copy2(f,folder/f.name)
 else:make(i,s,folder)
 ref=R[i-1] if i<=26 else {'id':27,'name':'6d624252-4b32-446c-b424-76e1d3312970.webp','anchor':[474,628],'estimated_iris_width':96}
 source=D/'ba-hd-review'/f'{i:02}.png' if i<=26 else D/ref['name']
 im=Image.open(source).convert('RGB'); x,y=ref['anchor'];w=ref['estimated_iris_width'];im.crop((x-int(w*.93),y-int(w*.8),x+int(w*.93),y+int(w*.8))).save(folder/'reference.png')
 info={'id':i,'source_filename':ref['name'],'asset_folder':folder.name,'role_id':s[0],'role_id_status':'provisional' if s[0].startswith(('source','CH')) else 'working_label','canvas':[512,512],'iris_size':[432,486],'pivot':[256,256],'screen_anchor':[500,793],'screen_iris_width':306,'pupil_independent':True,'approved_reused':i in [12,18],'note':'Visible traits reproduced using SVG; hidden portion reconstructed. Lens overlay for 25 not included.' if i==25 else 'Visible traits reproduced using SVG; hidden portion reconstructed.'}
 (folder/'asset-info.json').write_text(json.dumps(info,ensure_ascii=False,indent=2));manifest.append(info)
 print(i,folder.name,flush=True)
(O/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
shutil.copy2(__file__,O/'build_iris_batch.py')
# visual comparison, each source and finished plate shown at equal tile size
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
for start in [0,9,18]:
 sheet=Image.new('RGB',(1260,960),'#eaeaea');d=ImageDraw.Draw(sheet)
 for j,m in enumerate(manifest[start:start+9]):
  f=O/m['asset_folder'];x=j%3*420;y=j//3*320;d.text((x+10,y+8),m['asset_folder'],font=font,fill='#222')
  a=Image.open(f/'reference.png').convert('RGB');a.thumbnail((200,240));sheet.paste(a,(x+10+(200-a.width)//2,y+38+(240-a.height)//2))
  b=Image.open(f/'iris.png');b.thumbnail((200,240));sheet.paste(b,(x+214+(200-b.width)//2,y+38+(240-b.height)//2),b)
  d.text((x+15,y+285),'Source',font=font,fill='#555');d.text((x+220,y+285),'SVG iris',font=font,fill='#555')
 sheet.save(D/f'BA-iris-review-{start//9+1}.png')
# machine validation exact alpha composition and bounds
for m in manifest:
 f=O/m['asset_folder'];a,b,c=[Image.open(f/(k+'.png')).convert('RGBA') for k in ['iris-base','pupil','iris']]
 assert a.size==b.size==c.size==(512,512)
 assert Image.alpha_composite(a,b).tobytes()==c.tobytes(),f
 assert c.getpixel((0,0))[3]==0
print('validated',len(manifest)*3,'PNG layers')
(O/'README.txt').write_text('BA iris library: 26 numbered inputs from 高清化图像.zip plus Momoi (27). Match by source_filename in manifest.json, not tentative role labels. All 512x512 RGBA, nominal 432x486 iris, pivot 256,256. iris-base + pupil = iris. Only pupil scales during animation; fixed screen anchor 500,793, width 306. 12 and 18 reuse approved assets unchanged. All other layers are new procedural SVG reconstructions, including hidden parts. 25 requires separate glasses overlay during compositing. No portrait sharpening or eye-socket edits in this delivery. Validate against final enlarged character variants before rendering.\n')
with zipfile.ZipFile(D/'BA-iris-library-27.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for f in O.rglob('*'):
  if f.is_file():z.write(f,f.relative_to(O))
 for i in range(1,4):z.write(D/f'BA-iris-review-{i}.png',f'preview/BA-iris-review-{i}.png')
print('ZIP', (D/'BA-iris-library-27.zip').stat().st_size)
