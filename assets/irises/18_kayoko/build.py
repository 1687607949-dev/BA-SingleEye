from pathlib import Path
from PIL import Image, ImageDraw
import cairosvg, io, json, zipfile
D=Path(__file__).parent
head='''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><defs><linearGradient id="red" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f1835"/><stop offset="0.56" stop-color="#a7263f"/><stop offset="1" stop-color="#b32e45"/></linearGradient><linearGradient id="rose" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#df6873"/><stop offset="1" stop-color="#e5737d"/></linearGradient><clipPath id="disc"><ellipse cx="256" cy="256" rx="216" ry="243"/></clipPath></defs>'''
base='''<g clip-path="url(#disc)"><ellipse cx="256" cy="256" rx="216" ry="243" fill="url(#red)"/><path d="M 27,390 C 95,306 158,297 203,350 C 229,383 241,395 256,395 C 271,395 283,383 309,350 C 354,297 417,306 485,390 L 512,512 H 0 Z" fill="url(#rose)"/><ellipse cx="256" cy="256" rx="213" ry="240" fill="none" stroke="#50101e" stroke-width="6"/></g>'''
pupil='''<path d="M256 148 C286 148 304 183 304 225 C304 278 284 335 256 364 C228 335 208 278 208 225 C208 183 226 148 256 148Z" fill="#fffdfd"/>'''
for key,content in [('iris-base',base),('pupil',pupil),('iris',base+pupil)]:
 svg=head+content+'</svg>';(D/(key+'.svg')).write_text(svg)
 im=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=2048,output_height=2048))).convert('RGBA').resize((512,512),Image.Resampling.BOX)
 im.save(D/(key+'.png'))
 print(key,im.size,im.getchannel('A').getbbox())
# full asset exactly composited from base and pupil to match renderer
Image.alpha_composite(Image.open(D/'iris-base.png'),Image.open(D/'pupil.png')).save(D/'iris.png')
(D/'spec.json').write_text(json.dumps({'canvas':[512,512],'iris_nominal_bounds':[40,13,472,499],'iris_nominal_size':[432,486],'pivot':[256,256],'screen_anchor':[500,793],'screen_iris_width':306,'source':'user-provided red-eye reference','method':'SVG procedural; hidden upper iris reconstructed; pupil independent'},indent=2))
with zipfile.ZipFile('/mnt/data/BA-red-iris-test.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in D.iterdir():z.write(f,f.name)
# preview on neutral background, comparison with source crop
preview=Image.new('RGB',(1100,610),'#e9e9e9'); d=ImageDraw.Draw(preview);d.text((20,12),'REFERENCE (visible part)',fill='#333333');d.text((575,12),'PROCEDURAL IRIS / 512 x 512',fill='#333333')
ref=Image.open('/mnt/data/red-eye-ref.png').convert('RGB');ref.thumbnail((530,530));preview.paste(ref,(10,105));a=Image.open(D/'iris.png');preview.paste(a,(565,48),a);preview.save('/mnt/data/BA-red-iris-preview.png')
