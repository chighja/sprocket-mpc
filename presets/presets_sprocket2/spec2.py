import sys; sys.path.insert(0,"/home/claude/work/presets")
import spec as S
def mk(**k):
    k.setdefault('prio','last')
    if 'glide' in k: assert k['glide']<=4,k
    return S.mk(**k)
CH=(0.4,45,70,35,45); CH2=(0.7,35,80,40,40)
def M(**k): return mk(**{**dict(vel=35,fenv=(5,400,40,250),aenv=(3,300,85,180)),**k})
def LDR(**k): return M(**{**dict(o1=(8,'saw',0,100),o2=(8,'saw',7,90),o3=(16,'saw',-7,60),cut=3000,res=25,cont=40,kt=66,glide=2,wheel=(1,0),lfo=('tri',5.5,0.12,0),dl=dict(t=330,fb=22,mix=16)),**k})
def BAS(**k): return M(**{**dict(o1=(16,'saw',0,100),o2=(16,'saw',5,90),o3=(32,'saw',-5,70),cut=600,res=25,cont=55,kt=40,vel=50,fenv=(2,300,15,150),aenv=(2,250,85,100),legato=False),**k})
def PLY(**k): return M(**{**dict(poly=True,o1=(8,'saw',0,100),o2=(8,'saw',9,90),o3=(16,'saw',-9,50),cut=1800,res=15,cont=25,kt=70,fenv=(400,900,60,700),aenv=(300,500,85,900),ch=CH2),**k})
def KEY(**k): return M(**{**dict(poly=True,o1=(8,'sqr',0,100),o2=(8,'tri',5,60),o3=(8,'saw',0,0),cut=1800,res=10,cont=45,kt=80,vel=65,fenv=(1,400,10,250),aenv=(1,900,0,250),ch=CH),**k})
def MOT(**k): return M(**{**dict(o1=(8,'saw',0,100),o2=(8,'saw',7,80),o3=(8,'saw',0,0),cut=1500,res=40,cont=25,fenv=(10,500,50,300),aenv=(8,400,85,300)),**k})
B=[]
B.append(("Lead",[
 ("Rock Solo",LDR(glide=2.5,dl=dict(t=330,fb=22,mix=16))),
 ("Prog Lead",LDR(o3=(8,'saw',-12,70),cut=4200,res=20,glide=3.5,bend=12,fenv=(3,500,70,250),dl=dict(t=380,fb=30,mix=20))),
 ("Fifths Lead",LDR(o2=(8,'saw',700,90),o3=(8,'saw',0,0),cut=3500)),
 ("Octave Lead",LDR(o2=(4,'saw',0,80),o3=(16,'saw',0,70),cut=3800)),
 ("Square Lead",LDR(o1=(8,'sqr',0,100),o2=(8,'sqr',6,90),o3=(16,'sqr',0,50),cut=2600,res=20)),
 ("Narrow Pulse",LDR(o1=(8,'narrow',0,100),o2=(8,'narrow',8,80),o3=(8,'saw',0,0),cut=2200,res=28)),
 ("Flute",M(o1=(8,'tri',0,100),o2=(4,'tri',0,45),o3=(8,'saw',0,0),noise=5,cut=2400,res=5,cont=20,kt=80,aenv=(45,300,90,150),fenv=(30,400,70,200),glide=1,lfo=('tri',5,0.18,0),wheel=(1,0),ch=CH,dl=dict(t=330,fb=20,mix=14))),
 ("Oboe",M(o1=(8,'narrow',0,100),o2=(8,'saw',3,60),o3=(8,'saw',0,0),cut=1500,res=40,cont=30,kt=75,aenv=(25,300,90,150),fenv=(20,400,60,200),glide=1,lfo=('tri',5.3,0.15,0))),
 ("Bagpipe",M(o1=(8,'wide',0,100),o2=(8,'wide',4,100),o3=(16,'wide',0,60),cut=1800,res=35,cont=5,kt=50,fenv=(5,100,100,100),aenv=(10,100,100,60),glide=0.5)),
 ("Trumpet",LDR(o1=(8,'saw',0,100),o2=(8,'saw',4,80),o3=(8,'saw',0,0),cut=1400,res=15,cont=50,fenv=(70,400,60,200),aenv=(40,300,90,150),glide=1,lfo=('tri',5.5,0.1,0))),
 ("Cry Lead",LDR(cut=1500,res=55,cont=65,fenv=(8,800,40,300),glide=3,dl=dict(t=360,fb=30,mix=20))),
 ("Vibrato Solo",LDR(o3=(8,'saw',0,0),cut=2800,res=18,glide=1.5,lfo=('tri',5.8,0.35,0),wheel=(2,0))),
]))
B.append(("Synth",[
 ("Mini Brass",M(o1=(8,'saw',0,100),o2=(8,'saw',6,90),o3=(16,'saw',0,60),cut=1100,res=15,cont=55,kt=60,fenv=(60,500,60,200),aenv=(40,300,90,180),dl=dict(t=330,fb=20,mix=12))),
 ("Fat Brass",M(o1=(8,'saw',0,100),o2=(8,'saw',8,100),o3=(16,'saw',-8,80),cut=1300,res=15,cont=60,fenv=(50,600,55,200),aenv=(30,300,90,180),ch=CH)),
 ("Soft Horn",M(o1=(8,'tri',0,100),o2=(8,'saw',4,60),o3=(8,'saw',0,0),cut=900,res=8,cont=35,fenv=(90,500,60,250),aenv=(70,300,90,250))),
 ("Bassoon",M(o1=(16,'narrow',0,100),o2=(8,'saw',0,60),o3=(16,'saw',5,50),cut=700,res=25,cont=35,kt=60,aenv=(25,300,90,150))),
 ("Clarinet",M(o1=(8,'sqr',0,100),o2=(8,'sqr',0,0),o3=(16,'sqr',0,40),cut=1500,res=10,cont=20,kt=70,aenv=(20,300,90,150),fenv=(20,300,80,150))),
 ("English Horn",M(o1=(8,'narrow',0,100),o2=(8,'tri',4,70),o3=(8,'saw',0,0),cut=1200,res=30,cont=40,kt=70,aenv=(35,300,90,200),glide=1)),
 ("Cello",M(o1=(16,'saw',0,100),o2=(8,'saw',6,70),o3=(8,'saw',0,0),cut=1200,res=12,cont=35,fenv=(120,600,70,300),aenv=(100,300,90,300),lfo=('tri',5.2,0.15,0),ch=CH)),
 ("Violin Lead",M(o1=(8,'saw',0,100),o2=(8,'saw',5,80),o3=(8,'saw',0,0),cut=3000,res=10,cont=30,kt=80,fenv=(60,500,70,250),aenv=(50,300,90,250),glide=1,lfo=('tri',5.6,0.3,0),wheel=(1.5,0),ch=CH)),
 ("Poly Strings",PLY(cut=3000,res=8,cont=15,fenv=(300,600,70,500),aenv=(280,400,90,600))),
 ("Poly Brass",PLY(cut=1200,res=15,cont=60,fenv=(60,500,55,250),aenv=(40,300,90,250))),
 ("Poly Organ",PLY(o1=(8,'sqr',0,100),o2=(4,'sqr',0,60),o3=(16,'sqr',0,60),cut=5000,res=0,cont=0,fenv=(2,200,100,100),aenv=(2,100,100,90),vel=10,ph=(0.8,40,1200,20,4,30),ch=None)),
 ("Sweep Synth",PLY(cut=900,res=45,cont=50,fenv=(700,1200,40,600),aenv=(500,500,85,800),lfo=('tri',0.3,0,35),ph=(0.2,60,800,50,6,35))),
]))
B.append(("Keys",[
 ("Clav",KEY(o1=(8,'narrow',0,100),o2=(8,'narrow',5,50),cut=1300,res=18,cont=60,fenv=(1,160,8,90),aenv=(1,350,40,100),vel=70,ch=None,eq=dict(hf=(4500,2)))),
 ("Harpsichord",KEY(o1=(8,'narrow',0,100),o2=(4,'narrow',0,60),cut=2600,res=10,cont=55,fenv=(1,150,10,80),aenv=(1,600,0,120),eq=dict(hf=(5000,2)),vol=-9)),
 ("Mono Piano",KEY(poly=False,o1=(8,'wide',0,100),o2=(4,'tri',0,40),cut=1700,res=8,cont=55,fenv=(1,500,15,250),aenv=(1,1500,0,250),vel=70)),
 ("Vibes",KEY(o1=(8,'tri',0,100),o2=(2,'tri',0,35),cut=3500,res=5,cont=20,kt=90,fenv=(1,500,20,300),aenv=(1,2000,0,900),lfo=('tri',5.5,0,30),ch=None)),
 ("Marimba",KEY(o1=(8,'tri',0,100),o2=(4,'sqr',0,30),cut=1600,res=5,cont=40,fenv=(1,250,5,120),aenv=(1,700,0,200),vel=70)),
 ("Kalimba",KEY(o1=(4,'tri',0,100),o2=(2,'tri',0,40),cut=3500,res=5,cont=10,fenv=(1,250,0,150),aenv=(1,800,0,300),dl=dict(div='1/8',fb=30,mix=18))),
 ("Glass Bell",KEY(o1=(8,'tri',0,100),o2=(2,'tri',700,50),cut=7000,res=8,cont=10,kt=100,fenv=(1,500,20,300),aenv=(1,2500,0,1800),dl=dict(div='1/4D',fb=40,mix=28))),
 ("Tine Piano",KEY(o1=(8,'tri',0,100),o2=(4,'tri',0,50),cut=3000,res=5,cont=30,fenv=(1,500,15,300),aenv=(1,1800,0,300),vel=75,lfo=('tri',4.5,0,15))),
 ("Pluck Keys",KEY(o1=(8,'narrow',0,100),o2=(8,'saw',6,60),cut=900,res=22,cont=65,fenv=(1,260,10,150),aenv=(1,500,25,220))),
 ("Soft Keys",KEY(o1=(8,'tri',0,100),o2=(8,'saw',4,40),cut=1300,res=5,cont=30,fenv=(2,600,20,300),aenv=(2,1600,0,350),dl=dict(t=300,fb=18,mix=12))),
 ("Perc Organ",KEY(o1=(8,'sqr',0,100),o2=(4,'sqr',0,50),o3=(2,'sqr',0,35),cut=6000,res=0,cont=0,fenv=(1,100,100,80),aenv=(1,120,70,80),vel=10,ph=(0.8,40,1200,20,4,30),ch=None)),
 ("Mellow E-Piano",KEY(o1=(8,'tri',0,100),o2=(8,'sqr',3,30),cut=2200,res=6,cont=35,fenv=(1,600,12,300),aenv=(1,1800,0,300),vel=70,lfo=('tri',4.2,0,12))),
]))
B.append(("Pad",[
 ("Warm Pad",PLY()),("Slow Strings",PLY(cut=2800,res=6,cont=15,aenv=(900,400,90,1000),fenv=(800,600,70,800))),
 ("Choir",PLY(o1=(8,'narrow',0,100),o2=(8,'tri',6,70),o3=(8,'saw',0,0),cut=1100,res=30,cont=10,ph=(0.2,40,900,30,4,25))),
 ("Analog Pad",PLY(cut=2200,res=22,cont=30,fenv=(400,900,50,800))),
 ("Sweep Pad",PLY(res=35,lfo=('tri',0.12,0,50),wheel=(0.5,100),ph=(0.15,60,800,50,6,40))),
 ("Glass Pad",PLY(o1=(8,'tri',0,100),o2=(2,'tri',5,40),o3=(8,'saw',0,0),cut=6000,res=12,cont=10,dl=dict(div='1/8D',fb=40,mix=25))),
 ("Space Pad",PLY(o1=(16,'saw',0,100),o3=(8,'saw',12,60),cut=1300,res=18,fenv=(1200,1500,60,1500),aenv=(1100,600,85,2500),ph=(0.08,70,600,60,8,50),dl=dict(t=700,fb=55,mix=35,damp=4500))),
 ("Dark Pad",PLY(o1=(16,'saw',0,100),o2=(8,'tri',6,70),o3=(16,'tri',0,0),cut=700,res=10,cont=15,aenv=(800,500,85,1500))),
 ("Evolving Pad",PLY(o1=(8,'narrow',0,100),lfo=('tri',0.18,0,40),wheel=(0.5,100),cut=1600,res=25,fenv=(900,1200,60,1000),aenv=(800,600,85,1500),dl=dict(t=500,fb=40,mix=25))),
 ("Brass Pad",PLY(cut=1500,res=14,cont=50,fenv=(300,600,60,400),aenv=(250,400,90,500))),
 ("Air Pad",PLY(o2=(8,'tri',9,60),o3=(8,'saw',0,0),noise=6,cut=4500,res=8,cont=10,aenv=(700,500,85,1600),dl=dict(t=540,fb=40,mix=25))),
 ("Bell Pad",PLY(o1=(8,'tri',0,100),o2=(2,'tri',700,50),o3=(8,'saw',0,0),cut=7000,res=10,cont=10,fenv=(2,900,20,900),aenv=(3,1500,40,1800),dl=dict(div='1/8D',fb=40,mix=28))),
]))
B.append(("Bass",[
 ("Classic Bass",BAS()),
 ("Fat Bass",BAS(o1=(16,'saw',0,100),o2=(16,'saw',7,100),o3=(32,'saw',0,100),cut=700,res=20)),
 ("Funky Bass",BAS(o1=(16,'narrow',0,100),o2=(16,'saw',0,70),o3=(32,'saw',0,0),cut=450,res=40,cont=80,fenv=(1,170,5,90),aenv=(1,250,50,100),eq=dict(mf=(900,1.2,3)))),
 ("Sub Bass",BAS(o1=(32,'tri',0,100),o2=(32,'sqr',0,40),o3=(16,'tri',0,0),cut=350,res=5,cont=25,fenv=(2,300,40,150),aenv=(4,300,90,150))),
 ("Pluck Bass",BAS(cut=450,res=30,cont=70,fenv=(1,180,0,100),aenv=(1,300,35,120))),
 ("Octave Bass",BAS(o1=(16,'saw',0,100),o2=(8,'saw',0,80),o3=(32,'saw',0,0),cut=700,res=20)),
 ("Dub Bass",BAS(o1=(32,'sqr',0,100),o2=(16,'tri',0,60),o3=(16,'saw',0,0),cut=300,res=35,cont=35,fenv=(3,800,30,300),aenv=(3,600,85,300),glide=3)),
 ("Square Bass",BAS(o1=(16,'sqr',0,100),o2=(16,'sqr',6,80),o3=(32,'sqr',0,60),cut=600,res=12,cont=40)),
 ("Reso Bass",BAS(cut=380,res=55,cont=70,fenv=(1,250,10,120))),
 ("Fuzz Bass",BAS(o1=(16,'saw',0,100),o2=(16,'saw',9,100),o3=(32,'saw',-9,100),drive=60,cut=900,res=20,cont=45)),
 ("Slap Bass",BAS(o1=(16,'narrow',0,100),o2=(16,'saw',0,60),o3=(32,'saw',0,0),cut=500,res=35,cont=85,fenv=(1,110,0,70),aenv=(1,350,30,100),vel=70)),
 ("Squelch Bass",BAS(o1=(16,'saw',0,100),o2=(16,'saw',0,0),o3=(32,'saw',0,0),cut=350,res=72,cont=75,fenv=(1,220,10,120),glide=3)),
]))
B.append(("Motion",[
 ("Kick Drum",MOT(eq=dict(out=14),o1=(32,'tri',0,25),o2=(32,'tri',0,0),o3=(32,'tri',0,0),noise=35,cut=60,res=92,cont=70,kt=0,fenv=(1,110,0,60),aenv=(1,260,0,60),vel=60,legato=False,vol=-6)),
 ("Tom",MOT(eq=dict(out=12),o1=(16,'tri',0,25),o2=(16,'tri',0,0),o3=(16,'tri',0,0),noise=30,cut=110,res=90,cont=60,kt=60,fenv=(1,200,0,80),aenv=(1,420,0,80),legato=False)),
 ("Snare",MOT(eq=dict(out=10),o1=(8,'tri',0,30),o2=(8,'tri',0,0),o3=(8,'tri',0,0),noise=100,cut=2500,res=30,cont=30,kt=0,fenv=(1,160,0,80),aenv=(1,200,0,60),legato=False)),
 ("Hi-Hat",MOT(o1=(8,'tri',0,0),o2=(8,'tri',0,0),o3=(8,'tri',0,0),noise=100,cut=9000,res=15,cont=10,kt=0,fenv=(1,60,0,40),aenv=(1,80,0,40),legato=False,eq=dict(lf=(600,-12),out=12))),
 ("Laser Zap",MOT(o1=(8,'saw',0,100),o2=(8,'saw',700,70),o3=(8,'saw',0,0),cut=5000,res=40,cont=-70,fenv=(1,250,0,100),aenv=(1,350,0,100),lfo=('sqr',9,6,0),legato=False)),
 ("Wind",MOT(o1=(8,'tri',0,0),o2=(8,'tri',0,0),o3=(8,'tri',0,0),noise=70,cut=1600,res=55,cont=15,fenv=(900,900,60,900),aenv=(800,600,90,1400),lfo=('tri',0.4,0,45),dl=dict(t=700,fb=45,mix=30))),
 ("Wobble Bass",MOT(o1=(16,'saw',0,100),o2=(16,'saw',5,80),o3=(32,'saw',0,0),cut=450,res=35,cont=10,lfo=('tri',3.5,0,60),aenv=(2,250,90,120))),
 ("Siren",MOT(o1=(8,'sqr',0,100),o2=(8,'sqr',6,0),o3=(8,'saw',0,0),cut=4000,res=10,cont=0,lfo=('tri',0.7,12,0),fenv=(1,100,100,100),aenv=(30,100,100,300),glide=2)),
 ("S&H Arp",MOT(cut=1200,res=45,cont=20,lfo=('sh',7,0,55),dl=dict(div='1/8',fb=40,mix=25))),
 ("Filter Sweep",MOT(cut=300,res=50,cont=90,fenv=(1500,600,60,800),aenv=(30,400,90,600))),
 ("Noise Sweep",MOT(o1=(8,'tri',0,0),o2=(8,'tri',0,0),o3=(8,'tri',0,0),noise=80,cut=200,res=50,cont=90,fenv=(2500,600,100,800),aenv=(1800,300,90,900),dl=dict(t=600,fb=45,mix=30))),
 ("Rise FX",MOT(o2=(8,'saw',50,100),cut=300,res=45,cont=90,fenv=(2500,500,100,800),aenv=(1800,300,90,900),ch=CH2,dl=dict(t=600,fb=45,mix=30))),
]))
BANKS=B
assert all(len(x[1])==12 for x in B), [len(x[1]) for x in B]
