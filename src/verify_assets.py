from pathlib import Path
import json
from PIL import Image
R=Path(__file__).resolve().parents[1]
cast=json.loads((R/'config/cast.json').read_text())
assert len(cast)==26 and len({x['id'] for x in cast})==26
for c in cast:
    d=R/'assets/characters'/c['character_folder']; p=json.loads((R/'config'/f"character-{c['id']:02d}.json").read_text())
    x,y,r,b=p['roi_box']; size=(r-x,b-y)
    for name,sz,mode in [('clean.png',(5016,5016),'RGB'),('aperture.png',size,'L'),('wipe.png',size,'L'),('shadow.png',size,'RGBA')]:
        with Image.open(d/name) as im:
            assert im.size==sz and im.mode==mode,(d,name,im.size,im.mode)
            im.verify()
    for name in ['iris-base.png','pupil.png','iris.png']:
        with Image.open(R/'assets/irises'/c['iris_folder']/name) as im:
            assert im.size==(512,512) and im.mode=='RGBA';im.verify()
    print(c['id'],c['name'],'OK')
t=json.loads((R/'config/timeline.json').read_text()); s=t['shots'];assert len(s)==30 and s[0]['start']==106 and s[-1]['end']==772 and all(a['end']==b['start'] for a,b in zip(s,s[1:])); assert set(x['id'] for x in s)=={x['id'] for x in cast}
print('26 characters and 30 shots validated.')
