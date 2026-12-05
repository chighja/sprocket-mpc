import re,json,sys,os
P='/home/claude/mpc-plugin-builder-sdk/plugins/Sprocket/src/presets.inc'
vols=json.load(open('/home/claude/work/spk/vols.json')) if os.path.exists('/home/claude/work/spk/vols.json') else {}
S,Q,SQ,W,N=1,0,2,3,4   # wave ids: Tri=0 Saw=1 Square=2 Wide=3 Narrow=4
def p(name,**k): return (name,k)
def osc(n,rng,wave,tune=0,lvl=100): return {f'Osc{n}Range':rng,f'Osc{n}Wave':wave,f'Osc{n}Tune':tune,f'Osc{n}Level':lvl}
R32,R16,R8,R4,R2=0,1,2,3,4
common=dict(Mode=0,Glide=0,Legato=1,MonoPrio=0,Drive=0,VelSens=35,Noise=0,LfoPitch=0,LfoFilter=0,WheelPitch=0.5,WheelFilter=0,
            FilterVel=20,KeyTrack=33,ChOn=0)
L=[]
def add(name,perc=False,**k):
    d=dict(common); d.update(k); L.append((name,perc,d))
# --- basses
add("Mdl 01 Felt Upright",**osc(1,R16,1,0,100),**osc(2,R16,1,5,80),**osc(3,R16,1,0,0),Cutoff=330,Emphasis=14,Contour=48,FAttack=2,FDecay=210,FSustain=8,FRelease=140,AAttack=3,ADecay=420,ASustain=72,ARelease=110,Legato=0,KeyTrack=40)
add("Mdl 02 Monolith Bass",**osc(1,R16,1,0,100),**osc(2,R16,1,-7,100),**osc(3,R32,1,6,90),Drive=45,Cutoff=420,Emphasis=52,Contour=58,FAttack=2,FDecay=520,FSustain=30,FRelease=200,AAttack=3,ADecay=500,ASustain=85,ARelease=140,KeyTrack=50)
add("Mdl 03 Pulse Squelch",**osc(1,R16,N,0,100),**osc(2,R8,N,7,70),**osc(3,R16,1,0,0),Drive=30,Cutoff=260,Emphasis=72,Contour=85,FAttack=1,FDecay=150,FSustain=4,FRelease=90,AAttack=2,ADecay=300,ASustain=70,ARelease=90,Legato=0,KeyTrack=45)
add("Mdl 04 Tenor Pluck",True,**osc(1,R16,0,0,100),**osc(2,R16,1,0,25),**osc(3,R16,1,0,0),Cutoff=520,Emphasis=22,Contour=55,FAttack=1,FDecay=260,FSustain=0,FRelease=160,AAttack=2,ADecay=330,ASustain=0,ARelease=140,Legato=0,KeyTrack=70)
add("Mdl 05 Sub Rumble",**osc(1,R32,0,0,100),**osc(2,R16,2,3,45),Cutoff=180,Emphasis=30,Contour=30,FDecay=400,FSustain=40,FRelease=200,AAttack=4,ADecay=500,ASustain=90,ARelease=220,KeyTrack=20)
# --- leads
add("Mdl 06 Hollow Singer",**osc(1,R8,2,0,100),**osc(2,R8,2,6,70),**osc(3,R16,2,-5,45),Glide=2.5,Drive=55,Cutoff=1700,Emphasis=42,Contour=45,FAttack=8,FDecay=420,FSustain=55,FRelease=240,AAttack=6,ADecay=300,ASustain=88,ARelease=200,LfoShape=0,LfoRate=5.2,LfoPitch=0.18,WheelPitch=0.8,KeyTrack=55)
add("Mdl 07 Stacked Saws",**osc(1,R8,1,-9,100),**osc(2,R8,1,0,100),**osc(3,R8,1,9,100),Glide=2,Drive=62,Cutoff=2600,Emphasis=36,Contour=40,FAttack=4,FDecay=500,FSustain=60,FRelease=240,AAttack=4,ADecay=300,ASustain=90,ARelease=220,LfoRate=5.5,WheelPitch=0.9,KeyTrack=55)
add("Mdl 08 Breath Flute",**osc(1,R4,0,0,100),**osc(2,R4,0,3,30),Noise=7,Cutoff=2100,Emphasis=12,Contour=25,FAttack=70,FDecay=500,FSustain=70,FRelease=220,AAttack=70,ADecay=300,ASustain=92,ARelease=200,LfoShape=0,LfoRate=5.0,WheelPitch=1.2,KeyTrack=60)
add("Mdl 09 Reed Cry",**osc(1,R8,W,0,100),**osc(2,R8,N,4,60),**osc(3,R16,2,0,35),Glide=1.5,Drive=35,Cutoff=1500,Emphasis=58,Contour=38,FAttack=12,FDecay=380,FSustain=50,FRelease=220,AAttack=8,ADecay=300,ASustain=90,ARelease=200,LfoRate=5.4,WheelPitch=1.0,KeyTrack=60)
add("Mdl 10 Slow Horn",**osc(1,R8,1,0,100),**osc(2,R8,1,6,70),Glide=3.5,Drive=70,Cutoff=700,Emphasis=22,Contour=62,FAttack=240,FDecay=700,FSustain=70,FRelease=300,AAttack=140,ADecay=300,ASustain=92,ARelease=260,WheelFilter=30,KeyTrack=50)
add("Mdl 11 Bowed Cello",**osc(1,R8,0,0,100),**osc(2,R8,1,5,70),Cutoff=900,Emphasis=15,Contour=55,FAttack=210,FDecay=600,FSustain=70,FRelease=320,AAttack=160,ADecay=300,ASustain=92,ARelease=300,LfoRate=5.3,WheelPitch=1.0,WheelFilter=25,KeyTrack=55)
# --- poly
add("Mdl 12 Brass Choir",Mode=1,**osc(1,R8,1,-6,100),**osc(2,R8,1,0,100),**osc(3,R8,1,6,100),Drive=40,Cutoff=900,Emphasis=15,Contour=70,FAttack=110,FDecay=500,FSustain=80,FRelease=260,AAttack=50,ADecay=300,ASustain=95,ARelease=240,ChOn=1,ChSpeed=0.5,ChDepth=40,ChSpread=90,ChIntensity=30,ChMix=45,KeyTrack=60)
add("Mdl 13 Poly Strings",Mode=1,**osc(1,R8,1,-7,100),**osc(2,R8,1,7,100),**osc(3,R4,0,0,50),Cutoff=2800,Emphasis=10,Contour=20,FAttack=200,FDecay=600,FSustain=80,FRelease=500,AAttack=240,ADecay=300,ASustain=95,ARelease=700,ChOn=1,ChSpeed=0.45,ChDepth=55,ChSpread=95,ChIntensity=40,ChMix=55,KeyTrack=60)
add("Mdl 14 Reed Organ",Mode=1,**osc(1,R8,2,0,100),**osc(2,R4,2,0,70),**osc(3,R16,0,0,50),Cutoff=2400,Emphasis=8,Contour=10,FAttack=3,FDecay=300,FSustain=90,FRelease=120,AAttack=6,ADecay=200,ASustain=100,ARelease=110,ChOn=1,ChSpeed=0.7,ChDepth=35,ChSpread=80,ChIntensity=30,ChMix=40)
add("Mdl 15 Warm Swell Pad",Mode=1,**osc(1,R8,1,-5,100),**osc(2,R8,3,5,90),**osc(3,R16,0,0,50),Cutoff=800,Emphasis=18,Contour=45,FAttack=900,FDecay=1500,FSustain=70,FRelease=900,AAttack=700,ADecay=400,ASustain=95,ARelease=1000,LfoRate=0.4,LfoFilter=12,ChOn=1,ChSpeed=0.35,ChDepth=60,ChSpread=100,ChIntensity=40,ChMix=55,KeyTrack=50)
add("Mdl 16 Wah Clav",True,Mode=1,**osc(1,R8,N,0,100),**osc(2,R8,N,6,60),Cutoff=500,Emphasis=45,Contour=72,FAttack=1,FDecay=160,FSustain=15,FRelease=90,AAttack=1,ADecay=380,ASustain=30,ARelease=80,KeyTrack=60,VelSens=55,FilterVel=45)
# --- percussive / fx
add("Mdl 17 Bright Xylo",True,**osc(1,R4,0,0,100),**osc(2,R2,0,0,20),Cutoff=1300,Emphasis=30,Contour=55,FAttack=1,FDecay=90,FSustain=0,FRelease=70,AAttack=1,ADecay=240,ASustain=0,ARelease=100,Legato=0,KeyTrack=70)
add("Mdl 18 Ring Kick",True,**osc(1,R32,0,0,100),**osc(2,R8,1,0,12),Drive=70,Cutoff=70,Emphasis=92,Contour=45,FAttack=1,FDecay=130,FSustain=0,FRelease=80,AAttack=1,ADecay=240,ASustain=0,ARelease=90,Legato=0,KeyTrack=0)
add("Mdl 19 Noise Snare",True,**osc(1,R8,0,0,40),Noise=100,Cutoff=2800,Emphasis=30,Contour=-40,FAttack=1,FDecay=110,FSustain=20,FRelease=90,AAttack=1,ADecay=190,ASustain=0,ARelease=100,Legato=0,KeyTrack=0)
add("Mdl 20 Closed Hat",True,**osc(1,R8,0,0,0),Noise=100,Cutoff=9000,Emphasis=10,Contour=0,FAttack=1,FDecay=40,FSustain=0,FRelease=30,AAttack=1,ADecay=45,ASustain=0,ARelease=35,Legato=0,KeyTrack=0)
add("Mdl 21 Open Hat",True,**osc(1,R8,0,0,0),Noise=100,Cutoff=8500,Emphasis=12,Contour=0,FAttack=1,FDecay=250,FSustain=0,FRelease=180,AAttack=1,ADecay=300,ASustain=0,ARelease=200,Legato=0,KeyTrack=0)
add("Mdl 22 Wide Crash",True,**osc(1,R8,0,0,0),Noise=100,Cutoff=7000,Emphasis=20,Contour=-20,FAttack=1,FDecay=1800,FSustain=0,FRelease=1500,AAttack=1,ADecay=2200,ASustain=0,ARelease=1500,Legato=0,KeyTrack=0,ChOn=1,ChSpeed=0.6,ChDepth=40,ChSpread=100,ChIntensity=30,ChMix=40)
add("Mdl 23 Swarm Riser",NoiseColor=1,Mode=1,**osc(1,R16,1,0,0),Noise=90,Cutoff=250,Emphasis=65,Contour=95,FAttack=4200,FDecay=1500,FSustain=70,FRelease=1200,AAttack=3800,ADecay=400,ASustain=90,ARelease=1000,ChOn=1,ChSpeed=0.3,ChDepth=70,ChSpread=100,ChIntensity=45,ChMix=60,KeyTrack=0)
add("Mdl 24 Driven Zap",**osc(1,R8,1,0,100),**osc(2,R4,1,12,60),Drive=60,Cutoff=500,Emphasis=75,Contour=-70,FAttack=1,FDecay=320,FSustain=0,FRelease=200,AAttack=1,ADecay=400,ASustain=40,ARelease=200,Legato=0)
def fmt(x):
    t='%.4f'%x; t=t.rstrip('0'); return t+'0' if t.endswith('.') else t
base=open('/home/claude/work/spk/presets.inc.orig').read()
lines=["\n        // ---- Mdl bank: Model D-style sounds (original patches)"]
for name,perc,d in L:
    items=[("Volume",vols.get(name,-6.0))]+list(d.items())
    lines.append('        program("%s", {%s});'%(name,", ".join("{k%s, %sf}"%(a,fmt(float(b))) for a,b in items)))
open(P,'w').write(base.rstrip('\n')+"\n"+"\n".join(lines)+"\n")
json.dump([[n,perc] for n,perc,_ in L],open('/home/claude/work/spk/list.json','w'))
print(len(L))
