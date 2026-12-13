# Ömer'in kaydından Short sesini keser (işleme zinciri YOK; sadece kesme + 12-20 ms fade). Orijinale dokunmaz.
import subprocess
SEG=[(4.00,8.50,.30),(11.00,29.70,.35),(30.30,37.80,.35),(42.95,51.05,.35),(65.10,69.48,.20),(70.25,76.40,.40),(77.05,82.20,.0)]
LEAD=0.15; TOP=59.48
src='/mnt/project-files/baldiran/galileo/ses/galileo-kayit-orijinal.m4a'
parts=[]
for i,(a,b,g) in enumerate(SEG):
    d=b-a
    parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.03:.3f}:d=0.03,apad=pad_dur={g}[s{i}]")
fc=';'.join(parts)+';'+''.join(f'[s{i}]' for i in range(len(SEG)))+f"concat=n={len(SEG)}:v=0:a=1,adelay={int(LEAD*1000)},apad=whole_dur={TOP}[o]"
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-filter_complex',fc,'-map','[o]','-ar','48000','-c:a','pcm_s16le','kurgu-ses.wav'],check=True)
