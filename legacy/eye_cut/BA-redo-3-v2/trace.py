from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np, cairosvg, io, json
O=Path(__file__).parent
P={
9: dict(role='GrayCat',opening='M 250 245 C 250 222 256 209 269 201 C 295 184 336 176 374 175 C 460 174 560 201 635 253 C 679 285 704 318 726 352 C 717 370 715 387 702 399 C 681 419 653 416 624 415 C 549 408 471 397 391 386 C 354 380 321 369 297 357 C 274 342 261 317 255 291 C 251 275 250 260 250 245 Z',shadow='M 250 245 C 250 222 256 209 269 201 C 295 184 336 176 374 175 C 460 174 560 201 635 253 C 679 285 704 318 726 352 C 723 365 721 372 716 380 C 689 331 657 302 620 277 C 556 234 489 218 422 217 C 353 216 290 226 251 255 Z',white=[251,251,251],shade=[185,182,201],alpha=.40),
10: dict(role='RedSleepy',opening='M 282 246 C 311 245 343 242 365 242 C 420 240 478 242 535 250 C 577 255 606 263 634 269 C 682 282 730 298 772 315 C 780 320 783 327 782 335 C 769 360 751 378 729 385 C 712 391 690 393 673 389 C 654 383 636 382 621 382 C 580 383 535 381 500 380 C 455 379 410 378 365 371 C 351 369 346 372 343 369 C 324 348 307 317 295 283 Z',shadow='M 282 246 C 311 245 343 242 365 242 C 420 240 478 242 535 250 C 577 255 606 263 634 269 C 682 282 730 298 772 315 C 780 320 783 327 782 335 C 727 318 672 305 634 298 C 570 285 504 274 446 273 C 394 272 345 274 309 295 Z',white=[251,251,251],shade=[133,151,171],alpha=.49),
11: dict(role='Chiaki',opening='M 265 327 C 295 301 325 274 354 256 C 382 239 410 230 442 228 C 494 224 551 232 604 242 C 646 250 681 253 711 257 C 708 307 691 351 669 395 L 650 418 C 643 417 636 425 631 432 L 619 444 C 611 446 604 446 595 446 C 519 452 444 453 365 456 C 350 451 329 426 310 401 C 292 378 276 351 265 327 Z',shadow='M 265 327 C 295 301 325 274 354 256 C 382 239 410 230 442 228 C 494 224 551 232 604 242 C 646 250 681 253 711 257 C 709 266 708 278 706 290 C 657 276 609 267 561 262 C 479 254 421 257 363 278 C 326 291 294 308 265 327 Z',white=[251,251,251],shade=[202,170,202],alpha=.43),
}
def svgmask(path,w,h):
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 630" preserveAspectRatio="none"><path d="{path}" fill="white"/></svg>'
 im=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=w*3,output_height=h*3))).convert('RGBA').getchannel('A')
 return np.asarray(im.resize((w,h),Image.Resampling.LANCZOS),dtype=np.float32)/255
if __name__=='__main__':
 for idx,p in P.items():
  im=Image.open(O/f'{idx:02}-ref.png').convert('RGB');a=svgmask(p['opening'],960,630); s=svgmask(p['shadow'],960,630)*a
  import cv2
  edge=cv2.morphologyEx((a>.5).astype('uint8'),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0
  ar=np.array(im); ar[edge]=[10,255,35];Image.fromarray(ar).save(O/f'{idx:02}-path.png')
  clean=np.array(im)*(1-a[...,None])+np.array(p['white'])*a[...,None]; sh=s[...,None]*p['alpha']; result=np.round(clean*(1-sh)+np.array(p['shade'])*sh).astype('uint8');Image.fromarray(result).save(O/f'{idx:02}-test.png')
