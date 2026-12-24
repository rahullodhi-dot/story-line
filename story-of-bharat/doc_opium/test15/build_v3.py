import subprocess, os
os.environ["PATH"] = r"C:\Users\vedan\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin;" + os.environ["PATH"]
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
SEP = "colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131,eq=contrast=1.08:saturation=1.1,noise=alls=7:allf=t,vignette=PI/4.5"
LI = "assets/sherwill_stacking.jpg"
# lithograph split into 3 faster shots
ff("-i","assets/flow_litho.mp4","-t","4.0","-vf",f"scale=1920:1080:flags=lanczos,fps=30,{SEP}","-an","-pix_fmt","yuv420p","s4a.mp4")
ff("-i","assets/flow_hongkong.mp4","-t","3.3","-vf","scale=1920:1080:flags=lanczos,fps=30,eq=saturation=0.85:contrast=1.06,colorbalance=rs=0.05:gs=0.01:bs=-0.06:rm=0.03:bm=-0.04,noise=alls=7:allf=t,vignette=PI/4.5","-an","-pix_fmt","yuv420p","s1.mp4")
ff("-loop","1","-i",LI,"-t","1.8","-r","30","-vf",f"crop=1600:900:4350:'1250+t*380',scale=1920:1080,{SEP}","-pix_fmt","yuv420p","s4b.mp4")
ff("-loop","1","-i",LI,"-t","1.6","-r","30","-vf",f"crop=1500:844:'300+t*260':3050,scale=1920:1080,{SEP}","-pix_fmt","yuv420p","s4c.mp4")
open("list3.txt","w").write("".join(f"file {s}\n" for s in ["s1.mp4","s2.mp4","s3.mp4","s4a.mp4","s4c.mp4","s5.mp4"]))
ff("-f","concat","-i","list3.txt","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","video3.mp4")

FB = "C\\:/Windows/Fonts/georgiab.ttf"; FA = "C\\:/Windows/Fonts/arialbd.ttf"
def alpha(a,b,f=0.25): return f"'if(lt(t,{a}),0,if(lt(t,{a+f}),(t-{a})/{f},if(lt(t,{b-f}),1,if(lt(t,{b}),({b}-t)/{f},0))))'"
def tf(name, text):
    p=f"txt/{name}.txt"; open(p,"w",encoding="utf-8").write(text); return p
dt=[]
# place titles
for n,(txt,a,b,x,y,sz) in {"t1":("HONG KONG, 1842",0.4,3.1,80,70,52),"t2":("BIHAR, 1830s",5.1,7.6,80,70,52),
        "t3":("Animated from a lithograph of the Patna opium factory, c.1850 (W. S. Sherwill)",7.8,11.5,"w-tw-40","h-th-36",24)}.items():
    dt.append(f"drawtext=fontfile='{FB}':textfile='{tf(n,txt)}':fontsize={sz}:fontcolor=0xF3E7CC:shadowcolor=black@0.8:shadowx=3:shadowy=3:x={x}:y={y}:alpha={alpha(a,b)}")
# STILL RUNNING stamp
st=tf("stamp","STILL RUNNING")
dt.append(f"drawtext=fontfile='{FB}':textfile='{st}':fontsize=84:fontcolor=0xB0281E:box=1:boxcolor=0xF3E7CC@0.85:boxborderw=24:x=(w-tw)/2+300:y=(h-th)/2-140:alpha={alpha(11.6,13.3,0.05)}")
# captions
voice=[0.3,3.4,5.0,7.9,13.5]; dur=[2.879,1.3,2.461,5.108,2.276]
caps=["Hong Kong became British after a war over a drug.","Your country grew it.","In fields like these, in Bihar and U.P.","And in a factory that opened in 1820. It's still running.","From here, it sailed to China."]
for i,(s,d,c) in enumerate(zip(voice,dur,caps)):
    dt.append(f"drawtext=fontfile='{FA}':textfile='{tf('c%d'%i,c)}':fontsize=40:fontcolor=white:box=1:boxcolor=black@0.45:boxborderw=14:x=(w-tw)/2:y=h-th-70:enable='between(t,{s},{s+d+0.15})'")
ff("-i","video3.mp4","-vf",",".join(dt),"-c:v","libx264","-crf","18","-pix_fmt","yuv420p","video3t.mp4")
# audio: previous mix + boom at cut 3.3 + stamp at 11.6
ff("-i","audio.wav","-i","sfx/boom.mp3","-i","sfx/stamp.mp3","-filter_complex",
   "[1]volume=0.9,adelay=3250|3250[b];[2]volume=0.8,adelay=11600|11600[s];[0][b][s]amix=inputs=3:normalize=0,alimiter=limit=0.95[o]",
   "-map","[o]","-ar","48000","audio3.wav")
ff("-i","video3t.mp4","-i","audio3.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","OPIUM_TEST_v3.mp4")
ff("-i","OPIUM_TEST_v3.mp4","-vf","select='eq(n\\,60)+eq(n\\,180)+eq(n\\,250)+eq(n\\,310)+eq(n\\,360)+eq(n\\,500)',scale=640:-2,tile=3x2","-frames:v","1","-fps_mode","passthrough","sheet3.jpg")
print("done")
