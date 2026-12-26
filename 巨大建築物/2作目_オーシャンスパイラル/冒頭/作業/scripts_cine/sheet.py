import sys,glob,os
from PIL import Image,ImageDraw
d,o,c=sys.argv[1],sys.argv[2],int(sys.argv[3]);F=sorted(glob.glob(d+'/[0-9]*.jpg'));w,h=(640,360);S=Image.new('RGB',(w*c,h*((len(F)+c-1)//c)))
for i,f in enumerate(F):
    m=Image.open(f).resize((w,h),Image.LANCZOS);n=int(os.path.basename(f)[:4]);ImageDraw.Draw(m).text((5,5),f'{n} {n/24:.1f}s',fill=(255,90,90));S.paste(m,(w*(i%c),h*(i//c)))
S.save(o,quality=88)
