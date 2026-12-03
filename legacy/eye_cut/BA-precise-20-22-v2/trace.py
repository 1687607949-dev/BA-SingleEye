from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np, zipfile, io, json, cairosvg, cv2
D=Path('/mnt/data'); O=Path(__file__).resolve().parent
meta=json.loads(zipfile.ZipFile(D/'BA-HD-camera-audit.zip').read('files.json'))
P={
20: dict(role='PurpleHair', opening='M 165 286 C 202 240 257 200 320 180 C 365 163 409 157 448 158 C 498 158 541 168 579 188 C 634 214 675 252 694 278 C 699 311 696 352 680 387 C 657 418 630 436 600 446 C 557 465 496 480 447 492 C 414 499 372 497 337 485 C 269 463 196 383 165 286 Z', shadow='M 165 286 C 202 240 257 200 320 180 C 365 163 409 157 448 158 C 498 158 541 168 579 188 C 634 214 675 252 694 278 C 659 250 617 228 574 216 C 484 185 392 224 310 263 C 253 285 214 315 187 340 C 178 322 170 301 165 286 Z', white=[251,251,251], shade=[211,211,244], alpha=.56, hair='M 320 180 C 354 168 393 160 429 158 C 440 195 461 232 495 270 C 447 264 376 235 335 194 Z', haircolor=[103,103,158], hairalpha=.34, hairline='M 320 180 C 367 234 439 263 495 270'),
21: dict(role='Maki',opening='M 225 294 C 229 257 257 218 288 193 C 322 166 362 153 403 152 C 443 152 479 161 505 176 C 533 190 556 207 579 228 C 593 242 601 258 607 272 C 618 303 622 338 622 365 C 622 389 619 408 615 424 C 609 451 599 471 582 482 C 558 496 503 507 453 515 C 418 519 386 521 357 522 C 320 499 284 459 260 424 C 244 399 226 340 225 294 Z', shadow='M 225 294 C 229 257 257 218 288 193 C 322 166 362 153 403 152 C 443 152 479 161 505 176 C 533 190 556 207 579 228 C 589 242 594 256 599 270 C 558 231 522 209 484 197 C 432 176 379 174 330 195 C 280 215 247 251 225 294 Z',white=[251,251,251],shade=[213,213,224],alpha=.25),
22: dict(role='Hikari', opening='M 292 382 C 294 337 310 296 333 261 C 354 231 386 205 410 188 C 448 167 490 149 529 144 C 574 136 626 139 668 147 C 686 151 702 155 714 162 C 708 185 697 212 683 234 C 702 222 714 209 724 200 C 725 244 727 291 723 327 C 721 369 697 397 663 423 C 634 444 586 463 540 479 C 509 490 486 499 467 501 C 424 509 385 503 350 487 C 319 456 294 416 292 382 Z', shadow='M 292 382 C 294 337 310 296 333 261 C 354 231 386 205 410 188 C 448 167 490 149 529 144 C 574 136 626 139 668 147 C 686 151 702 155 714 162 C 711 172 708 180 703 187 C 650 174 599 181 555 195 C 479 211 395 252 338 320 C 317 344 302 365 292 382 Z',white=[251,251,251],shade=[190,190,224],alpha=.64, hair='M 410 188 C 428 179 444 170 456 163 C 429 196 404 225 377 248 C 390 229 401 208 410 188 Z',haircolor=[180,183,119],hairalpha=.48,hairline='M 410 188 C 400 213 391 230 377 248 C 406 225 434 194 456 163')
}

def mask(path,w,h,stroke=False):
 attr='fill="none" stroke="white" stroke-width="1.0"' if stroke else 'fill="white"'
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="630" viewBox="0 0 960 630" preserveAspectRatio="none"><path d="{path}" {attr}/></svg>'
 im=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=w*3,output_height=h*3))).convert('RGBA').getchannel('A')
 return np.array(im.resize((w,h),Image.Resampling.BOX),dtype=np.float32)/255

def layers(ref,p):
 w,h=ref.size; a=mask(p['opening'],w,h); sh=np.minimum(mask(p['shadow'],w,h),a)*p['alpha']; orig=np.asarray(ref,dtype=np.float32)
 # Full eye base is uniform, with reconstructed eyelid shadow separately composited.
 clean=np.rint(orig*(1-a[...,None])+np.array(p['white'])*a[...,None]).astype('uint8')
 # shadow and translucent hair in one foreground RGBA overlay
 rgba=np.zeros((h,w,4),dtype='uint8'); rgba[:,:,:3]=p['shade'];rgba[:,:,3]=np.rint(sh*255).astype('uint8')
 shadow=Image.fromarray(rgba)
 if 'hair' in p:
  for path,col,alpha,stroke in [(p['hair'],p['haircolor'],p['hairalpha'],False),(p['hairline'],[55,49,68],.48,True)]:
   hm=np.minimum(mask(path,w,h,stroke),a)*alpha
   rgba=np.zeros((h,w,4),dtype='uint8');rgba[:,:,:3]=col;rgba[:,:,3]=np.rint(hm*255).astype('uint8');shadow=Image.alpha_composite(shadow,Image.fromarray(rgba))
 clean=Image.fromarray(clean); blank=Image.alpha_composite(clean.convert('RGBA'),shadow).convert('RGB')
 return a,clean,shadow,blank

def trace():
 for idx,p in P.items():
  ref=Image.open(O/f'{idx}-ref.png').convert('RGB')
  a,clean,shadow,blank=layers(ref,p)
  ar=np.array(ref);edge=cv2.morphologyEx((a>.5).astype('uint8'),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0;ar[edge]=[0,255,0];Image.fromarray(ar).save(O/f'{idx}-path.png');blank.save(O/f'{idx}-test.png')
if __name__=='__main__': trace()
