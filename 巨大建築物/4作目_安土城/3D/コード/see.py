import cv2,os,sys,numpy as np
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import OpenEXR
def rd(p):
    c=OpenEXR.File(p).channels();k=[x for x in c if x in('RGB','RGBA')][0] if any(x in('RGB','RGBA') for x in c) else None
    return c[k].pixels.astype(np.float32) if k else np.dstack([c[x].pixels for x in 'RGBA']).astype(np.float32)
if __name__=='__main__':
    p=sys.argv[1];I=[rd(f'{p}_{k}.exr')[...,:3] for k in('moon','f0','f1','f2','f3','f4','win')]
    I.append(I[0]*2+sum(I[1:])*1.);t=lambda x:(np.clip(1-np.exp(-x*1.2),0,1)**(1/2.2)*255).astype(np.uint8)
    J=[t(x) for x in I];cv2.imwrite(p+'_sheet.png',np.vstack([np.hstack(J[:2]+J[2:3]),np.hstack(J[3:6]),np.hstack([J[6],J[7],J[7]*0])])[...,::-1])
