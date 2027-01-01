"""1章の時間割り。(番号, 声の前, 声の長さ, 声の後)"""
FPS=24
LINES=[('1-1',1.7,5.269,1.2),('1-2',.6,6.080,1.0),('1-3',.8,5.301,2.2),('1-4',.6,5.525,1.6),('1-5',.8,6.09,1.673),('1-6',.8,5.58,1.169),('1-7',.6,3.723,2.2),('1-8',.6,4.885,3.4)]
CUT={}; f=0
for k,a,b,c in LINES: n=round((a+b+c)*FPS); CUT[k]=(f,f+n); f+=n
END=f; VO={k:CUT[k][0]/FPS+a for k,a,b,c in LINES}
SOIL=5.6   # 1-8 の中で、石畳を抜ける時刻
SPL=92   # 1-1 の中で、神楽殿から拝殿へ切りかわるコマ
STEP={'1-1':4,'1-2':4,'1-3':6,'1-5':6,'1-6':4,'1-7':6,'1-8':3}
def keys(cs=STEP):
    r=[]
    for k in cs: a,b=CUT[k]; r+=sorted(set(list(range(a,b,STEP[k]))+[b-1]+([SPL-1] if k=='1-1' else [])))
    return r
del a,b,c,f,k,n
if __name__=='__main__': print(END,END/FPS,CUT,len(keys()))
