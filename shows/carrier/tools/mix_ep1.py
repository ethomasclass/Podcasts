import subprocess, sys, json, bisect
import os
HERE=os.path.dirname(os.path.abspath(__file__)); SH=os.path.join(HERE,'..')
S=os.path.join(SH,'audio','voice')+'/'; FX=os.path.join(SH,'sfx')+'/'; M=os.path.join(SH,'music')+'/'
cues={'cue1':M+'cue1_the_fever.mp3','cue2':M+'cue2_main_theme_40s.mp3','cue3':M+'cue3_summer_of_firsts.mp3','cue4':M+'cue4_climbing_fever.mp3','cue5':M+'cue5_poison_squad.mp3','cue6':M+'cue6_they_lived.mp3'}
OUT=sys.argv[1]
# ---- composite voice v3: (file, a, b) -- all cut points verified by ASR
chunks=[('partA2.mp3',0,53.40),('partA2.mp3',55.9,220.4),('voiceB.mp3',216.4,279.45),('patchB.mp3',0,12.2),
 ('patchC.mp3',0,3.95),('voiceB.mp3',294.95,301.5),('patchC.mp3',5.1,23.0),('voiceB.mp3',319.4,328.75),
 ('patchB.mp3',17.0,31.3),('patchC.mp3',23.6,37.95),('patchB.mp3',44.95,48.6),('voiceB.mp3',359.9,376.85),
 ('patchC.mp3',38.0,45.6),('patchB.mp3',48.6,80.7),('plug.mp3',0,13.35)]
GAIN={'patchB.mp3':-1.1,'patchC.mp3':-0.4,'plug.mp3':-1.6}
pos=[];t=0
for f,a_,b_ in chunks: pos.append(t); t+=b_-a_
VEND=t
def C(f,x):
    for k,(g,a_,b_) in enumerate(chunks):
        if g==f and a_<=x<=b_: return pos[k]+x-a_
    return None
A=[(0.25,'partA2.mp3',0.0),(37.60,'partA2.mp3',38.70),(40.10,'partA2.mp3',41.50),(55.30,'partA2.mp3',56.95),(58.90,'partA2.mp3',60.70),
(61.25,'partA2.mp3',62.85),(78.40,'partA2.mp3',81.20),(81.0,'partA2.mp3',83.90),(106.2,'partA2.mp3',110.75),(121.65,'partA2.mp3',127.30),
(152.5,'partA2.mp3',159.10),(153.65,'partA2.mp3',160.20),(157.3,'partA2.mp3',163.85),(179.45,'partA2.mp3',186.20),(189.9,'partA2.mp3',196.55),
(203.65,'partA2.mp3',210.15),(213.6,'partA2.mp3',218.75),
(279.75,'patchB.mp3',0.0),(287.63,'patchB.mp3',8.95),(291.0,'patchC.mp3',0.0),(301.85,'patchC.mp3',5.44),(316.0,'patchC.mp3',19.4),(318.3,'patchC.mp3',22.5),
(329.1,'patchB.mp3',17.4),(334.25,'patchB.mp3',21.8),(336.5,'patchB.mp3',23.65),(342.1,'patchB.mp3',28.95),(344.45,'patchC.mp3',23.92),(356.5,'patchC.mp3',37.68),
(357.25,'patchB.mp3',45.6),(359.75,'patchB.mp3',48.0),(377.25,'patchC.mp3',38.2),(384.2,'patchC.mp3',45.5),(385.1,'patchB.mp3',49.45),(389.85,'patchB.mp3',54.15),
(393.85,'patchB.mp3',57.0),(409.45,'patchB.mp3',72.1),(412.8,'patchB.mp3',75.0),(419.7,'plug.mp3',0.16),(421.8,'plug.mp3',2.3)]
for f,a_,b_ in chunks:
    if f=='voiceB.mp3': A+=[(a_,f,a_),(b_,f,b_)]
anc=sorted((o,C(f,x)) for o,f,x in A)
for o,n in anc: assert n is not None,(o,)
_a=[anc[0]]
for o,n in anc[1:]:
    if n>_a[-1][1]+0.01 and o>_a[-1][0]: _a.append((o,n))
    else: print('skip anchor',o,n)
anc=_a
def vmap(v):
    xs=[a for a,_ in anc]; i=bisect.bisect_right(xs,v)-1; i=max(0,min(i,len(anc)-2))
    (x0,y0),(x1,y1)=anc[i],anc[i+1]; return y0+(v-x0)*(y1-y0)/(x1-x0)
oseg=[(0,39.6,2.0),(39.6,59.6,45.6),(59.6,421.86,75.6)]
c1=C('partA2.mp3',40.6); c2=C('partA2.mp3',61.8)
nseg=[(0,c1,2.0),(c1,c2,2.0+c1+4.0),(c2,VEND,2.0+c1+4.0+(c2-c1)+10.0)]
def T(t):
    for (a_,b_,o),(na,nb,no) in zip(oseg,nseg):
        if o<=t<=o+b_-a_: return no+vmap(a_+t-o)-na
    prev=None
    for (a_,b_,o),(na,nb,no) in zip(oseg,nseg):
        if t>o+b_-a_: prev=(o+b_-a_, no+nb-na)
    if prev is None: return t
    return prev[1]+(t-prev[0])
END=round(nseg[2][2]+VEND-nseg[2][0]+4.5,2)
print('voice len',round(VEND,2),'END',round(END,2))
# voice composite + timeline
fc=[];ins=[]
for k,(f,a,b) in enumerate(chunks):
    ins+=['-i',S+f]; fc.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=mono,atrim={a}:{b},asetpts=PTS-STARTPTS,volume={GAIN.get(f,0)}dB,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03}:d=0.03[c{k}]")
fc.append(''.join(f'[c{k}]' for k in range(len(chunks)))+f"concat=n={len(chunks)}:v=0:a=1[vc]")
fc.append("[vc]asplit=3[a][b][c]")
for i,(x,(na,nb,no)) in enumerate(zip('abc',nseg)):
    fc.append(f"[{x}]atrim={na}:{nb},asetpts=PTS-STARTPTS,adelay={int(no*1000)}:all=1[v{i}]")
fc.append(f"[v0][v1][v2]amix=inputs=3:normalize=0:duration=longest,aformat=channel_layouts=stereo,apad=whole_dur={END}[out]")
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error']+ins+['-filter_complex',';'.join(fc),'-map','[out]','/tmp/carrier_ep1_voice_timeline.wav'],check=True)
L=[]
def add(f,start,dur,gain,fi=0.05,fo=0.05,loop=False,bus='m',tin=0,span=True):
    s=T(start); d=(T(start+dur)-s) if span else dur
    L.append(dict(f=f,start=s,dur=d,gain=gain,fi=fi,fo=fo,loop=loop,bus=bus,tin=tin))
add(cues['cue1'],0,44.6,-10,fi=1.5,fo=4.0,span=False)
add(cues['cue2'],60.4,15.2,-4,fi=0.5,fo=3.0,span=False)
add(cues['cue3'],76.8,168.6-76.8,-6,fi=1.0,fo=0.03)
add(cues['cue4'],173.0,229.9-173.0,-8,fi=1.5,fo=0.03)
add(cues['cue5'],239.6,298.5-239.6,-6,fi=0.05,fo=2.8)
add(cues['cue6'],354.5,408.5-354.5,-10,fi=1.5,fo=2.7)
add(cues['cue2'],409.4,0,-8,fi=2.0,fo=4.0,span=False,loop=True); L[-1]['dur']=END-L[-1]['start']
add(FX+'fx_door.mp3',41.4,4,-8,bus='a',span=False)
add(FX+'fx_gulls.mp3',42.4,10,-14,fi=1,fo=3,bus='a',span=False)
add(FX+'bed_bay.mp3',42.0,60.4-42.0,-18,fi=1.5,fo=2,loop=True,bus='a')
add(FX+'bed_bay.mp3',76.8,168.6-76.8,-22,fi=2,fo=0.03,loop=True,bus='a')
add(FX+'fx_rigging.mp3',90,15,-24,fi=2,fo=3,bus='a',span=False)
add(FX+'bed_clock.mp3',168.6,230.0-168.6,-16,fi=0.05,fo=1.0,loop=True,bus='a')
add(FX+'bed_night.mp3',230.0,239.5-230.0,-12,fi=2.5,fo=0.3,loop=True,bus='a')
add(FX+'bed_kitchen.mp3',295.0,302.5-295.0,-20,fi=1.5,fo=1.5,loop=True,bus='a')
add(FX+'fx_buggy.mp3',306.2,8,-24,fi=0.3,fo=2,bus='a',span=False)
add(FX+'fx_cloth.mp3',339.0,5,-22,bus='a',span=False)
add(FX+'bed_street.mp3',373.0,404.5-373.0,-30,fi=2,fo=2,loop=True,bus='a')
add(FX+'fx_trolley.mp3',381.5,4,-24,bus='a',span=False)
add(FX+'fx_foghorn.mp3',28.0,8,-20,fi=0.5,fo=2,bus='a',span=False)
for l in L: print(l['f'].split('/')[-1][:28].ljust(28),round(l['start'],2),round(l['dur'],2))
inputs=['-i','/tmp/carrier_ep1_voice_timeline.wav']; n_in=1; fl=[]
fl.append("[0:a]loudnorm=I=-17:TP=-2:LRA=9,apad=whole_dur=%s[vx]"%END)
fl.append("[vx]asplit=3[voice][key1][key2]")
buses={'m':[],'a':[]}
for k,l in enumerate(L):
    idx=n_in; n_in+=1
    if l['loop']: inputs+=['-stream_loop','-1']
    inputs+=['-i',l['f']]
    d=l['dur']; fo_st=max(0,d-l['fo'])
    fl.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,atrim={l['tin']}:{l['tin']+d},asetpts=PTS-STARTPTS,afade=t=in:d={l['fi']},afade=t=out:st={fo_st}:d={l['fo']},volume={l['gain']}dB,adelay={int(l['start']*1000)}:all=1[l{k}]")
    buses[l['bus']].append(f"[l{k}]")
for b in buses:
    fl.append(''.join(buses[b])+f"amix=inputs={len(buses[b])}:normalize=0:duration=longest,apad=whole_dur={END}[{b}raw]")
fl.append("[mraw][key1]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=600:makeup=1[mduck]")
fl.append("[araw][key2]sidechaincompress=threshold=0.02:ratio=2.5:attack=60:release=800:makeup=1[aduck]")
fl.append(f"[voice][mduck][aduck]amix=inputs=3:normalize=0:duration=longest,atrim=0:{END},alimiter=limit=0.89,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
cmd=['ffmpeg','-y','-hide_banner','-loglevel','error']+inputs+['-filter_complex',';'.join(fl),'-map','[out]','-ar','44100','-b:a','192k',OUT]
r=subprocess.run(cmd); print('rc',r.returncode)
