#!/bin/bash
set -e
export PATH="/c/Users/vedan/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.0.2-full_build/bin:$PATH"
G="eq=saturation=0.85:contrast=1.06,colorbalance=rs=0.05:gs=0.01:bs=-0.06:rm=0.03:bm=-0.04,noise=alls=7:allf=t,vignette=PI/4.5"
F=30
# s1 Hong Kong push-in 3.3s
ffmpeg -v error -y -loop 1 -i assets/g_hongkong_clean.png -t 3.3 -vf "scale=3840:-2,zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=99:s=1920x1080:fps=$F,$G" -pix_fmt yuv420p s1.mp4
# s2 Ramdin tight 1.6s
ffmpeg -v error -y -loop 1 -i assets/g_ramdin_clean.png -t 1.6 -vf "crop=1100:619:560:120,scale=3840:-2,zoompan=z='1.05+0.0008*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=48:s=1920x1080:fps=$F,$G" -pix_fmt yuv420p s2.mp4
# s3 Ramdin wide pull-out 2.8s
ffmpeg -v error -y -loop 1 -i assets/g_ramdin_clean.png -t 2.8 -vf "scale=3840:-2,zoompan=z='1.09-0.001*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=84:s=1920x1080:fps=$F,$G" -pix_fmt yuv420p s3.mp4
# s4 lithograph (already graded) 5.6s, s5 map 5s (add grain+vignette to match)
ffmpeg -v error -y -i map.mp4 -vf "noise=alls=5:allf=t,vignette=PI/5" -pix_fmt yuv420p -r $F s5.mp4
printf "file s1.mp4\nfile s2.mp4\nfile s3.mp4\nfile shot_sherwill.mp4\nfile s5.mp4\n" > list.txt
ffmpeg -v error -y -f concat -i list.txt -c:v libx264 -crf 18 -pix_fmt yuv420p video.mp4
# audio
V=voice
ffmpeg -v error -y \
 -i $V/line00.wav -i $V/line01.wav -i $V/line02.wav -i $V/line03.wav -i $V/line04.wav \
 -i sfx/harbour.mp3 -i sfx/field.mp3 -i sfx/factory.mp3 -i sfx/sea.mp3 \
 -stream_loop -1 -i ../../bgMusic/px_dark-drone.mp3 \
 -filter_complex "\
[0]adelay=300|300[a0];[1]adelay=3400|3400[a1];[2]adelay=5000|5000[a2];[3]adelay=7900|7900[a3];[4]adelay=13500|13500[a4];\
[5]afade=t=out:st=3.0:d=0.5,volume=0.35,adelay=0|0[b0];[6]afade=t=in:d=0.3,afade=t=out:st=3.9:d=0.5,volume=0.35,adelay=3200|3200[b1];\
[7]afade=t=in:d=0.3,afade=t=out:st=5.4:d=0.5,volume=0.35,adelay=7600|7600[b2];[8]afade=t=in:d=0.3,volume=0.4,adelay=13200|13200[b3];\
[9]atrim=0:18.3,afade=t=in:d=1,afade=t=out:st=17:d=1.3,volume=0.12[m];\
[a0][a1][a2][a3][a4][b0][b1][b2][b3][m]amix=inputs=10:normalize=0,atrim=0:18.3,alimiter=limit=0.95[out]" \
 -map "[out]" -ar 48000 -ac 2 audio.wav
ffmpeg -v error -y -i video.mp4 -i audio.wav -c:v copy -c:a aac -b:a 192k -shortest OPIUM_TEST_15s.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 OPIUM_TEST_15s.mp4
