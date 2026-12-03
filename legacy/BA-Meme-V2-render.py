from pathlib import Path
import runpy, subprocess, sys, gc
import cv2
D=Path('/mnt/data')
R=runpy.run_path(str(D/'BA-shadow-v2.py'))
r=R['R'];r['labels'].update({4:'Hifumi',5:'Ui',7:'Kikyou',8:'Hina'})
cv2.setNumThreads(1)
start,end=map(int,sys.argv[1:3]);out=D/f'BA-v2-seg-{start:03d}.mp4'
cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1440','-r','60','-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',str(out)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
intro=r['irisload'](r['order'][0])[2];outro=r['irisload'](r['order'][-1])[2];prev=None;a=None
try:
 for f in range(start,end):
  if f<r['cuts'][0]:fr=r['terminal'](f,True,intro)
  elif f>=r['cuts'][-1]:fr=r['terminal'](f,False,outro)
  else:
   n,s=next((n,s) for n,s in enumerate(r['shots']) if s['start']<=f<s['end'])
   if prev!=n:
    a=None;gc.collect();a=r['load'](s['id']);a['sh']=R['new_shadow'](a);prev=n;print('shot',f,s['id'],a['name'],flush=True)
   fr=r['render'](a,s['id'],f-s['start'],s['end']-s['start'],n)
  p.stdin.write(fr.tobytes())
  if f%50==0:print('frame',f,flush=True)
 p.stdin.close();assert p.wait()==0
except BaseException:
 p.kill();raise
print('DONE',start,end,flush=True)
