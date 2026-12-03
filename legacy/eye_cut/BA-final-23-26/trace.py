from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np, cairosvg, io, cv2, json
O=Path(__file__).resolve().parent
P={
23:dict(role='GreenElfCap',opening='M 150 318 C 197 305 246 295 293 285 C 403 268 520 250 626 235 L 657 230 C 659 294 648 360 629 431 C 616 447 603 458 589 466 C 542 493 480 514 422 517 C 370 518 329 512 307 507 C 285 503 266 493 250 486 L 285 475 C 235 475 196 451 168 430 C 151 397 138 359 150 318 Z',wipe='M 293 285 C 403 268 520 250 626 235 C 631 292 615 341 601 376 C 581 429 544 469 487 478 C 423 491 362 457 325 405 C 311 384 295 346 291 312 C 290 300 291 290 293 285 Z',shadow='M 150 318 C 197 305 246 295 293 285 C 403 268 520 250 626 235 L 657 230 L 656 276 C 592 255 542 265 481 276 C 373 296 241 309 146 341 Z',white=[251,251,251],shade=[199,193,218],alpha=.78),
24:dict(role='LavenderRose',opening='M 185 189 C 234 174 288 169 339 170 C 435 174 548 193 650 222 C 689 236 714 249 740 278 C 734 329 722 385 699 432 C 684 458 674 465 653 467 C 631 469 611 467 596 462 C 533 457 455 450 394 442 C 357 440 332 439 309 431 C 283 415 269 388 254 354 C 230 304 205 239 185 189 Z',wipe='M 339 170 C 435 174 548 193 650 222 C 661 260 649 321 633 375 C 623 409 609 440 597 462 C 533 457 455 450 394 442 L 382 441 C 358 398 341 338 336 281 C 332 234 332 195 339 170 Z',shadow='M 185 189 C 234 174 288 169 339 170 C 435 174 548 193 650 222 C 689 236 714 249 740 278 L 734 329 C 657 285 568 258 475 240 C 369 221 279 227 203 230 Z',white=[251,251,251],shade=[204,205,235],alpha=.68),
25:dict(role='UmbrellaGirl',opening='M 314 218 L 357 215 L 331 237 C 361 226 387 220 408 217 C 455 211 544 225 623 246 C 666 257 700 275 722 291 C 734 301 740 313 746 324 C 732 348 718 364 700 376 C 671 373 647 371 620 369 C 552 365 489 363 432 357 C 397 352 366 338 346 318 C 328 299 317 272 314 249 Z',wipe='M 408 217 C 467 213 552 227 634 249 C 645 282 641 328 627 370 C 557 365 490 363 432 357 C 420 356 406 353 397 350 C 381 310 386 259 408 217 Z',shadow='M 314 218 L 357 215 L 331 237 C 361 226 387 220 408 217 C 455 211 544 225 623 246 C 666 257 700 275 722 291 L 746 324 C 707 299 663 285 616 274 C 520 253 421 256 315 258 Z',white=[171,174,218],shade=[94,104,162],alpha=.40),
26:dict(role='RedEyeBlackHair',opening='M 207 378 C 249 342 297 310 342 290 C 410 262 488 251 562 247 C 617 245 675 246 727 250 C 704 305 676 350 641 386 C 631 387 619 386 609 391 C 551 399 478 405 408 411 C 350 418 292 426 254 430 C 226 430 210 412 207 378 Z',wipe='M 342 290 C 410 262 488 251 562 247 C 579 246 593 246 605 247 C 636 280 638 347 609 391 C 551 399 478 405 408 411 L 360 417 C 334 390 325 353 330 326 C 332 313 336 300 342 290 Z',shadow='M 207 378 C 249 342 297 310 342 290 C 410 262 488 251 562 247 C 617 245 675 246 727 250 C 720 265 714 279 707 292 C 646 282 589 284 526 290 C 416 302 307 336 219 377 Z',white=[251,251,251],shade=[171,174,207],alpha=.75)
}
def mask(path,w,h):
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="630" viewBox="0 0 960 630" preserveAspectRatio="none"><path d="{path}" fill="white"/></svg>'
 im=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=w*3,output_height=h*3))).convert('RGBA').getchannel('A')
 return np.array(im.resize((w,h),Image.Resampling.BOX),dtype=np.float32)/255

def layers(ref,p):
 w,h=ref.size; a=mask(p['opening'],w,h); wi=np.minimum(mask(p['wipe'],w,h),a); sh=np.minimum(mask(p['shadow'],w,h),a)*p['alpha']; orig=np.asarray(ref,dtype=np.float32)
 # remove all eye-area shading from clean; it will be restored via separate overlay
 base=np.broadcast_to(np.array(p['white'],dtype=np.float32),orig.shape)
 clean=Image.fromarray(np.rint(orig*(1-a[...,None])+base*a[...,None]).astype('uint8'))
 rgba=np.zeros((h,w,4),dtype='uint8');rgba[:,:,:3]=p['shade'];rgba[:,:,3]=np.rint(sh*255).astype('uint8')
 shadow=Image.fromarray(rgba); blank=Image.alpha_composite(clean.convert('RGBA'),shadow).convert('RGB')
 return a,wi,clean,shadow,blank

def trace(idx):
 p=P[idx];ref=Image.open(O/f'{idx}-ref.png').convert('RGB'); a,wi,clean,shadow,blank=layers(ref,p)
 ar=np.array(ref)
 for m,col in [(wi,[0,180,255]),(a,[0,255,0])]:
  edge=cv2.morphologyEx((m>.5).astype('uint8'),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0;ar[edge]=col
 Image.fromarray(ar).save(O/f'{idx}-path.png');blank.save(O/f'{idx}-test.png')
if __name__=='__main__':
 import sys
 for idx in map(int,sys.argv[1:]):trace(idx)
