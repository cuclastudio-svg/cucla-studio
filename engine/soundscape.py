import math,wave,array,argparse
def mix(src,dst,events):
    with wave.open(src,'rb') as f:
        if f.getsampwidth()!=2 or f.getnchannels()!=1: raise ValueError('Expected mono PCM16')
        rate=f.getframerate(); data=array.array('h',f.readframes(f.getnframes()))
    for i,v in enumerate(data):
        t=i/rate
        bed=120*(math.sin(2*math.pi*130.81*t)+.4*math.sin(2*math.pi*196*t))*min(1,t*2,(len(data)/rate-t)*2)
        fx=0
        for e in events:
            u=t-e
            if 0<=u<.35: fx+=1100*math.exp(-12*u)*math.sin(2*math.pi*(500*u+800*u*u))
        data[i]=int(max(-32768,min(32767,v*.94+bed+fx)))
    with wave.open(dst,'wb') as f:
        f.setparams((1,2,rate,0,'NONE','not compressed')); f.writeframes(data.tobytes())
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('dst'); p.add_argument('--event',type=float,action='append',default=[]); a=p.parse_args(); mix(a.src,a.dst,a.event)
