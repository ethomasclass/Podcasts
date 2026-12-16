"""Rebuild Carrier Episode 2. Usage: python3 mix_ep2.py out.mp3"""
import os, sys, subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); SH=os.path.join(HERE,'..')
V=os.path.join(SH,'audio','voice')+'/'; FX=os.path.join(SH,'sfx')+'/'; M=os.path.join(SH,'music')+'/'
OUT=sys.argv[1]
A,B,S,P,E='ep2_hostA.mp3','ep2_hostB.mp3','ep2_soper.mp3','plug.mp3','ep2_patch_end.mp3'
GAIN={A:0,B:-0.7,S:-5.0,P:-1.6,E:-0.8}
# (file, in, out, gap_after)
seq=[(A,0,39.0,1.0),(A,39.6,46.4,10.0),(A,46.9,211.4,0.5),(S,0,3.6,0.6),(A,211.7,243.0,0.7),(S,5.25,9.45,0.8),
     (A,243.3,249.3,0.6),(S,10.8,19.05,0.6),(B,0,141.4,0.6),(S,20.35,24.8,0.7),(B,142.3,189.5,0.5),(E,0,25.81,1.2),(B,205.4,224.72,1.4),(P,0,13.35,0)]
# E = rewritten ending (Dec 16): laundress line, "Two houses. Two fevers. One cook.", then the name, calmer.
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
VT='/tmp/carrier_ep2_voice_timeline.wav'
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error']+ins+['-filter_complex',';'.join(fc),'-map','[out]',VT],check=True)
L=[]
def add(f,start,dur,gain,fi=0.05,fo=0.05,loop=False,bus='m',ss=0):
    L.append(dict(f=f,start=start,dur=dur,gain=gain,fi=fi,fo=fo,loop=loop,bus=bus,ss=ss))
# music (new Ep 2 cues made in Suno at custom lengths; e2cue*). Absolute times are timeline seconds.
add(M+'e2cue1_previously.mp3',0,T(A,38.9)+2.5,-10,fi=1.5,fo=4.0)
add(M+'cue2_main_theme_40s.mp3',T(A,39.6)-0.3,15.4,-4,fi=0.5,fo=3.0)
s=T(A,46.9); add(M+'e2cue6_the_investigator.mp3',s,T(A,119.4)+1.5-s,-11,fi=2.5,fo=3.0)   # Thompson hires Soper, reform aside, into the water tests
s=T(A,119.4); add(M+'e2cue2_every_suspect.mp3',s,min(74.0,T(A,186.4)-s),-7,fi=0.05,fo=2.8)
s=T(A,197.6); add(M+'e2cue3_the_new_cook.mp3',s,T(A,243.0)+1.8-s,-10,fi=0.05,fo=2.5)   # Act 2 open to "the new cook was gone"
s=T(A,243.3); add(M+'e2cue7_who_was_she.mp3',s,T(B,73.0)+1.0-s,-12,fi=1.5,fo=2.5)        # "So who was she?" through the Irish cook aside to the ice cream
s=T(B,73.0); add(M+'e2cue4_peach_ice_cream.mp3',s,T(B,134.3)-s,-10,fi=0.3,fo=1.5)        # ice cream to "dangerous"
s=T(B,135.2); d=T(E,8.6)-s; add(M+'e2cue5_the_trail.mp3',s,d,-8,fi=0.3,fo=0.03,ss=64.0-d)    # the cue's own hard stop (src 64.0 s) lands on the laundress line
s=T(E,9.6); add(M+'e2cue3_the_new_cook.mp3',s,T(E,25.81)+0.8-s,-11,fi=0.05,fo=2.0)          # callback: the New Cook's low piano note under "Two houses..." to the name
s=T(B,205.4)-0.5; add(M+'cue2_main_theme_40s.mp3',s,END-s,-8,fi=2.0,fo=4.0,loop=True)
# ambience
add(FX+'bed_bay.mp3',T(A,47.0),T(A,64.8)-T(A,47.0),-24,fi=2,fo=2,loop=True,bus='a')
add(FX+'fx_steps.mp3',T(A,86.2),4,-22,bus='a')
add(FX+'bed_clock.mp3',T(A,170.8),T(A,186.4)-T(A,170.8),-18,fi=1,fo=1.5,loop=True,bus='a')
add(FX+'bed_kitchen.mp3',T(B,73.8),T(B,96.3)-T(B,73.8),-24,fi=1.5,fo=2,loop=True,bus='a')
add(FX+'bed_street.mp3',T(B,174.6),T(E,8.6)-T(B,174.6),-30,fi=2,fo=0.05,loop=True,bus='a')
add(FX+'fx_buggy.mp3',T(B,182.9),8,-26,fi=0.3,fo=2,bus='a')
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
