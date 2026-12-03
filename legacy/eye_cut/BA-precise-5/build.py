from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,cv2,zipfile,io,json,cairosvg
D=Path('/mnt/data'); O=D/'BA-precise-5'; z=zipfile.ZipFile(D/'高清化图像_4x.zip'); meta=json.loads(zipfile.ZipFile(D/'BA-HD-camera-audit.zip').read('files.json'))
# Coordinates manually traced against the 960x630 inspection views, not inferred from generic ellipses.
P={
4: dict(role='CH0058', opening='M 213 409 C 202 356 223 282 261 226 C 311 153 391 122 466 124 C 553 125 611 175 638 256 C 650 290 651 321 647 345 C 649 355 646 367 643 374 C 635 410 620 426 584 440 C 529 464 474 489 414 505 C 369 516 319 516 275 505 C 239 486 216 451 213 409 Z', shadow='M 213 409 C 202 356 223 282 261 226 C 311 153 391 122 466 124 C 553 125 611 175 638 256 C 641 266 644 278 646 290 C 606 222 549 169 465 161 C 385 155 307 195 266 260 C 235 308 220 357 213 409 Z', white=[253,253,253],shade=[162,143,166],alpha=.13),
5: dict(role='CH0204', opening='M 110 275 L 175 263 C 210 282 245 294 280 300 L 263 251 L 253 250 L 286 243 L 353 227 L 401 216 C 434 206 473 193 495 204 L 538 215 L 521 195 C 548 201 559 210 568 214 C 600 246 617 294 618 348 C 622 396 620 445 611 470 C 539 509 457 542 405 541 C 347 539 284 502 237 463 C 190 424 148 372 120 321 L 177 330 C 150 313 128 291 110 275 Z',shadow='M 110 275 L 175 263 C 210 282 245 294 280 300 L 263 251 L 253 250 L 286 243 L 353 227 L 401 216 C 434 206 473 193 495 204 L 538 215 L 521 195 C 548 201 559 210 568 214 C 579 226 587 240 594 254 C 501 262 415 283 341 307 C 267 333 208 351 151 365 L 120 321 L 177 330 C 150 313 128 291 110 275 Z',white=[253,253,253],shade=[145,140,173],alpha=.45),
6: dict(role='Hanako', opening='M 281 278 C 312 271 345 266 382 266 C 395 264 406 263 419 264 C 488 260 552 269 613 291 C 636 297 657 304 676 308 C 706 320 734 335 761 351 C 747 374 716 391 681 400 C 675 392 665 389 654 392 C 634 387 623 385 608 383 C 556 371 507 366 461 356 C 434 351 407 346 383 345 C 348 342 315 312 281 278 Z', shadow='M 281 278 C 312 271 345 266 382 266 C 395 264 406 263 419 264 C 488 260 552 269 613 291 C 636 297 657 304 676 308 C 706 320 734 335 761 351 C 717 337 663 332 609 316 C 538 296 466 290 397 288 C 350 286 314 286 281 278 Z',white=[253,253,253],shade=[167,145,179],alpha=.16),
7: dict(role='CH0225', opening='M 248 261 C 291 258 333 256 370 255 C 419 249 471 255 522 265 C 566 274 610 287 642 306 C 671 321 704 336 737 355 C 714 382 683 405 645 426 L 622 411 C 600 403 579 395 555 390 C 536 381 522 378 505 371 C 479 361 455 355 432 352 C 410 347 386 341 365 334 C 349 329 337 321 323 315 C 296 300 268 281 248 261 Z',shadow='M 248 261 C 291 258 333 256 370 255 C 419 249 471 255 522 265 C 566 274 610 287 642 306 C 671 321 704 336 737 355 C 696 343 658 329 627 322 C 570 306 523 297 471 291 C 405 281 350 282 298 289 Z',white=[253,253,253],shade=[159,148,174],alpha=.18),
8: dict(role='CH0230', opening='M 267 230 C 293 241 330 243 372 245 C 438 248 518 250 576 254 C 607 257 628 263 650 275 C 675 290 698 307 720 331 C 720 360 714 386 694 401 C 672 411 639 416 608 418 C 552 423 488 425 439 421 C 407 421 385 411 365 391 C 330 365 311 344 298 317 C 284 290 275 261 267 230 Z',shadow='M 267 230 C 293 241 330 243 372 245 C 438 248 518 250 576 254 C 607 257 628 263 650 275 C 675 290 698 307 720 331 C 663 313 605 304 552 299 C 455 289 363 280 276 272 Z',white=[254,253,253],shade=[151,139,208],alpha=.49),
}
cv2.setNumThreads(2)
def mask(path,w,h):
 s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 960 630" preserveAspectRatio="none"><path d="{path}" fill="white"/></svg>'
 return np.asarray(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode(),output_width=w*2,output_height=h*2))).convert('RGBA').getchannel('A').resize((w,h),Image.Resampling.LANCZOS),dtype=np.float32)/255
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25)
for idx,p in P.items():
 m=meta[idx-1]; x,y=m['anchor']; w0=m['estimated_iris_width']; box=(round((x-w0*1.6)*4),round((y-w0*1.05)*4),round((x+w0*1.6)*4),round((y+w0*1.05)*4)); src=Image.open(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith('/'+m['name']))))).convert('RGB'); patch=np.asarray(src.crop(box)); h,w=patch.shape[:2]; ap=mask(p['opening'],w,h); wi=ap.copy(); sh=np.minimum(mask(p['shadow'],w,h),ap); sha=sh*p['alpha']; col=np.array(p['shade'],np.float32); white=np.array(p['white'],np.float32); a=sha[...,None]; orig=patch.astype(np.float32)
 # Keep existing sclera outside the old iris. Separate reconstructed shadow without double-baking it.
 xx=np.linspace(0,960,w)[None,:,None]; base=white if idx!=2 else white+np.clip((xx-315)/285,0,1)*np.array([17,20,22]); clean=np.rint(orig*(1-wi[...,None])+base*wi[...,None]).astype(np.uint8)
 if idx==6:
  g=orig[:,:,1]; r=orig[:,:,0]; b=orig[:,:,2]; near=cv2.dilate((ap>.5).astype(np.uint8),np.ones((7,7),np.uint8))>0
  extra=near & (g>r+8) & (g>b+8)
  if extra.any():
   ap[extra]=1; wi[extra]=1; sha[extra]=p['alpha']; clean[extra]=np.rint(white).astype(np.uint8)
 if idx==4:
  glint=mask('M 642 339 C 657 342 665 348 663 362 C 661 373 651 378 640 376 L 636 347 Z',w,h)*(1-ap)
  skin=orig[:,round(675*w/960):round(695*w/960),:].mean(axis=1)[:,None,:]
  clean=np.rint(clean*(1-glint[...,None])+skin*glint[...,None]).astype(np.uint8)
 shalpha=np.rint(sha*255).astype(np.uint8); sh_rgba=np.zeros((h,w,4),np.uint8); sh_rgba[:,:,:3]=col; sh_rgba[:,:,3]=shalpha; clean_img=Image.fromarray(clean); blank=Image.alpha_composite(clean_img.convert('RGBA'),Image.fromarray(sh_rgba)).convert('RGB'); blank_arr=np.array(blank); # outside touched region exactly original where shadow alpha=0
 folder=O/f'{idx:02}-{p["role"]}';folder.mkdir(exist_ok=True); full=src.copy(); full.paste(clean_img,box[:2]);full.save(folder/'clean.png',compress_level=1)
 # store compact aligned local masks; placement declares exact source offset, no resolution loss.
 Image.fromarray(np.rint(ap*255).astype(np.uint8)).save(folder/'aperture.png');Image.fromarray(sh_rgba).save(folder/'shadow.png');Image.fromarray(np.rint(wi*255).astype(np.uint8)).save(folder/'wipe.png');blank.save(folder/'blank-detail.png');
 fblank=src.copy();fblank.paste(blank,box[:2]); fblank.thumbnail((1254,1254)); fblank.save(folder/'blank-overview.png')
 (folder/'placement.json').write_text(json.dumps(dict(source_filename=m['name'],source_size=list(src.size),roi_box=box,mask_coordinate_space='native ROI; paste at roi_box[0:2] on 5016 square',source_anchor=[x*4,y*4],zoom=m['zoom']/4,screen_anchor=[500,793],iris_width=306,fixed_iris=True,viewbox=[960,630],**p),ensure_ascii=False,indent=2))
 # two native-size matched previews, not rescaled independently
 before=Image.fromarray(patch).resize((960,630),Image.Resampling.LANCZOS); after=blank.resize((960,630),Image.Resampling.LANCZOS); out=Image.new('RGB',(1920,675),'#eee');d=ImageDraw.Draw(out);d.text((12,7),f'{idx:02} {p["role"]} | Original',font=font,fill='black');d.text((972,7),'Iris removed + eyelid shadow',font=font,fill='black');out.paste(before,(0,45));out.paste(after,(960,45));out.save(O/f'{idx:02}-compare.png'); print(idx,flush=True)
