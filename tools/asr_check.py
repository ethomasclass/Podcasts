import sys,subprocess,numpy as np,sherpa_onnx
import os
M=os.environ.get('WHISPER_DIR',os.path.expanduser('~/asr/sherpa-onnx-whisper-tiny.en'))+'/tiny.en-'
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M+'encoder.int8.onnx',decoder=M+'decoder.int8.onnx',tokens=M+'tokens.txt',num_threads=4)
f,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
pcm=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
x=np.frombuffer(pcm,np.int16).astype(np.float32)/32768
# split at silences
fr=int(0.05*16000); e=np.array([np.sqrt(np.mean(x[i:i+fr]**2)+1e-12) for i in range(0,len(x)-fr,fr)])
sil=20*np.log10(e)<-40
segs=[];start=None;run=0
for i,s in enumerate(sil):
    if not s:
        if start is None: start=i
        run=0
    else:
        run+=1
        if start is not None and run>=7: segs.append((start,i-run+1));start=None
if start is not None: segs.append((start,len(sil)))
for s,t in segs:
    if t-s<3: continue
    st=rec.create_stream(); st.accept_waveform(16000,x[s*fr:t*fr]); rec.decode_stream(st)
    print(f"{a+s*0.05:7.2f}-{a+t*0.05:7.2f} {st.result.text.strip()}")
