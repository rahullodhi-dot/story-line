import subprocess, os
os.environ["PATH"] = r"C:\Users\vedan\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin;" + os.environ["PATH"]
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
SEP = "colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131,eq=contrast=1.08:saturation=1.1,noise=alls=7:allf=t,vignette=PI/4.5"
LI = "assets/sherwill_stacking.jpg"
# lithograph split into 3 faster shots
ff("-loop","1","-i",LI,"-t","1.9","-vf",f"crop=5950:3347:0:700,scale=3840:-2,zoompan=z='1+0.0009*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=57:s=1920x1080:fps=30,{SEP}","-pix_fmt","yuv420p","s4a.mp4")
ff("-loop","1","-i",LI,"-t","1.8","-r","30","-vf",f"crop=1600:900:4350:'1250+t*380',scale=1920:1080,{SEP}","-pix_fmt","yuv420p","s4b.mp4")
ff("-loop","1","-i",LI,"-t","1.9","-r","30","-vf",f"crop=1500:844:'300+t*260':3050,scale=1920:1080,{SEP}","-pix_fmt","yuv420p","s4c.mp4")
open("list2.txt","w").write("".join(f"file {s}\n" for s in ["s1.mp4","s2.mp4","s3.mp4","s4a.mp4","s4b.mp4","s4c.mp4","s5.mp4"]))
ff("-f","concat","-i","list2.txt","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","video2.mp4")

FB = "C\\:/Windows/Fonts/georgiab.ttf"; FA = "C\\:/Windows/Fonts/arialbd.ttf"
def alpha(a,b,f=0.25): return f"'if(lt(t,{a}),0,if(lt(t,{a+f}),(t-{a})/{f},if(lt(t,{b-f}),1,if(lt(t,{b}),({b}-t)/{f},0))))'"
def tf(name, text):
    p=f"txt/{name}.txt"; open(p,"w",encoding="utf-8").write(text); return p
dt=[]
# place titles
for n,(txt,a,b,x,y,sz) in {"t1":("HONG KONG, 1842",0.4,3.1,80,70,52),"t2":("BIHAR, 1830s",5.1,7.6,80,70,52),
        "t3":("Opium factory, Patna, c.1850. Lithograph by W. S. Sherwill",7.8,9.5,"w-tw-40","h-th-36",24)}.items():
    dt.append(f"drawtext=fontfile='{FB}':textfile='{tf(n,txt)}':fontsize={sz}:fontcolor=0xF3E7CC:shadowcolor=black@0.8:shadowx=3:shadowy=3:x={x}:y={y}:alpha={alpha(a,b)}")
# STILL RUNNING stamp
st=tf("stamp","STILL RUNNING")
dt.append(f"drawtext=fontfile='{FB}':textfile='{st}':fontsize=84:fontcolor=0xB0281E:box=1:boxcolor=0xF3E7CC@0.85:boxborderw=24:x=(w-tw)/2+300:y=(h-th)/2-140:alpha={alpha(11.6,13.3,0.05)}")
# captions
voice=[0.3,3.4,5.0,7.9,13.5]; dur=[2.879,1.3,2.461,5.108,2.276]
caps=["Hong Kong became British after a war over a drug.","Your country grew it.","In fields like these, in Bihar and U.P.","And in a factory that opened in 1820. It's still running.","From here, it sailed to China."]
for i,(s,d,c) in enumerate(zip(voice,dur,caps)):
    dt.append(f"drawtext=fontfile='{FA}':textfile='{tf('c%d'%i,c)}':fontsize=40:fontcolor=white:box=1:boxcolor=black@0.45:boxborderw=14:x=(w-tw)/2:y=h-th-70:enable='between(t,{s},{s+d+0.15})'")
ff("-i","video2.mp4","-vf",",".join(dt),"-c:v","libx264","-crf","18","-pix_fmt","yuv420p","video2t.mp4")
# audio: previous mix + boom at cut 3.3 + stamp at 11.6
ff("-i","audio.wav","-i","sfx/boom.mp3","-i","sfx/stamp.mp3","-filter_complex",
   "[1]volume=0.9,adelay=3250|3250[b];[2]volume=0.8,adelay=11600|11600[s];[0][b][s]amix=inputs=3:normalize=0,alimiter=limit=0.95[o]",
   "-map","[o]","-ar","48000","audio2.wav")
ff("-i","video2t.mp4","-i","audio2.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","OPIUM_TEST_v2.mp4")
ff("-i","OPIUM_TEST_v2.mp4","-vf","select='eq(n\\,60)+eq(n\\,180)+eq(n\\,250)+eq(n\\,310)+eq(n\\,360)+eq(n\\,500)',scale=640:-2,tile=3x2","-frames:v","1","-fps_mode","passthrough","sheet2.jpg")
print("done")
