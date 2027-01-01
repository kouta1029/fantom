import sys; from PIL import Image
o=sys.argv[1]; c=int(sys.argv[2]); w=int(sys.argv[3]); fs=sys.argv[4:]; h=w*9//16; r=-(-len(fs)//c); s=Image.new('RGB',(c*w,r*h))
for i,f in enumerate(fs): s.paste(Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS),((i%c)*w,i//c*h))
s.save(o,quality=90)
