from pathlib import Path
import math, re, subprocess, wave
import numpy as np
from xunyou_render import ff

music=Path('Film-Xunyou/R4/music')
repo=music/'VSCO'
rate=48000
rng=np.random.default_rng(1977)
track=np.zeros((60*rate,2),'f')
instruments={'horn':'F Horn','tbn':'Tenor Trombone','trp':'Trumpet','bass':'Tuba','vc':'Cello Section','va':'Viola Section','vn':'Violin Section','fl':'Flute'}
pan={'horn':-.28,'tbn':.32,'trp':.12,'bass':.18,'vc':.43,'va':.1,'vn':-.5,'fl':-.08}
library={}
for inst,dirname in instruments.items():
    for p in sorted(repo.rglob('*.wav')):
        if dirname not in p.parts:continue
        pitch=re.search(r'_([ADEG])(\d)_',p.name)
        midi=24+12*int(pitch[2])+dict(A=9,D=2,E=4,G=7)[pitch[1]]
        library.setdefault(inst,{}).setdefault(midi,[]).append(p)
cache={}
def sound(p):
    if p not in cache:
        data=subprocess.check_output([ff,'-v','error','-i',str(p),'-f','f32le','-ac','1','-ar',str(rate),'-'])
        x=np.frombuffer(data,dtype='<f4');x=x-x.mean()
        onset=np.flatnonzero(abs(x)>.03*np.max(abs(x)))[0]
        x=x[max(0,onset-600):]
        cache[p]=x/max(.00001,np.sqrt(np.mean(x[:rate]**2)))
    return cache[p]
def put(x,at,dur,vol,balance,step=1,attack=.05,release=.21,rise=0):
    idx=max(0,round(at*rate));n=min(round((dur+release)*rate),int((len(x)-2)/step),len(track)-idx)
    if n<=0:return
    pos=np.arange(n)*step;j=pos.astype(int);t=pos/(rate*step)
    y=x[j]+(x[j+1]-x[j])*(pos-j)
    env=np.minimum(1,t/attack)*np.minimum(1,(n/rate-t)/release)
    y*=vol*env*(1+rise*(t/dur-.5))
    track[idx:idx+n]+=y[:,None]*np.sqrt([1-balance,1+balance])
def play(inst,t,midi,dur,level,rise=.18):
    bank=library[inst];key=min(bank,key=lambda k:abs(k-midi))
    p=bank[key][-1 if level>.23 else 0]
    ratio=2**((midi-key+rng.normal(0,.016))/12)
    put(sound(p),t+rng.uniform(-.016,.016),dur,level,pan[inst],ratio,.047 if dur>.5 else .018,min(.28,dur*.4),rise)
def drum(name,at,dur,volume,step=1,env=0):
    p=next(repo.rglob(name+'*.wav'))
    put(sound(p),at,dur,volume,0,step,.002,.32,env)

# Open D and A, with a two-bar answer in the upper winds. Allow the arch to go quiet.
chords=[(0,3,38,57,64),(3,3,35,54,62),(6,2,31,55,62),(8,2,33,57,64),
 (10,3,38,54,69),(13,2,31,59,67),(15,2,33,57,64),(17,4,35,54,62),(21,3,33,52,64),
 (24,3,38,57,66),(27,3,31,55,62),(30,3,35,54,62),(33,2,33,57,64),
 (35,3,38,54,69),(38,3,31,59,67),(41,3,35,54,62),(44,3,33,57,64),
 (47,2,31,55,67),(49,2,33,57,64),(51,2,35,59,66),(53,1,33,57,64),
 (54,2,38,57,66),(56,1,31,59,67),(57,2.6,38,57,66)]
for at,d,root,third,top in chords:
    level=.53 if at<10 else .73 if at<17 else .29 if at<24 else .88 if at<41 else .67 if at<47 else 1.15
    for name,note,v in [('vc',root+12,.19),('va',third,.12),('vn',top,.105)]:
        play(name,at,note,d-.08,v*level,.65)
    if at>=24 or at in (0,10,13,15):
        play('bass',at,root,d-.14,.19*level)
        play('horn',at,root+24,d-.19,.133*level)
    if at>=47 or at==24:
        play('tbn',at,root+12,d-.14,.19*level)
        play('vn',at,third+12,d-.09,.15*level,.6)
    if 24<=at<41 or 44<=at<57:
        for k in range(d*2):play('vc',at+.5*k,root+12+(7 if k%4==3 else 0),.32,level*(.155 if k%2==0 else .084))
def phrase(inst,at,notes,volume):
    for n,d in notes:
        play(inst,at,n,d-.045,volume);at+=d
theme=[(62,1.5),(64,.5),(66,1),(69,1.5),(66,.5),(64,1)]
phrase('horn',.12,theme,.23)
phrase('fl',6,[(76,1),(78,1),(81,1.5),(76,.5)],.14)
phrase('vn',10,[(74,2),(76,.5),(78,.5),(83,1.5),(81,.5),(76,2)],.21)
phrase('fl',18,[(69,1.6),(74,1.4)],.085)
phrase('horn',24,theme,.32)
phrase('fl',30,[(71,.5),(74,1),(76,.5),(78,1),(76,.5),(74,.5),(69,1)],.2)
phrase('vn',35,[(74,1),(76,1),(78,1),(81,2),(78,1)],.23)
phrase('horn',41,[(59,2),(62,1),(64,2),(69,1)],.23)
rise=[(67,1.5),(69,.5),(69,1),(71,1),(74,2),(76,1),(78,2),(76,1),(74,2.5)]
phrase('trp',47,rise,.265);phrase('horn',47,[(n-12,d) for n,d in rise],.34)
phrase('vn',47,rise,.25)
for t in (0,10,24,27,35,38,41,47,49,51,54,57):
    drum('BDrumNewhit_v7' if t>=47 else 'BDrumNewhit_v5',t,2,.47 if t>=47 else .32,.9)
for t in (13,15,23.5,26.5,29,34,37.5,40,44,45,46,48.5,50,52,53,53.5,55.5,56.5):
    drum('Timpani3_Hit',t,1.15,.19,.97)
for t in (21.6,45,52.5):drum('Timpani1_Roll',t,1.5,.115,1,1.3)
for t in (5.8,29.8,53.7):drum('BellTree_Stroke',t,2,.039,.87)
for ch in range(2):
    t=np.arange(rate*2)/rate
    ir=rng.normal(size=len(t))*np.exp(-3.7*t)*(t>.032)
    ir*=.29/np.linalg.norm(ir)
    length=2**22
    track[:,ch]+=np.fft.irfft(np.fft.rfft(track[:,ch],length)*np.fft.rfft(ir,length),length)[:len(track)]
track[-rate*2:]*=np.cos(np.linspace(0,math.pi/2,rate*2))[:,None]**2
track=np.tanh(track/(track.std()*3.65))*.59
assert np.isfinite(track).all()
with wave.open(str(music/'Axis.wav'),'wb') as out:
    out.setparams((2,2,rate,0,'NONE',''));out.writeframes((track*32767).astype('<i2').tobytes())
print('SCORE',len(cache),len(track),track.std(axis=0),abs(track).max(),flush=True)
(music/'sources.txt').write_text('VSCO 2 CE, CC0 1.0, sgossner/VSCO-2-CE @ 440300901dfe9275fd84e0b7763af1f8443ae62e\n'+'\n'.join(str(p.relative_to(repo)) for p in sorted(cache)),encoding='utf8')
subprocess.run([ff,'-hide_banner','-i',str(music/'Axis.wav'),'-af','ebur128=peak=true','-f','null','-'],check=True)
