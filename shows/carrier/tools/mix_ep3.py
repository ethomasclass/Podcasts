"""Rebuild Carrier Episode 3. Usage: python3 mix_ep3.py out.mp3 [--voice-only]"""
import os, sys, subprocess
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); SH=os.path.join(HERE,'..')
V=os.path.join(SH,'audio','voice')+'/'; FX=os.path.join(SH,'sfx')+'/'; M=os.path.join(SH,'music')+'/'
OUT=sys.argv[1]; VOICE_ONLY='--voice-only' in sys.argv
A,B,C,S='ep3_hostA.mp3','ep3_hostB.mp3','ep3_hostC.mp3','ep3_soper.mp3'
GAIN={A:0,B:0,C:-0.7,S:-4.5}
# (file, in, out, gap_after). Soper lines are spliced in where the script puts them (cut points from tools/asr_check.py).
seq=[(A,0,72.1,10.0),            # recap, setup, "I'm Claire Pike... The Woman in the Kitchen", theme gap
     (A,73.3,131.3,0.5),         # Act 1 to "In January of 1907, it started again."
     (S,0,7.7,0.7),              # S1 chambermaid
     (A,131.5,143.0,0.6),        # the daughter ... "money didn't save anyone."
     (S,9.1,16.75,0.7),          # S2 fatal case
     (A,143.3,185.6,0.6),        # "The first death. A child." ... the carving fork
     (S,18.1,22.4,0.9),          # S3 kitchen to basement door
     (A,186.6,269.17,0.6),       # "He ran." ... twist ... "Mary had a friend."
     (S,23.7,28.6,0.8),          # S4 Third Avenue tenement
     (B,0,14.3,0.6),             # stairs, Hoobler, "He promised she'd be cared for."
     (S,29.85,34.0,0.8),         # S5 samples
     (B,15.5,16.8,0.7),          # "And Mary?"
     (S,35.2,38.6,0.8),          # S6 indignant denials
     (B,17.7,197.8,0.8),         # sent them back down ... Baker, raid, Bureau ... "test after test."
     (S,39.75,44.93,1.0),        # S7 living culture tube
     (C,0,188.25,0)]             # not sick ... healthy carrier ... teaser ... plug
pos=[];t=1.5
for f,a,b,g in seq: pos.append(t); t+=b-a+g
VEND=t; END=VEND+5.0
def T(f,x):
    for k,(g,a,b,_) in enumerate(seq):
        if g==f and a<=x<=b: return pos[k]+x-a
    raise ValueError((f,x))
ins=[];fc=[];mixin=[]
for k,(f,a,b,g) in enumerate(seq):
    ins+=['-i',V+f]
    fc.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=mono,atrim={a}:{b},asetpts=PTS-STARTPTS,volume={GAIN[f]}dB,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03}:d=0.03,adelay={int(pos[k]*1000)}:all=1[c{k}]")
    mixin.append(f'[c{k}]')
fc.append(''.join(mixin)+f"amix=inputs={len(seq)}:normalize=0:duration=longest,aformat=channel_layouts=stereo,apad=whole_dur={END}[out]")
VT='/tmp/carrier_ep3_voice_timeline.wav'
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error']+ins+['-filter_complex',';'.join(fc),'-map','[out]',VT],check=True)
if VOICE_ONLY:
    subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',VT,'-b:a','192k',OUT],check=True)
    print('voice only, length',round(END,1)); sys.exit()

def peak_time(f,lo,hi):
    """Time (s) of the loudest 50 ms window between lo and hi in a cue: used to land a cue's hit on a line."""
    pcm=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout
    x=np.frombuffer(pcm,np.int16).astype(np.float32); w=400
    e=np.array([np.mean(x[i:i+w]**2) for i in range(int(lo*8000),min(len(x)-w,int(hi*8000)),w)])
    return lo+np.argmax(e)*0.05
def length(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)

L=[]
def add(f,start,dur,gain,fi=0.05,fo=0.05,loop=False,bus='m',ss=0):
    L.append(dict(f=f,start=start,dur=dur,gain=gain,fi=fi,fo=fo,loop=loop,bus=bus,ss=ss))
def cue(name,start,end,gain,fi=0.5,fo=2.5,ss=0):
    """Place an Ep3 cue from start to end (timeline s), never past the cue's own length."""
    f=M+name; d=min(end-start,length(f)-ss); add(f,start,d,gain,fi=fi,fo=fo,ss=ss)
# music: Ep 3 cues made in Suno (prompts and picks in music/ep3_cue_prompts.md)
cue('e3cue01_previously.mp3',0,T(A,65.2)+2.5,-10,fi=1.5,fo=4.0)                         # recap + "stand where Mary stood"
add(M+'cue2_main_theme_40s.mp3',T(A,65.9),T(A,72.1)+10.0-T(A,65.9)+3.0,-4,fi=0.5,fo=3.0) # title, theme in the gap
cue('e3cue02_the_ledger.mp3',T(A,73.3),T(A,127.5),-10,fi=0.5,fo=2.5)                    # Act 1: eight families
cue('e3cue03_park_avenue.mp3',T(A,127.7),T(A,145.9)+1.0,-9,fi=1.0,fo=2.5)               # it started again, the first death
s=T(A,146.6); d=T(A,186.6)-0.3-s; f=M+'e3cue04_carving_fork.mp3'
add(f,s,d,-13,fi=0.5,fo=0.03,ss=max(0,length(f)-0.2-d))                                   # its hard stop lands just before "He ran."
f=M+'e3cue05_it_was_alive.mp3'; hit=peak_time(f,20,30); s=T(A,221.9)-hit                # the impact hit lands on "typhoid fever"
ss=max(0,T(A,191.6)-s) if s<T(A,191.6) else 0; s=max(s,T(A,191.6))
add(f,s,min(T(A,263.6)-s,length(f)-ss),-13,fi=3.0,fo=3.0,ss=ss)
cue('e3cue06_third_avenue.mp3',T(A,264.5),T(B,35.3),-11,fi=1.5,fo=2.5)                 # the friend's tenement, the stairs
cue('e3cue07_the_raid.mp3',T(B,35.5),T(B,116.0),-13,fi=0.3,fo=2.5)                     # Baker, the raid, the ambulance
cue('e3cue08_bureau.mp3',T(B,116.4),T(B,180.6),-11,fi=1.0,fo=2.5)                      # Children's Bureau aside, hero or villain
cue('e3cue09_culture_tube.mp3',T(B,180.9),T(C,63.4),-11,fi=1.0,fo=2.5)                  # lab, culture tube, not sick
cue('e3cue10_north_brother.mp3',T(C,63.6),T(C,118.6),-10,fi=1.5,fo=2.5)                 # what do you do with her, the island
s=T(C,118.7); d=T(C,155.4)-s; add(M+'e2cue5_the_trail.mp3',s,d,-10,fi=0.8,fo=0.03,ss=64.0-d)  # Panic of 1907; Ep2's Trail cue (no Ep3 Cue 11 download yet), its hard stop lands just before "A healthy carrier"
s=T(C,164.9); add(M+'cue2_main_theme_40s.mp3',s,END-s,-8,fi=2.0,fo=4.0,loop=True)       # teaser and plug
# ambience
add(FX+'bed_kitchen.mp3',T(A,147.0),T(A,185.6)-T(A,147.0),-24,fi=1.5,fo=1.0,loop=True,bus='a')
add(FX+'fx_steps.mp3',T(A,152.0),4,-22,bus='a')
add(FX+'bed_street.mp3',T(A,186.9),T(A,198.2)-T(A,186.9),-26,fi=0.3,fo=2.0,loop=True,bus='a')
add(FX+'bed_night.mp3',T(A,264.6),T(B,26.2)-T(A,264.6),-24,fi=2,fo=2,loop=True,bus='a')
add(FX+'fx_steps.mp3',T(B,2.1),4,-22,bus='a')
add(FX+'bed_street.mp3',T(B,61.7),T(B,75.5)-T(B,61.7),-28,fi=1.5,fo=1.5,loop=True,bus='a')
add(FX+'fx_door.mp3',T(B,95.3),3,-20,bus='a')
add(FX+'fx_buggy.mp3',T(B,100.6),8,-26,fi=0.3,fo=2,bus='a')
add(FX+'bed_bay.mp3',T(C,108.8),T(C,118.4)-T(C,108.8),-24,fi=2,fo=2,loop=True,bus='a')
add(FX+'fx_foghorn.mp3',T(C,113.9),6,-22,fi=0.3,fo=2,bus='a')
inputs=['-i',VT]; n=1; fl=[]
fl.append(f"[0:a]loudnorm=I=-17:TP=-2:LRA=9,apad=whole_dur={END}[vx]"); fl.append("[vx]asplit=3[voice][k1][k2]")
bus={'m':[],'a':[]}
for k,l in enumerate(L):
    if l['loop']: inputs+=['-stream_loop','-1']
    inputs+=['-i',l['f']]
    d=l['dur']; fl.append(f"[{n}:a]aresample=44100,aformat=channel_layouts=stereo,atrim={l['ss']}:{l['ss']+d},asetpts=PTS-STARTPTS,afade=t=in:d={l['fi']},afade=t=out:st={max(0,d-l['fo'])}:d={l['fo']},volume={l['gain']}dB,adelay={int(l['start']*1000)}:all=1[l{k}]")
    bus[l['bus']].append(f'[l{k}]'); n+=1
for b in bus: fl.append(''.join(bus[b])+f"amix=inputs={len(bus[b])}:normalize=0:duration=longest,apad=whole_dur={END}[{b}raw]")
fl.append("[mraw][k1]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=600:makeup=1[md]")
fl.append("[araw][k2]sidechaincompress=threshold=0.02:ratio=2.5:attack=60:release=800:makeup=1[ad]")
fl.append(f"[voice][md][ad]amix=inputs=3:normalize=0:duration=longest,atrim=0:{END},alimiter=limit=0.89,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
r=subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error']+inputs+['-filter_complex',';'.join(fl),'-map','[out]','-ar','44100','-b:a','192k',OUT])
print('rc',r.returncode,'length',round(END,1))
