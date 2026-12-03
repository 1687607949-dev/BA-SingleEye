"""Render existing SVG designs into a separate directory; never overwrite accepted PNGs."""
from pathlib import Path
import argparse,io
import cairosvg
from PIL import Image
r=Path(__file__).resolve().parents[1]; ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=r/'output/rebuilt-irises');args=ap.parse_args()
for p in sorted((r/'assets/irises').glob('*/*.svg')):
    out=args.output/p.parent.name/(p.stem+'.png');out.parent.mkdir(parents=True,exist_ok=True)
    im=Image.open(io.BytesIO(cairosvg.svg2png(url=str(p),output_width=2048,output_height=2048))).convert('RGBA')
    im.resize((512,512),Image.Resampling.LANCZOS).save(out)
    print(out)
