from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np, cairosvg, io, cv2
O=Path(__file__).parent
P={
17: dict(role='WhiteRedRing',opening='M 219 203 C 258 198 313 195 351 195 C 420 194 508 206 566 222 C 595 230 610 239 626 247 C 674 274 728 318 765 354 C 747 397 706 422 654 438 C 601 450 527 450 454 444 C 398 440 348 429 303 407 C 288 400 304 390 304 386 C 296 378 282 389 274 394 C 263 383 253 371 246 358 C 259 356 279 357 279 352 C 279 343 255 345 242 350 C 237 341 231 330 227 321 C 239 326 252 328 262 328 C 243 299 228 252 219 203 Z',shadow='M 219 203 C 258 198 313 195 351 195 C 420 194 508 206 566 222 C 595 230 610 239 626 247 C 674 274 728 318 765 354 C 718 323 674 298 624 284 C 538 259 443 247 351 224 C 301 223 262 227 228 235 Z',white=[254,254,254],shade=[194,189,207],alpha=.46),
18: dict(role='WhiteHairRedEyeFlower',opening='M 160 186 C 219 189 283 195 335 201 C 408 208 465 219 519 238 C 552 249 583 264 610 278 C 655 305 702 341 740 365 C 710 398 680 419 647 437 C 612 441 575 444 540 445 C 507 446 467 446 442 443 C 394 440 352 425 319 402 C 287 380 257 352 231 314 C 202 273 175 229 160 186 Z',shadow='M 160 186 C 219 189 283 195 335 201 C 408 208 465 219 519 238 C 552 249 583 264 610 278 C 655 305 702 341 740 365 C 687 365 648 351 609 329 C 526 294 428 270 335 283 C 278 285 238 296 215 312 C 190 269 170 215 160 186 Z',white=[252,252,252],shade=[191,187,225],alpha=.37),
19: dict(role='PinkRedEye',opening='M 206 255 C 252 232 314 207 364 195 C 402 185 445 174 494 174 C 537 175 576 181 594 190 C 609 198 624 206 636 214 C 640 273 637 344 615 394 C 604 415 592 428 573 436 C 534 433 506 438 481 445 C 459 449 438 454 420 461 C 413 465 407 472 400 476 C 353 459 312 431 283 400 C 250 356 224 302 206 255 Z',shadow='M 206 255 C 252 232 314 207 364 195 C 402 185 445 174 494 174 C 537 175 576 181 594 190 C 609 198 624 206 636 214 L 636 249 C 596 242 562 244 519 249 C 461 255 396 263 335 273 C 290 282 252 297 230 310 C 222 292 212 270 206 255 Z',white=[252,252,252],shade=[182,178,220],alpha=.48),
}
def svgmask(path,w,h):
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 630" preserveAspectRatio="none"><path d="{path}" fill="white"/></svg>'
 im=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=w*3,output_height=h*3))).convert('RGBA').getchannel('A')
 return np.asarray(im.resize((w,h),Image.Resampling.LANCZOS),dtype=np.float32)/255

def masks(p,w,h):
 a=svgmask(p['opening'],w,h); s=np.minimum(svgmask(p['shadow'],w,h),a)*p['alpha']; return a,s

def preview(idx):
 p=P[idx]; im=Image.open(O/f'{idx}-ref.png').convert('RGB'); a,s=masks(p,960,630); ar=np.array(im); edge=cv2.morphologyEx((a>.5).astype('uint8'),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0; ar[edge]=[10,255,35]; Image.fromarray(ar).save(O/f'{idx}-path.png')
 clean=np.array(im)*(1-a[...,None])+np.array(p['white'])*a[...,None]; result=np.round(clean*(1-s[...,None])+np.array(p['shade'])*s[...,None]).astype('uint8');Image.fromarray(result).save(O/f'{idx}-test.png')
if __name__=='__main__':
 import sys
 for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else P): preview(i)
