import glob,os,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
fs=sorted([f for f in glob.glob(r'C:\Users\aleja\Downloads/*') if f.lower().endswith(('.png','.jpg','.jpeg','.webp'))],key=os.path.getmtime,reverse=True)[:20]
names={1:'portada',2:'barca-atardecer',3:'ventana',4:'muralla',5:'seda',6:'linternas',7:'castillo',8:'flores',9:'sol',10:'nubes'}
for k,n in names.items():
    im=Image.open(fs[k-1]).convert('RGB')
    big=im.resize((640,1147),Image.LANCZOS);big.save('assets/bg/%s.webp'%n,quality=82,method=6)
    sm=im.resize((384,688),Image.LANCZOS);a=np.asarray(sm).astype(np.float32)/255
    lum=a@np.array([.3,.59,.11]);gold=np.clip(((a[...,0]+a[...,1])/2-a[...,2])-.07,0,1)*3;warm=np.clip(gold,0,1)
    loc=ndi.gaussian_filter(lum,9)
    top=np.clip(lum-loc,0,1)                      # puntos de luz
    m1=np.clip((top-.03)*8,0,1)*np.clip(warm*2,0,1)
    glow=np.clip((ndi.gaussian_filter(lum,3)-0.62)*4,0,1)*warm   # zonas muy claras calidas
    for tag,m,blur in (('a',m1,1.2),('b',glow,6)):
        m=ndi.gaussian_filter(m,blur);m=np.clip(m*1.6,0,1)
        col=np.clip(a*1.25+.12*np.array([1,.8,.55]),0,1)
        rgba=np.dstack([col,m]);Image.fromarray((rgba*255).astype(np.uint8),'RGBA').save('assets/bg/%s-%s.webp'%(n,tag),quality=85,method=6)
        print(n,tag,round(float(m.mean()),4))
