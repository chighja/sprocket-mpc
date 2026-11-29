# Sprocket factory presets: 6 banks x 12.  program number = bank*12 + slot.
FEET={32:0,16:1,8:2,4:3,2:4}
WAVE={'tri':0,'saw':1,'sqr':2,'wide':3,'narrow':4}
LFO={'tri':0,'saw':1,'sqr':2,'sh':3}
PRIO={'last':0,'low':1,'high':2}
DIV=['1/64','1/32T','1/32','1/16T','1/16','1/8T','1/16D','1/8','1/4T','1/8D','1/4','1/2T','1/4D','1/2','1/2D','1/1','2/1']
STG={2:0,4:1,6:2,8:3,12:4}

def mk(o1=(8,'saw',0,100),o2=(8,'saw',0,0),o3=(8,'saw',0,0),noise=0,drive=0,vel=30,
       cut=1500,res=25,cont=50,kt=33,fenv=(5,350,25,250),aenv=(3,300,80,150),
       lfo=('tri',5,0,0),wheel=(0.5,0),glide=0,legato=True,prio='low',bend=2,poly=False,
       eq=None,ph=None,ch=None,dl=None,vol=-8):
    d={}
    d['kVolume']=vol; d['kMode']=1 if poly else 0; d['kGlide']=0 if poly else glide
    d['kLegato']=1 if legato else 0; d['kMonoPrio']=PRIO[prio]; d['kBendRange']=bend
    for n,o in ((1,o1),(2,o2),(3,o3)):
        d[f'kOsc{n}Range']=FEET[o[0]]; d[f'kOsc{n}Wave']=WAVE[o[1]]; d[f'kOsc{n}Tune']=o[2]; d[f'kOsc{n}Level']=o[3]
    d['kNoise']=noise; d['kDrive']=drive; d['kVelSens']=vel
    d['kCutoff']=cut; d['kEmphasis']=res; d['kContour']=cont; d['kKeyTrack']=kt
    for k,v in zip(('kFAttack','kFDecay','kFSustain','kFRelease'),fenv): d[k]=v
    for k,v in zip(('kAAttack','kADecay','kASustain','kARelease'),aenv): d[k]=v
    d['kLfoShape']=LFO[lfo[0]]; d['kLfoRate']=lfo[1]; d['kLfoPitch']=lfo[2]; d['kLfoFilter']=lfo[3]
    d['kWheelPitch']=wheel[0]; d['kWheelFilter']=wheel[1]
    if eq:
        d['kEqOn']=1
        lf=eq.get('lf',(200,0)); mf=eq.get('mf',(1000,1,0)); hf=eq.get('hf',(6000,0))
        d.update(kEqLowFreq=lf[0],kEqLowGain=lf[1],kEqMidFreq=mf[0],kEqMidQ=mf[1],kEqMidGain=mf[2],kEqHighFreq=hf[0],kEqHighGain=hf[1],kEqOutput=eq.get('out',0))
    if ph:   # rate, depth, center, feedback, stages, mix
        d.update(kPhOn=1,kPhRate=ph[0],kPhDepth=ph[1],kPhCenter=ph[2],kPhFeedback=ph[3],kPhStages=STG[ph[4]],kPhMix=ph[5])
    if ch:   # speed, depth, spread, intensity, mix
        d.update(kChOn=1,kChSpeed=ch[0],kChDepth=ch[1],kChSpread=ch[2],kChIntensity=ch[3],kChMix=ch[4])
    if dl:   # dict: t (ms) or div, fb, mix, hpf, wid, damp, reso, rf, ratio
        d['kDlOn']=1
        if 'div' in dl: d['kDlSync']=1; d['kDlDiv']=DIV.index(dl['div'])
        else: d['kDlTime']=dl.get('t',350)
        d.update(kDlFeedback=dl.get('fb',35),kDlMix=dl.get('mix',30),kDlHpf=dl.get('hpf',100),kDlWidth=dl.get('wid',50),
                 kDlDamp=dl.get('damp',8000),kDlReso=dl.get('reso',0),kDlResoFreq=dl.get('rf',1000),kDlRatio=dl.get('ratio',0))
    return d

BANKS=[]
# ------------------------------------------------------------------ LEAD
BANKS.append(("Lead",[
 ("Sprocket Lead",mk(o1=(8,'saw',0,100),o2=(8,'sqr',5,75),o3=(16,'saw',-6,55),cut=2400,res=30,cont=35,kt=66,fenv=(5,500,55,250),glide=90,wheel=(0.8,0))),
 ("Prime Saw",mk(o2=(8,'saw',7,90),cut=3200,res=20,cont=40,kt=60,fenv=(3,400,60,200),aenv=(3,200,90,180),glide=40,lfo=('tri',5.2,0.15,0),dl=dict(t=330,fb=25,mix=18))),
 ("Square Solo",mk(o1=(8,'sqr',0,100),o2=(8,'sqr',-4,80),o3=(16,'tri',0,40),cut=1800,res=35,cont=50,kt=50,glide=70,dl=dict(div='1/8',fb=30,mix=20))),
 ("Fifth Lead",mk(o2=(8,'saw',700,80),o3=(16,'saw',0,40),cut=2600,res=25,cont=30,kt=55,glide=60,dl=dict(t=400,fb=30,mix=20))),
 ("Screamer",mk(o2=(8,'narrow',4,85),drive=60,cut=3800,res=55,cont=20,kt=70,aenv=(2,250,85,200),glide=30,lfo=('tri',5,0.2,0),wheel=(1,0),dl=dict(t=420,fb=35,mix=25))),
 ("Whistle",mk(o1=(4,'tri',0,100),o2=(4,'tri',3,60),cut=5000,res=10,cont=15,kt=70,fenv=(5,200,80,200),aenv=(20,300,90,250),lfo=('tri',5.5,0.3,0),glide=120,dl=dict(t=380,fb=30,mix=22))),
 ("Pulse Lead",mk(o1=(8,'narrow',0,100),o2=(8,'wide',6,80),cut=2000,res=30,cont=45,kt=50,glide=45,ch=(0.5,40,70,30,35),dl=dict(t=300,fb=25,mix=15))),
 ("Horn Solo",mk(o2=(8,'saw',8,90),o3=(16,'sqr',0,45),cut=1500,res=15,cont=55,kt=45,fenv=(60,400,60,250),aenv=(40,300,90,180),glide=50,lfo=('tri',5,0.1,0),dl=dict(t=350,fb=25,mix=15))),
 ("Octave Up",mk(o2=(4,'saw',0,85),o3=(16,'saw',3,55),cut=2800,res=28,cont=35,kt=60,glide=55,ch=(0.3,30,60,25,30))),
 ("Zing",mk(o2=(2,'sqr',0,50),cut=1200,res=60,cont=75,kt=50,fenv=(2,160,10,120),aenv=(2,300,70,150),glide=25,wheel=(1,0),dl=dict(div='1/16',fb=40,mix=25))),
 ("Soft Flute",mk(o1=(8,'tri',0,100),o2=(4,'tri',4,45),noise=6,cut=2800,res=8,cont=25,kt=70,fenv=(50,300,70,200),aenv=(70,300,92,220),lfo=('tri',5,0.15,0),glide=80,dl=dict(t=450,fb=35,mix=28,hpf=150))),
 ("Stadium Lead",mk(o2=(8,'saw',9,100),o3=(16,'saw',-7,70),drive=15,cut=3000,res=25,cont=40,kt=60,glide=60,ch=(0.4,55,80,40,45),dl=dict(div='1/4D',fb=40,mix=30))),
]))
# ------------------------------------------------------------------ SYNTH
BANKS.append(("Synth",[
 ("Init Saw",mk(o2=(8,'saw',0,70))),
 ("Poly Saw",mk(poly=True,o2=(8,'saw',-8,85),o3=(8,'saw',9,60),cut=1800,res=20,cont=35,kt=50,fenv=(5,500,40,250),aenv=(5,400,85,250),ch=(0.4,50,70,30,40))),
 ("Brass Section",mk(poly=True,o2=(8,'saw',8,100),o3=(16,'sqr',0,45),cut=700,res=12,cont=60,kt=33,fenv=(110,450,55,250),aenv=(45,300,90,140))),
 ("Poly Pulse",mk(poly=True,o1=(8,'narrow',0,100),o2=(8,'wide',5,80),cut=2200,res=25,cont=40,kt=50,aenv=(3,350,70,250),ch=(0.5,40,80,25,35))),
 ("Stab",mk(poly=True,o2=(8,'sqr',6,70),cut=600,res=25,cont=85,kt=60,fenv=(1,220,0,120),aenv=(1,260,0,150),vel=60,dl=dict(div='1/8',fb=35,mix=25))),
 ("Glass Synth",mk(poly=True,o1=(8,'tri',0,100),o2=(4,'saw',3,50),o3=(8,'sqr',0,30),cut=4000,res=20,cont=20,kt=70,aenv=(5,600,60,500),ch=(0.4,40,80,30,35),dl=dict(div='1/8D',fb=35,mix=22))),
 ("Octave Stack",mk(poly=True,o2=(4,'saw',0,80),o3=(16,'saw',0,70),cut=2500,res=20,cont=35,kt=60,aenv=(4,400,80,250))),
 ("Detuned Trio",mk(poly=True,o1=(8,'saw',-12,90),o2=(8,'saw',0,100),o3=(8,'saw',12,90),cut=2000,res=15,cont=30,kt=50,ch=(0.3,60,100,50,50))),
 ("Square Pop",mk(poly=True,o1=(8,'sqr',0,100),o2=(8,'sqr',7,70),cut=1400,res=30,cont=60,kt=50,fenv=(3,200,15,150),aenv=(2,250,40,150))),
 ("Arp Pluck",mk(drive=20,o1=(8,'sqr',0,100),o2=(8,'saw',4,70),cut=900,res=40,cont=70,kt=70,fenv=(1,200,0,100),aenv=(1,260,10,120),vel=60,dl=dict(div='1/8',fb=45,mix=35))),
 ("Chip Pulse",mk(poly=True,o1=(8,'narrow',0,100),o2=(4,'narrow',0,50),cut=6000,res=10,cont=0,kt=0,aenv=(1,120,60,60))),
 ("Fuzz Synth",mk(poly=True,o2=(8,'sqr',3,90),drive=70,cut=1800,res=35,cont=40,kt=50,ph=(0.3,70,700,50,4,40))),
]))
# ------------------------------------------------------------------ KEYS
BANKS.append(("Keys",[
 ("Poly Keys",mk(poly=True,o1=(8,'narrow',0,100),o2=(4,'saw',0,35),cut=900,res=22,cont=70,kt=80,fenv=(3,220,0,200),aenv=(2,480,0,180),vel=90)),
 ("Tine Keys",mk(poly=True,drive=15,o1=(8,'tri',0,100),o2=(4,'tri',0,40),cut=2200,res=10,cont=40,kt=80,fenv=(2,500,0,200),aenv=(2,900,0,250),vel=100,ch=(0.5,30,80,20,35))),
 ("Clav",mk(poly=True,o1=(8,'narrow',0,100),o2=(8,'saw',0,40),cut=1600,res=20,cont=60,kt=100,fenv=(1,180,0,60),aenv=(1,260,0,60),vel=100)),
 ("Harpsi",mk(poly=True,o1=(8,'narrow',0,100),o2=(4,'narrow',0,70),cut=3500,res=15,cont=30,kt=70,aenv=(1,500,0,200),vel=70)),
 ("Drawbar Tri",mk(poly=True,o1=(8,'tri',0,100),o2=(4,'tri',0,70),o3=(16,'tri',0,60),cut=6000,res=0,cont=0,kt=0,aenv=(5,100,95,60),ch=(1.0,40,80,30,45))),
 ("Pluck Keys",mk(poly=True,cut=500,res=25,cont=80,kt=70,fenv=(1,200,0,150),aenv=(1,300,0,150))),
 ("Marimba",mk(poly=True,o1=(8,'tri',0,100),o2=(4,'tri',0,40),cut=1800,res=10,cont=70,kt=80,fenv=(1,150,0,100),aenv=(1,350,0,100),vel=90)),
 ("Wurly Bark",mk(poly=True,o1=(8,'sqr',0,100),o2=(8,'saw',0,30),drive=30,cut=1100,res=15,cont=45,kt=70,aenv=(2,700,0,200),ph=(0.4,50,600,30,4,40))),
 ("Bell Keys",mk(poly=True,o1=(8,'tri',0,100),o2=(2,'tri',0,50),o3=(4,'tri',700,25),cut=7000,res=5,cont=10,kt=80,aenv=(1,1200,0,400),dl=dict(div='1/4',fb=30,mix=25))),
 ("Muted Keys",mk(poly=True,o1=(8,"narrow",0,100),cut=800,res=15,cont=40,kt=60,fenv=(1,220,0,100),aenv=(1,320,0,100))),
 ("Chorus Keys",mk(poly=True,o1=(8,'tri',0,100),o2=(8,'saw',0,30),cut=1500,res=8,cont=35,kt=70,fenv=(2,600,10,250),aenv=(2,1000,10,300),ch=(0.4,45,100,25,50))),
 ("Stab Piano",mk(poly=True,o2=(8,'sqr',4,60),cut=1200,res=15,cont=60,kt=70,fenv=(1,300,0,150),aenv=(1,500,0,150),vel=80,dl=dict(t=260,fb=20,mix=12))),
]))
# ------------------------------------------------------------------ PAD
BANKS.append(("Pad",[
 ("Poly Pad",mk(poly=True,o2=(8,'tri',-9,85),o3=(8,'saw',11,60),cut=1100,res=15,cont=30,fenv=(700,1600,55,900),aenv=(650,900,90,1300),lfo=('tri',0.4,0,15))),
 ("Warm Strings",mk(poly=True,o1=(8,'saw',-8,90),o2=(8,'saw',8,90),o3=(8,'saw',0,60),cut=1500,res=8,cont=25,kt=50,fenv=(400,1200,60,800),aenv=(450,700,92,900),ch=(0.3,60,100,40,55))),
 ("Glass Pad",mk(poly=True,o1=(8,'tri',0,100),o2=(4,'tri',5,60),o3=(2,'saw',0,25),cut=5000,res=10,cont=15,kt=60,aenv=(900,800,90,1400),dl=dict(div='1/4',fb=45,mix=30,hpf=200,damp=5000))),
 ("Slow Swell",mk(poly=True,o2=(8,'saw',-10,90),cut=500,res=20,cont=60,kt=40,fenv=(1600,1500,70,1200),aenv=(1400,800,95,1500),lfo=('tri',0.3,0,10))),
 ("Ahh Pad",mk(poly=True,o1=(8,'sqr',0,80),o2=(8,'wide',6,80),o3=(16,'tri',0,50),cut=1100,res=30,cont=20,aenv=(700,600,92,1100),ph=(0.2,60,500,40,6,45))),
 ("Space Drift",mk(poly=True,o2=(8,'saw',7,85),o3=(8,'saw',-7,85),cut=900,res=20,cont=30,aenv=(900,700,92,1500),lfo=('tri',0.15,0,25),dl=dict(t=700,fb=50,mix=40,hpf=250,damp=4000),ph=(0.08,60,700,40,4,35))),
 ("Pulse Pad",mk(poly=True,o1=(8,'narrow',0,100),o2=(8,'wide',7,90),cut=1800,res=15,cont=25,aenv=(500,600,90,1000),ch=(0.4,70,100,50,55))),
 ("Dark Pad",mk(poly=True,o1=(16,'saw',0,100),o2=(8,'saw',-6,70),cut=400,res=20,cont=40,fenv=(900,1500,55,1200),aenv=(900,800,92,1500))),
 ("Airy Pad",mk(poly=True,o1=(8,'tri',0,100),o2=(4,'saw',12,40),noise=8,cut=3500,res=10,cont=20,aenv=(1000,700,90,1400),ch=(0.35,50,100,30,45))),
 ("Fifth Pad",mk(poly=True,o2=(8,'saw',700,85),o3=(16,'saw',0,60),cut=1300,res=15,cont=30,fenv=(600,1200,60,900),aenv=(800,700,92,1200),ch=(0.3,40,80,30,35))),
 ("Phase Pad",mk(poly=True,o2=(8,'saw',-8,90),cut=1600,res=10,cont=25,aenv=(700,700,92,1200),ph=(0.15,80,900,60,8,55),ch=(0.3,30,80,25,25))),
 ("Frozen Hall",mk(poly=True,o2=(8,'tri',6,80),cut=2000,res=10,cont=20,aenv=(1800,1000,95,2500),dl=dict(div='1/2',fb=60,mix=45,hpf=300,damp=3500),ch=(0.3,50,100,30,35))),
]))
# ------------------------------------------------------------------ BASS
BANKS.append(("Bass",[
 ("Fat Bass",mk(o1=(16,'saw',0,100),o2=(16,'saw',7,90),o3=(32,'sqr',0,70),cut=380,res=35,cont=65,kt=40,fenv=(5,260,10,250),aenv=(3,400,85,90),drive=25,glide=40)),
 ("Sub Pulse",mk(o1=(16,'sqr',0,100),o2=(32,'tri',0,80),cut=500,res=20,cont=40,kt=30,aenv=(2,300,90,100))),
 ("Rubber Bass",mk(o1=(16,'saw',0,100),o2=(16,'sqr',5,80),cut=300,res=45,cont=75,kt=40,fenv=(2,200,5,120),aenv=(2,300,70,100),drive=15,glide=30)),
 ("Acid Squelch",mk(o1=(16,'saw',0,100),cut=250,res=75,cont=90,kt=20,fenv=(1,180,0,100),aenv=(1,200,70,80),glide=60,dl=dict(div='1/8D',fb=35,mix=22,hpf=150))),
 ("Moog Low",mk(o1=(16,'saw',0,100),o2=(16,'sqr',-4,70),o3=(32,'saw',0,60),cut=450,res=30,cont=55,kt=40,fenv=(3,300,25,250),aenv=(3,300,85,100))),
 ("Pluck Bass",mk(o1=(16,'sqr',0,100),o2=(16,'saw',0,60),cut=650,res=30,cont=60,kt=50,fenv=(1,200,0,80),aenv=(1,320,10,100))),
 ("Growl",mk(o1=(16,'saw',0,100),o2=(16,'saw',9,90),drive=45,cut=600,res=55,cont=50,kt=30,lfo=('tri',4,0,30),aenv=(2,300,85,100))),
 ("Round Sub",mk(o1=(32,'tri',0,100),o2=(16,'tri',0,70),cut=700,res=5,cont=0,kt=0,aenv=(3,300,90,100))),
 ("Wide Bass",mk(o1=(16,'saw',-8,100),o2=(16,'saw',8,100),o3=(32,'tri',0,70),cut=600,res=25,cont=40,kt=40,ch=(0.3,40,100,30,30))),
 ("Funk Bass",mk(o1=(16,'narrow',0,100),o2=(16,'saw',0,70),cut=400,res=40,cont=80,kt=60,fenv=(1,120,15,100),aenv=(1,180,60,80),vel=90)),
 ("Dirty Drive",mk(o1=(16,'saw',0,100),o2=(16,'sqr',0,80),drive=80,cut=700,res=35,cont=40,kt=30,aenv=(2,300,85,100))),
 ("Octave Bass",mk(o1=(16,'saw',0,100),o2=(32,'saw',0,90),o3=(8,'saw',0,40),cut=500,res=25,cont=60,kt=40,fenv=(3,250,20,200),aenv=(3,300,85,100),glide=20)),
]))
# ------------------------------------------------------------------ MOTION
BANKS.append(("Motion",[
 ("Wobble",mk(o1=(16,'saw',0,100),o2=(16,'sqr',9,80),cut=420,res=60,cont=10,kt=33,fenv=(5,350,80,250),lfo=('tri',4,0,70),drive=20,glide=25)),
 ("Zap",mk(o1=(8,'sqr',0,100),o2=(8,'saw',400,60),noise=30,cut=300,res=78,cont=95,kt=20,fenv=(5,160,0,250),aenv=(3,220,0,80),vel=60)),
 ("Tremolo Lead",mk(o2=(8,'saw',6,80),cut=1400,res=30,cont=30,lfo=('tri',7,0,80),glide=40,dl=dict(t=380,fb=30,mix=20))),
 ("Slow Sweep",mk(poly=True,o2=(8,'saw',-9,85),cut=700,res=40,cont=20,aenv=(500,700,92,900),lfo=('tri',0.2,0,70),ph=(0.1,50,600,40,4,30))),
 ("Phaser Keys",mk(poly=True,o2=(8,'saw',0,0),o1=(8,'saw',0,100),cut=2500,res=15,cont=30,fenv=(3,400,20,250),aenv=(3,500,50,300),ph=(0.3,85,800,60,8,60))),
 ("S&H Burble",mk(o2=(8,'sqr',5,70),cut=900,res=50,cont=20,lfo=('sh',6,0,80),aenv=(2,300,90,100),dl=dict(div='1/8',fb=40,mix=25))),
 ("Siren",mk(o2=(8,'saw',0,0),cut=3000,res=15,cont=0,lfo=('saw',1.5,8,0),aenv=(10,300,90,200))),
 ("Pulsar",mk(poly=True,o1=(8,'saw',0,100),o2=(8,'saw',7,70),cut=600,res=40,cont=10,lfo=('sqr',4,0,90),aenv=(10,400,90,300),ch=(0.5,40,80,30,30))),
 ("Vibrato Strings",mk(poly=True,o1=(8,'saw',-7,90),o2=(8,'saw',7,90),cut=1800,res=8,cont=20,aenv=(300,600,92,700),lfo=('tri',5.5,0.4,0),ch=(0.4,50,100,35,45))),
 ("Echo Machine",mk(o2=(8,'saw',5,80),cut=1800,res=30,cont=45,dl=dict(div='1/4D',fb=65,mix=45,reso=40,rf=1500,damp=5000,wid=100))),
 ("Chorus Sweep",mk(poly=True,o2=(8,'saw',-6,90),o3=(8,'saw',6,80),cut=1600,res=15,cont=25,aenv=(400,600,92,900),ch=(1.0,100,100,60,60),ph=(0.2,60,700,45,6,35))),
 ("Robot",mk(o1=(8,'sqr',0,100),o2=(8,'saw',7,60),cut=1800,res=40,cont=30,aenv=(2,300,90,150),ph=(3.5,90,900,80,12,70),glide=20)),
]))
assert len(BANKS)==6 and all(len(b[1])==12 for b in BANKS)
