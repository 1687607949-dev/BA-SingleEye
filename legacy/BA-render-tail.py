import sys
sys.path.insert(0,'/mnt/data')
from importlib import import_module
r=import_module('BA-final-render')
import subprocess
D=r.D
cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1440','-r','60','-i','-','-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',str(D/'BA-final-part2.mp4')]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE); outro=r.irisload(r.order[-1])[2];prev=None
for f in range(713,808):
 if f>=r.cuts[-1]:fr=r.terminal(f,False,outro)
 else:
  n,s=next((n,s) for n,s in enumerate(r.shots) if s['start']<=f<s['end'])
  if prev!=n:a=r.load(s['id']);prev=n;print(f,s['id'],flush=True)
  fr=r.render(a,s['id'],f-s['start'],s['end']-s['start'],n)
 p.stdin.write(fr.tobytes())
p.stdin.close();assert p.wait()==0
