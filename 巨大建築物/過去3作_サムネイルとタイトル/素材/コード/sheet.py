import sys; from PIL import Image
o,n,w,*f=sys.argv[1:]; n=int(n); w=int(w); h=w*9//16; S=Image.new('RGB',(n*w,-(-len(f)//n)*h))
for i,k in enumerate(f): m=Image.open(k).convert('RGBA').resize((w,h),Image.LANCZOS); S.paste(m,(i%n*w,i//n*h),m)
S.save(o,quality=92)
