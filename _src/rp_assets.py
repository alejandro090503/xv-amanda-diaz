import glob,os,sys
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
D=r'C:\Users\aleja\Downloads'
fs=sorted([f for f in glob.glob(D+'/*') if f.lower().endswith(('.png','.jpg','.jpeg','.webp'))],key=os.path.getmtime,reverse=True)[:20]
# orden: 1..20 como en la hoja
OUT='assets/rp/'
names={}
def cut_global(im,satmax=0.09,hole=0):
    a=np.asarray(im.convert('RGB')).astype(np.float32)
    mx=a.max(2);mn=a.min(2);sat=(mx-mn)/(mx+1e-3)
    chk=((sat<satmax)&(mx>14))|(mx<10)
    obj=~chk
    obj=ndi.binary_opening(obj,iterations=1)
    if hole:
        lb,nn=ndi.label(~obj);sz2=ndi.sum(~obj,lb,range(1,nn+1));small=np.isin(lb,[i+1 for i,v in enumerate(sz2) if v<hole]);obj=obj|small
    lab,n=ndi.label(obj);sz=ndi.sum(obj,lab,range(1,n+1))
    keep=np.isin(lab,[i+1 for i,v in enumerate(sz) if v>60])
    al=Image.fromarray((keep*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)).filter(ImageFilter.MinFilter(3))
    out=im.convert('RGBA');out.putalpha(al);bb=out.getbbox();return out.crop(bb)
def cut(im):
    a=np.asarray(im.convert('RGB')).astype(np.float32)
    mx=a.max(2);mn=a.min(2);sat=(mx-mn)/(mx+1e-3)
    cand=(sat<0.07)&(mx>95)           # gris/blanco del tablero
    lab,n=ndi.label(cand)
    edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    bg=np.isin(lab,list(edge))
    # suavizar borde
    alpha=(~bg).astype(np.float32)
    alpha=ndi.binary_opening(alpha>0.5,iterations=1).astype(np.float32)
    alpha=ndi.binary_fill_holes(alpha>0.5)  # no perforar el interior
    al=Image.fromarray((alpha*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    # erosion de 1px para quitar halo gris
    al=al.filter(ImageFilter.MinFilter(3))
    out=im.convert('RGBA');out.putalpha(al)
    bb=out.getbbox();return out.crop(bb) if bb else out
tag={11:'barca',12:'tiara',13:'sarten',14:'ramo-b',15:'ramo-a',16:'separador',17:'esquina',20:'torre'}
for k,n in tag.items():
    im=Image.open(fs[k-1]);o=(cut_global(im,0.28) if k==20 else cut_global(im,0.09,6000) if k in (11,17) else cut(im));o.save(OUT+n+'.png');print(n,o.size)
for k,n in {18:'linternas',19:'princesa'}.items():
    o=Image.open(fs[k-1]).convert('RGBA');bb=o.getbbox();o=o.crop(bb);o.save(OUT+n+'.png');print(n,o.size)
