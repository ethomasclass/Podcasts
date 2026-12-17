"""Rebuild Carrier Episode 4. Usage: python3 mix_ep4.py out.mp3 [--voice-only]"""
import os, sys, subprocess
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); SH=os.path.join(HERE,'..')
V=os.path.join(SH,'audio','voice')+'/'; FX=os.path.join(SH,'sfx')+'/'; M=os.path.join(SH,'music')+'/'
OUT=sys.argv[1]; VOICE_ONLY='--voice-only' in sys.argv
A,B,Y='ep4_hostA.mp3','ep4_hostB.mp3','ep4_mary.mp3'
GAIN={A:0,B:0,Y:-4.5}
# (file, in, out, gap_after). Mary's five letter lines are spliced in after Claire's intros (cut points from tools/asr_check.py + silencedetect).
seq=[(A,0,46.9,6.0),             # recap, "I'm Claire Pike ... Typhoid Mary", theme gap
     (A,48.4,99.9,0.8),          # headline ... "Six pages. By hand."
     (Y,0,9.75,0.9),             # M1 not segregated
     (A,100.75,103.9,0.8),       # "She was angry. And she was specific."
     (Y,11.0,22.1,0.9),          # M2 cast me on the island
     (A,104.95,114.7,0.8),       # gallbladder ... "She said no."
     (Y,23.0,25.65,0.9),         # M3 gallbladder
     (A,115.4,118.3,0.8),        # "how it felt to be studied"
     (Y,26.6,36.15,0.9),         # M4 peep show
     (A,118.95,125.3,0.8),       # "my favorite line ... weapon around."
     (Y,37.0,46.6,1.6),          # M5 Typhoid William Park
     (B,0,252.18,0)]             # lawsuit ... verdict ... plug
pos=[];t=1.5
for f,a,b,g in seq: pos.append(t); t+=b-a+g
VEND=t; END=VEND+4.0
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
VT='/tmp/carrier_ep4_voice_timeline.wav'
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
    """Place a cue from start to end (timeline s), never past the cue's own length."""
    f=M+name; d=min(end-start,length(f)-ss); add(f,start,d,gain,fi=fi,fo=fo,ss=ss)
# music: no new Suno cues for Ep 4, so each section reuses a cue from Eps 1-3
cue('e2cue1_previously.mp3',0,T(A,38.3)+2.0,-10,fi=1.5,fo=3.0)                          # recap
add(M+'cue2_main_theme_40s.mp3',T(A,40.0),T(A,46.9)+6.0-T(A,40.0)+2.5,-4,fi=0.5,fo=2.5)  # title, theme in the gap
cue('cue5_poison_squad.mp3',T(A,48.4),T(A,91.2)+1.0,-11,fi=0.5,fo=2.5)                   # the headline, Hearst
cue('e2cue7_who_was_she.mp3',T(A,92.0),T(Y,46.6)+1.0,-14,fi=2.0,fo=2.0)                 # the letter, Mary's own voice
cue('e2cue2_every_suspect.mp3',T(B,0),T(B,29.4)+1.0,-12,fi=0.8,fo=2.0)                   # habeas corpus, Jacobson
cue('e2cue3_the_new_cook.mp3',T(B,31.4),T(B,62.3)+1.5,-11,fi=0.8,fo=2.5)                 # freed, laundry, disappears
cue('cue4_climbing_fever.mp3',T(B,64.2),T(B,118.6)+1.0,-12,fi=1.0,fo=2.5)                # Sloane Hospital, Mary Brown
cue('e3cue10_north_brother.mp3',T(B,120.0),T(B,173.8)+1.2,-11,fi=1.5,fo=2.5)             # 23 years on the island
cue('cue6_they_lived.mp3',T(B,175.4),T(B,236.4)+0.8,-12,fi=1.5,fo=2.5)                   # carriers, Labella, villain or victim
s=T(B,237.4); add(M+'cue2_main_theme_40s.mp3',s,END-s,-8,fi=1.5,fo=3.5,loop=True)       # end and plug
# ambience
add(FX+'bed_bay.mp3',T(A,92.0),T(A,99.9)-T(A,92.0),-26,fi=1.5,fo=1.5,loop=True,bus='a')  # her cottage on the island
add(FX+'fx_gulls.mp3',T(A,93.0),5,-26,fi=0.5,fo=2,bus='a')
add(FX+'bed_bay.mp3',T(B,27.0),T(B,30.5)-T(B,27.0)+1.0,-25,fi=1.0,fo=1.5,loop=True,bus='a')  # back to the island
add(FX+'fx_foghorn.mp3',T(B,28.0),5,-24,fi=0.3,fo=2,bus='a')
add(FX+'bed_clock.mp3',T(B,64.2),T(B,93.0)-T(B,64.2),-27,fi=1.5,fo=2,loop=True,bus='a')   # the maternity hospital
add(FX+'bed_bay.mp3',T(B,120.0),T(B,128.0)-T(B,120.0),-26,fi=2,fo=2,loop=True,bus='a')   # the island years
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
