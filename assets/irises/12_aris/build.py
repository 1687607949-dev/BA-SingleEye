from pathlib import Path
from PIL import Image
import cairosvg, math, io, json
P=Path(__file__).resolve().parent
# coordinates are in a fixed 512x512 plate; iris silhouette matches the approved 432x486 template.
def pt(rx,ry,a):
 a=math.radians(a);return (256+rx*math.cos(a),256+ry*math.sin(a))
def arc(rx,ry,a,b):
 x,y=pt(rx,ry,a);u,v=pt(rx,ry,b);return f'M{x:.3f} {y:.3f} A{rx} {ry} 0 {int(abs(b-a)>180)} {int(b>a)} {u:.3f} {v:.3f}'
def svg(body):return f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">{body}</svg>'
defs='''<defs>
<clipPath id="disc"><ellipse cx="256" cy="256" rx="216" ry="243"/></clipPath>
<linearGradient id="blue" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#102b73"/><stop offset=".22" stop-color="#164399"/><stop offset=".49" stop-color="#087bc9"/><stop offset=".74" stop-color="#1ebce8"/><stop offset="1" stop-color="#56e2f2"/></linearGradient>
<linearGradient id="inner" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#123c8b"/><stop offset=".48" stop-color="#127cd0"/><stop offset="1" stop-color="#35d2ed"/></linearGradient>
<linearGradient id="light" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#31b6f1" stop-opacity=".22"/><stop offset=".35" stop-color="#7eeaff" stop-opacity=".86"/><stop offset=".75" stop-color="#a7ffff"/><stop offset="1" stop-color="#baffff"/></linearGradient>
<linearGradient id="bottom" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#66f1f5" stop-opacity=".72"/><stop offset="1" stop-color="#68f5fa" stop-opacity=".95"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#151f50"/><stop offset=".55" stop-color="#0b3686"/><stop offset="1" stop-color="#1671b6"/></linearGradient>
</defs>'''
# Broad outer ring with a deliberate break at upper-right; inner ring is open at upper-right.
outer=arc(161,183,235,-45) # decreasing angle, through left and bottom, then right
inner=arc(101,117,239,24) # through left and bottom
# inner arc ends at bottom-right, connected to a clean radial trace
base=f'''{defs}<g clip-path="url(#disc)">
<ellipse cx="256" cy="256" rx="216" ry="243" fill="url(#blue)"/>
<ellipse cx="256" cy="253" rx="191" ry="215" fill="url(#inner)" opacity=".56"/>
<ellipse cx="256" cy="418" rx="158" ry="105" fill="url(#bottom)"/>
<path d="{outer}" fill="none" stroke="url(#light)" stroke-width="19" stroke-linecap="round"/>
<path d="{inner}" fill="none" stroke="url(#light)" stroke-width="22" stroke-linecap="round"/>
<path d="M348 304 Q384 319 407 343" fill="none" stroke="#abfaff" stroke-width="18" stroke-linecap="round"/>
<circle cx="338" cy="215" r="13" fill="#b6faff"/>
<path d="M350 264 H357" stroke="#b6faff" stroke-width="18" stroke-linecap="round"/>
<path d="M393 241 H412" stroke="#a0f4ff" stroke-width="14" stroke-linecap="round"/>
<ellipse cx="136" cy="108" rx="67" ry="32" transform="rotate(-27 136 108)" fill="#f8ffff"/>
<circle cx="101" cy="413" r="5" fill="#e0ffff" opacity=".88"/>
<circle cx="421" cy="399" r="5" fill="#e5ffff" opacity=".86"/>
<ellipse cx="256" cy="256" rx="212.5" ry="239.5" fill="none" stroke="url(#rim)" stroke-width="7"/>
</g>'''
pupil='<ellipse cx="256" cy="256" rx="26" ry="36" fill="#d3ffff"/>'
for name,body in [('iris-base',base),('pupil',pupil),('iris',base+pupil)]:
 s=svg(body);(P/(name+'.svg')).write_text(s)
 im=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode(),output_width=2048,output_height=2048))).convert('RGBA').resize((512,512),Image.Resampling.LANCZOS)
 im.save(P/(name+'.png'))
# Exact full plate composition for renderer consistency.
a=Image.open(P/'iris-base.png');b=Image.open(P/'pupil.png');Image.alpha_composite(a,b).save(P/'iris.png')
(P/'spec.json').write_text(json.dumps({'character':'Arisu','canvas':[512,512],'iris_center':[256,256],'iris_width':432,'iris_height':486,'screen_anchor':[500,793],'screen_iris_width':306,'pupil_independent':True,'method':'SVG paths, gradients; 4x supersampled','note':'Occluded upper portion reconstructed by design; ring traces remain static, only center oval animates.'},indent=2))
