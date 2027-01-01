s=open('fire10.py').read()
a=s.index("line((.30,.53)");b=s.index("\n",a)
s=s[:a]+"line((.27,.60),(.41,.44),8,1,zc);line((.56,.44),(.76,.52),9,1.1,zc);line((.35,.43),(.43,.33),6,1.7,zc);line((.54,.34),(.67,.43),7,2,zc);line((.43,.33),(.57,.31),8,2.6,zc);line((.44,.24),(.56,.22),5,3.4,zc)"+s[b:]
s=s.replace("(1.5 if Q is back else .55)","(2.6 if Q is back else .35)").replace("bl(C,45,8)*.10*sil","bl(C,45,8)*.035*sil").replace("gl*.10","gl*.055")
s=s.replace("a*fl*np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2)))","a*fl*np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2))*np.clip(.75+.55*NZ[(y0+f*7)%H:(y0+f*7)%H+1,x0:x1]+.45*np.roll(NZ2,-f*6,0)[y0:y1,x0:x1],0,1.3))")
s=s.replace("PRE=60;","PRE=60;NZ=fire.noise(10);NZ2=fire.noise(7);")
s=s.replace("np.roll(NZ2,-f*6,0)[y0:y1,x0:x1]","NF[y0:y1,x0:x1]").replace("    src=np.zeros","    NF=np.roll(NZ2,-f*6,0)\n    src=np.zeros",1)
open('fire10.py','w').write(s)
