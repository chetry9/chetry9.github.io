import numpy as np, wave
SR=44100; D=40.5; N=int(SR*D); t=np.arange(N)/SR
out=np.zeros((N,2))
def lp(x,a):  # one-pole lowpass
    y=np.zeros_like(x); s=0.0; a=np.broadcast_to(a,x.shape)
    for i in range(len(x)): s+=a[i]*(x[i]-s); y[i]=s
    return y
rng=np.random.default_rng(1)
# --- music bed: chords, bpm 100, bar=2.4s ---
def note(f): return 440*2**((f-69)/12)
prog=[[57,60,64,69],[53,57,60,65],[48,52,55,60],[55,59,62,67]]  # Am F C G
bar=2.4
pad=np.zeros(N)
for b in range(int(D/bar)+1):
    s=int(b*bar*SR); e=min(N,int((b+1)*bar*SR)+SR//2)
    if s>=N: break
    tt=np.arange(e-s)/SR; env=np.minimum(1,tt/0.6)*np.exp(-tt*0.35)
    for m in prog[b%4]:
        f=note(m)
        pad[s:e]+=env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt+0.3)+0.15*np.sin(2*np.pi*f*1.003*tt))*0.05
    # bass
    f=note(prog[b%4][0]-12); pad[s:e]+=env*np.sin(2*np.pi*f*tt)*0.12
# pulse pluck 8ths after 6.29s
beat=60/100
plk=np.zeros(N)
k=0; tt0=6.89
while tt0<D:
    s=int(tt0*SR); L=int(0.25*SR)
    if s+L<N:
        tt=np.arange(L)/SR; b=int(tt0/bar)%4; m=prog[b][(k%3)+1]+12
        plk[s:s+L]+=np.sin(2*np.pi*note(m)*tt)*np.exp(-tt*18)*0.05
    # kick on beats
    if k%2==0 and s+L<N:
        tt=np.arange(L)/SR; plk[s:s+L]+=np.sin(2*np.pi*(50+80*np.exp(-tt*30))*tt)*np.exp(-tt*12)*0.22
    tt0+=beat/2; k+=1
music=pad+plk
# hook section: tense low drone instead of pulse
hook=t<6.89
drone=np.sin(2*np.pi*55*t)*0.10+np.sin(2*np.pi*58.3*t)*0.06
music=np.where(hook, drone+pad*0.4, music)
# ducking-ish fades
music*=np.minimum(1,t/0.3)*np.clip((D-t)/2.5,0,1)
out+=np.stack([music,music],1)*0.9
# --- whooshes ---
def whoosh(at,dur=0.6,g=0.35):
    s=int((at-dur*0.7)*SR); L=int(dur*SR)
    if s<0: L+=s; s=0
    n=rng.standard_normal(L); tt=np.arange(L)/L
    env=np.sin(np.pi*tt)**2
    y=lp(n,0.04+0.25*np.sin(np.pi*tt))*env*g*3
    out[s:s+L,0]+=y*(1-tt*0.6); out[s:s+L,1]+=y*(0.4+tt*0.6)
def impact(at,g=0.6):
    s=int(at*SR); L=int(1.2*SR); tt=np.arange(L)/SR
    y=np.sin(2*np.pi*(40+120*np.exp(-tt*20))*tt)*np.exp(-tt*4)*g
    y+=lp(rng.standard_normal(L),0.2)*np.exp(-tt*25)*g*0.8
    out[s:s+L]+=np.stack([y,y],1)
def ding(at,f=1318.5,g=0.12):
    s=int(at*SR); L=int(0.8*SR); tt=np.arange(L)/SR
    y=(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*2*tt))*np.exp(-tt*6)*g
    out[s:s+L]+=np.stack([y,y],1)
impact(0.02,0.55)
for x in [2.08,2.92,3.74]: whoosh(x,0.5,0.3); impact(x+0.45,0.3)
impact(6.89,0.5); whoosh(6.89,0.8,0.4)
ding(8.12,1046.5,0.12); ding(8.27,1568,0.09)
ding(11.75,1318.5,0.12); ding(12.05,1760,0.08)
whoosh(13.54,0.6,0.3)
for x in [13.99,14.48,15.55,17.67,18.57]: whoosh(x,0.4,0.2); ding(x+0.1,1568,0.05)
whoosh(19.58,0.7,0.35); impact(19.75,0.45); whoosh(20.27,0.5,0.25); impact(21.05,0.55)
whoosh(23.41,0.9,0.45); impact(23.41,0.7); ding(23.5,1318.5,0.14); ding(23.65,1975,0.1)
whoosh(25.05,0.6,0.3)
for x in [25.53,26.53,27.35]: ding(x,1760,0.05)
for x in [29.82,30.17,30.39,30.72,30.99,31.46,31.85,32.25,32.5,32.76,33.13]: ding(x,2093,0.035)
ding(33.9,1046.5,0.12); ding(34.05,1568,0.09); ding(37.9,1568,0.12)
out=np.tanh(out*1.1)*0.9
w=wave.open('bed.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
