import subprocess as sp, json, numpy as np, soundfile as sf, glob, os
from fontTools.ttLib import TTFont
src=[f for f in glob.glob("x_*baloo*/package/files/*devanagari-700-normal.woff*")][0]
f=TTFont(src); f.flavor=None; f.save("font/b.ttf")
fam=f['name'].getDebugName(1); print(fam,f['name'].getDebugName(2),f['name'].getDebugName(4))
D="/mnt/user-data/uploads/Koili dadi ama pic and video/Koili dadi profile pic.jpg"
V="/home/claude/voice/kd/"
fps=30; W,H=1080,1920
enc="-c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -r 30 -an".split()
def run(a): sp.run(["ffmpeg","-y","-loglevel","error"]+a,check=True)
S=[]
def clip(src,a,b,out,extra=""):
    n=len(S); o=f"seg/{n:02d}.mp4"; sp_=(b-a)/out
    run(["-ss",str(a),"-t",str(b-a),"-i",src,"-vf",f"setpts=(PTS-STARTPTS)/{sp_},fps=30,scale=-2:{H}:flags=lanczos,crop={W}:{H},setsar=1{extra}","-frames:v",str(round(out*fps))]+enc+[o]); S.append((o,out))
def still(img,out,z0,z1,cx=.5,cy=.5,extra=""):
    n=len(S); o=f"seg/{n:02d}.mp4"; N=round(out*fps)
    run(["-loop","1","-i",img,"-vf",f"scale={2*W}:{2*H}:force_original_aspect_ratio=increase:flags=lanczos,crop={2*W}:{2*H},zoompan=z='{z0}+({z1}-{z0})*on/{N}':x='(iw-iw/zoom)*{cx}':y='(ih-ih/zoom)*{cy}':d=1:s={W}x{H}:fps=30,setsar=1{extra}","-frames:v",str(N)]+enc+[o]); S.append((o,out))
# Dadi portrait on tall canvas (blurred own background)
run(["-i",D,"-filter_complex",f"color=0x04b5b9:s={2*W}x{2*H}[b];[0]crop=1870:1870:89:60,scale={2*W}:-1[f];[b][f]overlay=0:(H-h)/2","-frames:v","1","dadi.png"])
run(["-ss","4.75","-i","C.mp4","-frames:v","1","door.png"]); run(["-ss","14.6","-i","C.mp4","-frames:v","1","jag.png"])
dur=[sf.info(V+f"{i}.wav").duration for i in range(8)]
t=0; starts=[]
def line(i,lead=.15): starts.append(t+lead)
line(0,.25); d=dur[0]+.5; clip("A.mp4",.3,4.15,3.85); clip("A.mp4",4.3,4.3+d-3.85,d-3.85); t+=d
line(1); clip("A.mp4",8.3,10.4,2.1); clip("B.mp4",.1,4.25,3.9); r=dur[1]+.35-6.0; clip("B.mp4",4.5,7.2,r); t+=6.0+r
line(2); a=4.35; clip("B.mp4",7.7,11.35,a); r=dur[2]+.45-a; clip("B.mp4",11.65,13.75,r); t+=a+r
line(3,.6); d=dur[3]+1.2; still("door.png",d,1.0,1.12); t+=d
line(4); a=4.3; clip("C.mp4",.15,4.45,a); r=dur[4]+.4-a; clip("C.mp4",4.75,7.55,r); t+=a+r
line(5); d=dur[5]+.4; clip("C.mp4",7.8,13.2,d); t+=d
line(6); d=dur[6]+.4; still("jag.png",d,1.0,1.14,.60,.55); t+=d
line(7); d=dur[7]+1.3; clip("A.mp4",10.85,15.0,d,extra=f",fade=t=out:st={d-.4:.2f}:d=0.4"); t+=d
T=t; print("total",round(T,2),[round(x,2) for x in starts])
open("l.txt","w").write("".join(f"file '{o}'\n" for o,_ in S))
run("-f concat -safe 0 -i l.txt -c copy v.mp4".split())
# audio
sr=44100; N=int(T*sr); mix=np.zeros(N); voc=np.zeros(N)
from scipy.signal import resample_poly, butter, sosfilt
for i,s in enumerate(starts):
    a,r=sf.read(V+f"{i}.wav"); a=resample_poly(a,sr,r); a/=np.abs(a).max(); k=int(s*sr); voc[k:k+len(a)]+=a[:N-k]*.8
tt=np.arange(N)/sr; rng=np.random.default_rng(3)
drone=sum(g*np.sin(2*np.pi*f*tt+p)*(1+.25*np.sin(2*np.pi*q*tt+p)) for f,g,p,q in[(110,.5,0,.11),(165,.32,1,.17),(220,.22,2,.13),(330,.1,.5,.23),(440.6,.05,1.5,.31)])
drone*=np.minimum(1,tt/1.5)*np.minimum(1,(T-tt)/1.2)
def bell(s,f=660,g=.25):
    k=int(s*sr); x=np.arange(min(N-k,int(3.5*sr)))/sr; mix[k:k+len(x)]+=g*sum(np.exp(-x*d)*np.sin(2*np.pi*f*m*x)*w for m,w,d in[(1,1,1.4),(2.01,.5,2.2),(2.98,.3,3.2),(4.2,.15,5)])
def tok(s,g=.5):
    k=int(s*sr); x=np.arange(int(.12*sr))/sr; y=np.exp(-x*55)*(np.sin(2*np.pi*620*x)+.6*np.sin(2*np.pi*1130*x)+.4*rng.standard_normal(len(x))*np.exp(-x*90)); mix[k:k+len(x)]+=g*y
s3=starts[3]
for j in range(8): tok(s3-.5+j*.36,.32)
bell(.05,523,.2); bell(starts[5]-.1,660,.3); bell(starts[6]+.1,784,.18); bell(starts[7],523,.18)
import subprocess
def amb(src,a,b,at,g):
    p=sp.run(["ffmpeg","-loglevel","error","-ss",str(a),"-t",str(b-a),"-i",src,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout
    y=np.frombuffer(p,np.float32).copy(); n=int(.2*sr); y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n); k=int(at*sr); y=y[:N-k]; mix[k:k+len(y)]+=g*y
acc=np.cumsum([0]+[x for _,x in S])
amb("B.mp4",.1,7.2,acc[3],.35); amb("B.mp4",11.65,14.5,acc[6],.6); amb("C.mp4",.1,4.4,acc[8],.3); amb("C.mp4",4.75,8,acc[9],.5); amb("A.mp4",.3,6.8,0,.25); amb("A.mp4",10.85,15,acc[-2],.25)
env=np.abs(voc); w=int(.15*sr); env=np.convolve(env,np.ones(w)/w,"same"); duck=1-.55*np.clip(env/.08,0,1)
out=voc+(drone*.10+mix*.55)*duck; out/=np.abs(out).max()/.95; sf.write("a.wav",out,sr)
# subtitles
L=json.load(open(V+"lines.json")); ev=[]
def ts(x): return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
for i,l in enumerate(L):
    import re, math
    ch=[]
    for ph in re.findall(r"[^।!?,]+[।!?,]*",l):
        w_=ph.split(); k=math.ceil(len(w_)/4)
        ch+=[list(q) for q in np.array_split(np.array(w_,dtype=object),k)]
    tot=sum(sum(map(len,x))+(3 if x[-1][-1] in"।!?," else 0) for x in ch); p=starts[i]
    for x in ch:
        n=(sum(map(len,x))+(3 if x[-1][-1] in"।!?," else 0))/tot*dur[i]
        ev.append(f"Dialogue: 0,{ts(p)},{ts(p+n)},S,,0,0,0,,{' '.join(x).strip('।,')}"); p+=n
open("s.ass","w").write(f"""[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: S,{fam},112,&H0040E8FF,&H00FFFFFF,&H00101830,&H80000000,0,0,0,0,100,100,0,0,1,8,3,2,90,90,470,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""+"\n".join(ev))
run(["-i","v.mp4","-i","a.wav","-vf","ass=s.ass:fontsdir=font","-c:v","libx264","-crf","20","-preset","medium","-pix_fmt","yuv420p","-af","loudnorm=I=-15:TP=-1.5","-ar","44100","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart","ep1.mp4"])
