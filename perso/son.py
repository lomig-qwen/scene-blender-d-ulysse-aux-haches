"""Bande-son provisoire, entierement synthetisee, calee sur la chronologie de film.py -> film/son.wav"""
import numpy as np,wave
SR=44100; N=40*SR; t=np.arange(N)/SR; rng=np.random.default_rng(3); ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); env=lambda a,b,c,d:ss((t-a)/(b-a))*(1-ss((t-c)/(d-c)))
def bruit(lo,hi,n=N): F=np.fft.rfft(rng.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); F*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4); x=np.fft.irfft(F,n); return x/np.abs(x).max()
out=np.zeros((N,2)); 
def add(x,t0=0.,g=1.,pan=0.): i=int(t0*SR); n=min(len(x),N-i); out[i:i+n]+=g*x[:n,None]*np.array([1-max(0,pan),1+min(0,pan)])
w=bruit(120,700)*(.6+.4*np.sin(t*.7+np.sin(t*.31)*2)); add(w*env(0,1.5,10.4,12.4),g=.42)                      # vent, mer
dr=sum(np.sin(2*np.pi*f*t+3*np.sin(t*.13*k))*a for k,(f,a) in enumerate(((36.7,1),(55,.6),(73.4,.45),(110.2,.16),(146.4,.07)),1)); add(dr*env(1.5,8,27.4,28.4),g=.15); add(dr*env(28.9,29.6,34.2,34.9),g=.10)      # nappe grave
x=np.arange(int(2.6*SR))/SR; boum=np.sin(2*np.pi*(38*x+22*(1-np.exp(-x*9))/9))*np.exp(-x*2.6); add(boum+.35*bruit(60,900,len(x))*np.exp(-x*7),14.55,.62)      # les portes se ferment
add(bruit(180,900)*env(12.,12.6,14.3,14.6)*(.6+.4*np.sin(2*np.pi*13*t)),g=.10)
add(bruit(2500,9000)*(rng.random(N)<.0009).astype(float)*env(11,13,34.5,35),g=1.); add(bruit(200,1400)*env(11,13,34.5,35),g=.035)      # feu
for k in range(9): c=18.1+k*.38+rng.uniform(-.05,.05); y=np.arange(int(.30*SR))/SR; add(np.sin(2*np.pi*(95+18*k)*y+4*np.sin(2*np.pi*31*y))*np.exp(-y*16)*rng.uniform(.4,1),c,.10,-.3)      # le bois se tend
y=np.arange(int(.45*SR))/SR; bat=np.sin(2*np.pi*46*y)*np.exp(-y*17)
for c in np.r_[22.1:28.0:.96]: add(bat,c,.55*min(1,(c-20)/3)); add(bat,c+.27,.36*min(1,(c-20)/3))      # coeur
x=np.arange(int(5.9*SR))/SR; f0=np.interp(x,[0,5.9],[62,36]); ph=2*np.pi*np.cumsum(f0)/SR; add((np.sin(ph)+.5*np.sin(2.01*ph)+.25*np.sin(3.02*ph))*np.exp(-x*.75),28.4,.42); add(bruit(80,500,len(x))*(.5+.5*np.sin(2*np.pi*.62*x)**2)*np.minimum(1,x)*(1-.4*x/5.9),28.4,.30)      # corde ralentie, air
for c in (31.0,32.9): d=np.arange(int(1.2*SR))/SR; add(bruit(300,2200,len(d))*np.exp(-((d-.6)/.22)**2),c,.26)      # passage des haches
d=np.arange(int(.75*SR))/SR; add(bruit(500,5000,len(d))*(d/.75)**3,34.39,.75)
z=np.arange(int(3.2*SR))/SR; ti=35+3.4/24; choc=np.sin(2*np.pi*(52*z+60*(1-np.exp(-z*30))/30))*np.exp(-z*4.5)+.9*bruit(250,6000,len(z))*np.exp(-z*55); add(choc,ti,.95); add(np.sin(2*np.pi*17*z)*np.sin(2*np.pi*165*z)*np.exp(-z*1.8),ti,.28)      # impact, fleche qui vibre
for k in range(26): c=ti+.30+rng.exponential(.28); e=np.arange(int(.05*SR))/SR; add(np.sin(2*np.pi*rng.uniform(1400,4200)*e)*np.exp(-e*110),c,rng.uniform(.03,.11),rng.uniform(-.6,.6))      # eclats au sol
q=int(2.4*SR); ir=bruit(150,3500,q)*np.exp(-np.arange(q)/SR*2.6); m=1<<int(np.ceil(np.log2(N+q))); e=out*ss((t-12)/1.)[:,None]; R=np.stack([np.fft.irfft(np.fft.rfft(e[:,k],m)*np.fft.rfft(np.roll(ir,k*37),m),m)[:N] for k in(0,1)],1); out+=R*.30*np.abs(out).max()/np.abs(R).max(); out*=(1-ss((t-37.5)/.95))[:,None]
out=np.tanh(out/np.abs(out).max()*1.5)*.85; w=wave.open('/home/user/scene-blender-d-ulysse-aux-haches/perso/film/son.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype('<i2').tobytes()); w.close(); print('SON ok',[round(float(np.sqrt((out[int(a*SR):int((a+1)*SR)]**2).mean())),3) for a in range(0,40,2)])
