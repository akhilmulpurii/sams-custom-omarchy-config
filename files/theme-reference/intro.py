# One-shot wallpaper intros: 10 s of motion that eases to rest exactly on the still.
import cv2,numpy as np,subprocess,sys
from pathlib import Path
W,H=3840,2160; w,h=960,540; FPS=24; T=10.0; N=int(T*FPS)
B=Path(sys.argv[1]); name=sys.argv[2]; mode=sys.argv[3]; out=sys.argv[4]
src=cv2.resize(cv2.imread(str(B/f'{name}.jpg')),(W,H),interpolation=cv2.INTER_AREA)
y,x=np.mgrid[0:h,0:w].astype(np.float32); x=x*2+.5; y=y*2+.5      # scene units: 1920x1080
small=cv2.resize(src,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
hsv=cv2.cvtColor(small,cv2.COLOR_BGR2HSV)                            # H 0-360, S, V 0-1
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def blur(m,s): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s/2)
def poly(pts,f,grow=0):
    m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[(np.float32(pts)/2).astype(np.int32)],255)
    if grow: m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(grow|1,grow|1)))
    return blur(m/255.,f)
def blob(x0,x1,y0,y1,f): return ss(x0-f,x0+f,x)*(1-ss(x1-f,x1+f,x))*ss(y0-f,y0+f,y)*(1-ss(y1-f,y1+f,y))
# tileable noise, normalised 0-1
rng=np.random.default_rng(7)
def tile(scale,ax=1):
    n=1024; f=np.fft.fftfreq(n)*n; fy,fx=np.meshgrid(f,f,indexing='ij')
    a=np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*np.exp(-((fx*ax)**2+fy**2)/(2*scale**2))).real
    a=(a-a.mean())/a.std(); return np.clip(a*.22+.5,0,1).astype(np.float32)
soft,mid,fine=tile(5),tile(14),tile(60)
def nz(t,px,py,size): # sample noise; size = scene px per tile
    return cv2.remap(t,np.float32(px/size*1024%1024),np.float32(py/size*1024%1024),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
A=nz(soft,x,y,1900); P=A*9
def flut(t,f,ph): return np.sin(2*np.pi*f*t-ph)
def wisps(t,ang,speed,thin=5,**_):
    # long faint streamers, arriving in broad gusts
    c,q=np.cos(ang),np.sin(ang); a=x*c+y*q; b=-x*q+y*c
    b=b+14*np.sin(a/260+t*.7)+6*np.sin(a/90-t*1.1)
    k=thin/5
    n=nz(fine,(a-speed*t)*.10,b*k,2600)*.6+nz(fine,(a-speed*1.3*t)*.16+400,b*1.9*k,2600)*.4
    gust=ss(.42,.72,nz(soft,a*.8-speed*.9*t,b*1.5,2600))
    return ss(.50,.86,n)*gust
def shadow(t,vx,vy,size=0):
    return ss(.30,.78,blur(nz(soft,(x-vx*t)*.8,(y-vy*t)*1.5,4600),60))
SAND=np.float32([.50,.74,.90])
# scene(t,e,s) -> dx,dy,gain,addalpha,addcolour.  e: 1->0 drift, s: 1->0 flutter
def caladan():
    castle=poly([[170,0],[280,0],[280,70],[375,70],[375,200],[430,200],[430,280],[600,280],[600,255],[655,255],[655,320],[750,320],[750,460],[0,460],[60,380],[130,300],[170,260]],30,25)
    sky=(1-ss(235,318,y))*np.clip(1-castle*1.6,0,1)
    man=blob(1085,1290,380,745,22); grass=ss(705,1000,y)*(1-man)
    lup=(blob(5,275,430,725,25)+blob(435,535,580,725,18))*np.clip((725-y)/270,0,1)
    bush=blob(1640,1940,580,760,30)*.45; coat=blob(1105,1185,575,690,16)*ss(560,670,y)
    far=blob(-50,1970,350,700,30)*(1-man)
    def f(t,e,s):
        g1=flut(t,.27,x/170+y/260+P); g2=flut(t,.5,x/62+y/140+2*P)
        dx=-sky*60*e+s*(grass*(6*g1+2*g2)+lup*6*flut(t,.27,x/240+P/2)+bush*(3*g1+g2)+coat*4*flut(t,.5,(x-1105)/60+(y-575)/55))
        return dx,s*grass*(1.5*g1+.8*g2),1-.22*far*s*shadow(t,120,10),None,None
    return f
def shai():
    ground=np.clip((y-(715+.215*x))/40+.5,0,1)
    rock=np.maximum(poly([[0,560],[180,570],[170,660],[90,745],[0,750]],14,8),poly([[1500,1080],[1620,930],[1800,900],[1790,830],[1920,770],[1920,1080]],16,8))
    worm=poly([[750,150],[850,95],[1000,110],[1080,190],[1180,360],[1212,580],[1190,780],[1120,900],[880,900],[880,700],[840,480],[760,380],[735,240]],30,18)
    warm=blur((hsv[...,0]<62)|(hsv[...,0]>330),16)*(1-ground)*(1-rock)
    skyc=(1-blur(cv2.dilate(((hsv[...,0]<62)&(x<1640)).astype(np.uint8),np.ones((15,15))),26))*(1-rock)*(1-ground)*ss(1250,1400,x)
    dust=warm*(1-worm); cape=blob(664,700,825,868,9)
    fall=poly([[800,380],[1010,370],[1070,560],[1100,860],[880,880],[870,640]],26)
    low=blob(250,1600,700,980,90)*(1-rock)
    def f(t,e,s):
        r=.075*e
        c1=flut(t,.16,P*1.6+y/120); c2=flut(t,.19,P*1.9+x/130+1)
        dx=dust*(-(x-960)*r+s*5*c1)+worm*(s*5*np.sin(t*1.1-y/260))+skyc*42*e+s*cape*3*flut(t,.8,x/14)
        dy=dust*(-(y-900)*r+s*5*c2)+worm*34*e*(1-ss(640,900,y))+s*cape*1.6*flut(t,.8,x/14+1)
        n=nz(fine,x*2.6,(y-330*t)*.16,1500)
        a=fall*ss(.5,.85,n)*.5+low*.42*wisps(t,-.06,190,thin=3)
        return dx,dy,None,a*s,np.float32([.36,.62,.88])
    return f
def heigh():
    ship=poly([[945,190],[1050,150],[1230,185],[1350,310],[1440,560],[1440,640],[1370,680],[1180,600],[1070,520],[950,390]],46,30)
    limb=590+.33*x-.00002*x*x; planet=ss(25,75,y-limb)
    sky=(1-ss(-30,20,y-limb))*(1-blur(ship>.25,10))
    gray=src.max(2).astype(np.float32); st=np.clip((gray-cv2.GaussianBlur(gray,(0,0),14)-28)/50,0,1)
    star=st*cv2.resize(sky,(W,H)); ph=nz(fine,x,y,1300)*40
    def g(t,e,s):
        dx=-ship*(46*e)-planet*52*e; dy=-ship*(62*e)-planet*17*e
        tw=s*(.55*np.sin(2*np.pi*.45*t+ph)-.2)
        return dx,dy,1+planet*s*.10*(shadow(t,60,20)-.5),('star',star,tw),None
    return g
def dunes(fig,ang,bulge=None):
    figure=poly(fig['body'],12,14); cape=fig['cape']
    def g(t,e,s):
        dx=s*cape*fig['amp']*flut(t,.9,x/fig['wl']+y/40); dy=s*cape*fig['amp']*.8*flut(t,.9,x/fig['wl']+1)
        if bulge:
            p,nx,ny,d,hw=bulge; k=ss(0,.06,t/T)*(1-ss(.72,.95,t/T)); head=-.05+1.1*ss(.0,.92,t/T)
            b=np.exp(-((p-head)/.085)**2)*k; prof=np.exp(-((d-hw)/60)**2)
            dx=dx+nx*b*prof*17+s*prof*3*flut(t,.5,p*70); dy=dy+ny*b*prof*17+s*prof*3*flut(t,.5,p*70+1)
            gain=1+b*.28*np.exp(-(d/75)**2)-.17*s*shadow(t,130,50)*(1-np.exp(-(d/150)**2))
        else: gain=1-.20*s*shadow(t,150,60)
        a=.60*wisps(t,ang,300)*(1-.6*figure)
        return dx,dy,gain,a*s,SAND
    return g
def sandwalk():
    return dunes(dict(body=[[940,615],[1025,610],[1025,680],[975,680]],cape=blob(945,995,632,664,9)*(1-ss(960,1005,x)),amp=4,wl=12),.33)
def wormsign():
    pts=np.float32([[1720,1140],[1650,800],[1540,550],[1380,340],[1150,200],[850,160],[520,195],[230,265]])
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; best=np.full((h,w),1e9,np.float32); p=best*0; nx=best*0; ny=best*0
    for i in range(len(pts)-1):
        a,v=pts[i],pts[i+1]-pts[i]; q=np.clip(((x-a[0])*v[0]+(y-a[1])*v[1])/(v@v),0,1)
        ex,ey=x-a[0]-q*v[0],y-a[1]-q*v[1]; d=np.hypot(ex,ey); m=d<best
        best[m]=d[m]; p[m]=((L[i]+q*np.hypot(*v))/L[-1])[m]; nx[m]=(ex/(d+9))[m]; ny[m]=(ey/(d+9))[m]
    sm=lambda a:blur(a,24)
    return dunes(dict(body=[[920,500],[955,500],[960,555],[930,555]],cape=blob(938,956,524,540,6),amp=2,wl=9),-.35,(sm(p),sm(nx),sm(ny),best,np.float32(95)))
def cliff():
    cape=poly([[1110,545],[1165,600],[1180,690],[1160,720],[1110,700],[1090,600]],12,10)*ss(545,690,y)
    hair=ss(1112,1200,x)*blob(1100,1215,462,545,12); tails=blob(1125,1180,495,530,8)*ss(1125,1165,x)
    horizon=blob(-60,1010,640,690,14); plain=ss(760,830,y)*poly([[0,780],[1035,780],[960,900],[880,1080],[0,1080]],20)
    skyH=ss(120,640,y)*(1-ss(690,760,y))
    cl=np.maximum(plain,0)
    def g(t,e,s):
        q=(x-1112)/30
        dx=s*(cape*5*flut(t,.55,y/45+x/60)+hair*2.5*flut(t,1.0,q))-horizon*46*e
        dy=s*(cape*2.5*flut(t,.55,y/45+1.2)+hair*8*flut(t,1.0,q)+tails*3*flut(t,1.2,q+1))
        a=.50*wisps(t,.03,330,thin=5)*(ss(700,900,y)*.8)
        return dx,dy,1-.22*cl*s*shadow(t,130,0,1900),a*s,np.float32([.62,.78,.90])
    return g
def rider():
    b,gx,r=small[...,0],small[...,1],small[...,2]
    stream=((hsv[...,2]>.52)&(hsv[...,1]<.50)&(hsv[...,0]>25)&(hsv[...,0]<62)).astype(np.uint8)
    stream=cv2.morphologyEx(stream,cv2.MORPH_OPEN,np.ones((9,9))); stream=cv2.morphologyEx(stream,cv2.MORPH_CLOSE,np.ones((9,9)))
    face=blob(860,1150,330,640,20); st=blur(stream,9); wide=blur(cv2.dilate(stream,np.ones((11,11))),16)
    hair=poly([[835,330],[860,200],[940,80],[1110,90],[1180,200],[1180,320],[1080,300],[960,310],[880,320]],24,16)*(1-ss(130,340,y))*(1-wide)
    man=poly([[520,1000],[530,700],[620,330],[820,170],[960,90],[1120,90],[1280,180],[1480,400],[1490,480],[1260,640],[1000,700],[960,880],[900,1000]],50)
    R=1-ss(-150,-90,y-(200+.63*x))      # the two right-hand streams fall more steeply
    fl=[(np.cos(q),np.sin(q),x*np.cos(q)+y*np.sin(q),-x*np.sin(q)+y*np.cos(q),m) for q,m in((.62,1-R),(1.04,R))]
    def g(t,e,s):
        dx=s*hair*6*flut(t,.75,x/75-y/60); dy=s*hair*3.5*flut(t,.75,x/75-y/60+1); n=0
        for c,sn,al,ac,m in fl:
            wv=flut(t,.8,al/95+P*.5)*5+flut(t,1.5,al/38)*1.8
            dx=dx-s*m*sn*wv*wide; dy=dy+s*m*c*wv*wide
            n=n+m*(nz(fine,(al-800*t)*.09,ac*2,1500)*.6+nz(fine,(al-620*t)*.14,ac*3.2,1500)*.4)
        dy=dy+s*man*(1-wide)*4*np.sin(2*np.pi*.32*t)
        gain=1+s*st*(n-.5)*1.1
        a=.45*wisps(t,.62,900,thin=6,lo=.60,hi=.82)*(1-.75*face)
        return dx,dy,gain,a*s,np.float32([.60,.76,.86])
    return g
def arrak():
    ship=poly([[860,60],[1050,50],[1180,140],[1275,320],[1270,520],[1200,620],[1090,690],[1030,745],[890,740],[840,680],[720,600],[655,420],[690,250],[780,130]],44,36)
    fg=np.maximum(poly([[0,835],[190,805],[540,830],[590,1000],[640,1080],[0,1080]],12,6),ss(868,884,y))
    dm=np.maximum(poly([[195,810],[190,600],[230,490],[340,455],[430,500],[540,580],[620,690],[760,750],[960,800],[1200,740],[1400,660],[1440,560],[1350,470],[1400,360],[1500,345],[1700,400],[1890,540],[1900,680],[1800,810],[1640,855],[560,880]],30,22),0)*(1-fg)*(1-ship)
    sky=(1-blur(cv2.dilate((np.maximum(ship,dm)>.1).astype(np.uint8),np.ones((9,9))),30))*(1-ss(700,800,y))
    low=blob(300,1700,690,900,60)*(1-fg); town=ss(900,950,y)
    jets=sum(np.exp(-(((x-a)/9)**2+((y-b)/13)**2)) for a,b in((897,690),(998,680),(1025,735),(863,690),(1070,690)))
    def g(t,e,s):
        c1=flut(t,.15,P*1.6+y/130); c2=flut(t,.18,P*1.9+x/140+1); r=.085*e
        dx=dm*(-(x-960)*r+s*5*c1)-sky*48*e
        dy=dm*(-(y-860)*r+s*5*c2)-ship*(44*e-s*2.5*np.sin(t*1.3))
        gain=1+s*jets*(.40+.22*np.sin(t*21))-.22*s*town*shadow(t,140,0,1900)
        return dx,dy,gain,s*low*.5*wisps(t,0,200,thin=3),np.float32([.50,.72,.86])
    return g
# ---- second pack (Dec 15): landscape film frames, coords in 1920x1080 scene units
def hsvm(h0,h1,s0=0,s1=1,v0=0,v1=1):
    H,Sa,V=hsv[...,0],hsv[...,1],hsv[...,2]
    hm=((H>=h0)&(H<=h1)) if h0<=h1 else ((H>=h0)|(H<=h1))
    return (hm&(Sa>=s0)&(Sa<=s1)&(V>=v0)&(V<=v1)).astype(np.float32)
def sparks(th,region,sig=10):   # 4K map of small bright details inside region
    g=src.max(2).astype(np.float32); d=np.clip((g-cv2.GaussianBlur(g,(0,0),sig)-th)/(th*1.6),0,1)
    return d*cv2.resize(np.float32(region),(W,H))
def motes(t,vx,vy,size=520,lo=.865,hi=.95):
    return ss(lo,hi,nz(fine,x-vx*t,y-vy*t,size))*ss(.35,.7,nz(soft,x*.7+vx*.3*t,y*.7,2600))
def glow(cx,cy,r): return np.exp(-(((x-cx)**2+(y-cy)**2)/(2*r*r))).astype(np.float32)
def fremen():
    hood=blur(hsvm(170,235,.10,1,.12,.8),6)*(1-blob(150,1800,120,1080,60))
    hood=np.maximum(hood,blur(hsvm(170,235,.10,1,.12,.8),6)*(1-blob(250,1650,0,1080,90)))
    dark=blur(hsvm(0,360,0,1,0,.16),3)
    hair=dark*blob(200,1700,-50,560,60)
    iris=blur(hsvm(195,240,.40,1,.25,1),3)*(blob(380,700,480,610,25)+blob(1380,1680,470,600,25))
    gl=sparks(30,blob(480,700,470,580,10)+blob(1520,1680,460,570,10),8); ph=nz(fine,x,y,900)*20
    def g(t,e,s):
        w1=flut(t,.45,x/140+y/90+P); w2=flut(t,.8,x/50+P*2)
        dx=s*(hair*(4*w1+1.5*w2)+hood*4*flut(t,.3,y/120+P)); dy=s*(hair*1.5*w1+hood*2*flut(t,.3,x/160+1))
        gain=1+s*iris*(.22+.18*np.sin(2*np.pi*.35*t))-.10*s*shadow(t,90,20)
        return dx,dy,gain,None,None,(gl,s*(.6+.5*np.sin(2*np.pi*.6*t+ph)))
    return g
def crossing():
    ridge=[[0,144],[300,168],[672,276],[1200,384],[1620,504],[1920,552],[1920,0],[0,0]]
    sky=poly(ridge,14)*(1-blob(1600,1990,500,640,20))
    ground=1-sky
    hair=blob(536,620,424,466,10)+blob(1196,1276,596,640,10)
    kick=blob(520,700,560,628,22)
    def g(t,e,s):
        dx=-sky*60*e+s*hair*4*flut(t,1.1,x/14)
        dy=s*hair*2*flut(t,1.1,x/14+1)
        puff=kick*ss(.45,.8,nz(fine,(x-70*t)*.5,(y+25*t)*.8,1600))*.55
        a=np.clip(ground*.38*wisps(t,.21,320,thin=4)+puff,0,1)
        return dx,dy,1-.20*s*ground*shadow(t,140,25),a*s,SAND
    return g
def duel():
    blue=blur(hsvm(185,230,.22,.85,.45,1),3)*blob(220,1000,90,1080,40)
    red=blur(hsvm(345,15,.50,1,.38,1),3)*ss(760,840,x)
    aura=np.maximum(blue,red); wide=blur(aura>.2,14)
    floor=ss(760,830,y)*(1-blob(300,1080,700,1080,60)*.5)
    win=blur(hsvm(180,230,0,.5,.55,1),6)*(1-ss(170,200,x))*(1-ss(560,620,y))
    hilt=glow(888,528,40)
    def g(t,e,s):
        n=nz(mid,x-200*t,y+300*t,1500)*.6+nz(mid,x*1.5+150*t,y*1.5-250*t,1500)*.4
        dx=s*wide*3*flut(t,1.3,y/45+P)-win*40*e; dy=s*wide*2*flut(t,1.1,x/50+1)
        gain=1+s*aura*(n-.45)*.9+s*hilt*(.25+.25*np.sin(t*17))+s*floor*.10*(nz(mid,x*.3,y*3-40*t,2000)-.5)
        return dx,dy,gain,None,None
    return g
def throne():
    beam=poly([[230,0],[410,0],[780,560],[1220,700],[1180,780],[640,760],[380,700],[340,560]],55)
    pool=blob(420,1180,620,760,60)
    def g(t,e,s):
        a=beam*motes(t,18,-10)*.75
        gain=1+s*(beam*.12+pool*.10)*np.sin(2*np.pi*.28*t)
        return dx0,dy0,gain,a*s,np.float32([.98,.93,.85])
    dx0=0*x; dy0=0*x
    return g
def arena():
    stands=blob(-60,1980,240,790,25)*(1-blob(1560,2000,-60,860,30))*(1-ss(780,820,y))
    st=sparks(22,blob(-60,1980,180,800,20),8); ph=nz(fine,x,y,1100)*30
    floor=ss(820,880,y)
    def g(t,e,s):
        a=floor*.50*wisps(t,.05,180,thin=3)
        gain=1+.14*s*floor*(shadow(t,110,0)-.5)
        return 0*x,0*x,gain,a*s,np.float32([.97,.93,.90]),(st,s*(.7*np.sin(2*np.pi*.5*t+ph)-.15))
    return g
def caravan():
    stream=blur(hsvm(30,62,.42,1,.62,1),4); wide=blur(cv2.dilate((stream>.3).astype(np.uint8),np.ones((9,9))),12)
    dunesbg=blur(hsvm(190,250,.15,1,.2,1),12)*blob(500,2000,-60,400,40)*(1-wide)
    q=.42; c,sn=np.cos(q),np.sin(q); al=x*c+y*sn; ac=-x*sn+y*c
    sp=sparks(28,wide,6); ph=nz(fine,x,y,900)*25
    def g(t,e,s):
        wv=flut(t,.9,al/90+P*.5)*4+flut(t,1.6,al/36)*1.5
        dx=-s*sn*wv*wide-dunesbg*40*e; dy=s*c*wv*wide
        n=nz(fine,(al+850*t)*.09,ac*2,1500)*.6+nz(fine,(al+650*t)*.14,ac*3.2,1500)*.4
        gain=1+s*stream*(n-.5)*.85
        return dx,dy,gain,None,None,(sp,s*(.8*np.sin(2*np.pi*.9*t+ph)))
    return g
def sietch():
    shaft=poly([[1050,0],[1300,0],[1610,660],[1530,770],[1400,720]],60)
    torch=glow(1548,768,70)+.6*glow(198,528,30)+.6*glow(1200,552,30)
    def g(t,e,s):
        a=shaft*motes(t,-14,22)*.65
        fl=.5*np.sin(t*9.3)+.3*np.sin(t*14.1+1)+.2*np.sin(t*23.7+2)
        gain=1+s*(shaft*.10*np.sin(2*np.pi*.25*t)+torch*.28*fl)
        return 0*x,0*x,gain,a*s,np.float32([.80,.95,.95])
    return g
def veiled():
    hood=blur(hsvm(200,290,.22,1,.08,.85),5)*(1-blob(520,1420,200,900,40))
    iris=blur(hsvm(200,235,.45,1,.40,1),3)*(blob(640,860,500,590,20)+blob(1150,1360,490,580,20))
    jew=sparks(24,blob(520,1420,80,800,20),9); ph=nz(fine,x,y,800)*30
    def g(t,e,s):
        w=flut(t,.32,x/220+y/160+P)+.5*flut(t,.55,y/90+2*P)
        dx=s*hood*4.5*w; dy=s*hood*2.5*flut(t,.32,x/180+1)
        gain=1+s*iris*(.22+.18*np.sin(2*np.pi*.4*t))+s*hood*.05*w
        return dx,dy,gain,None,None,(jew,s*(.7*np.sin(2*np.pi*.55*t+ph)-.1))
    return g
S={'01-caladan':caladan,'02-shai-hulud':shai,'03-heighliner':heigh,'04-sandwalk':sandwalk,'05-cliff-watch':cliff,'06-wormsign':wormsign,'07-worm-rider':rider,'08-arrakeen':arrak,
   '09-fremen-gaze':fremen,'10-dune-crossing':crossing,'11-the-duel':duel,'12-throne-light':throne,'13-the-arena':arena,'14-worm-caravan':caravan,'15-sietch':sietch,'16-veiled-eyes':veiled}[name]()
Y4,X4=np.mgrid[0:H,0:W].astype(np.float32)
up=lambda a:cv2.resize(np.float32(a),(W,H),interpolation=cv2.INTER_LINEAR)
def frame(i):
    u=i/(N-1); t=u*T; e=(1-u)**2; s=float(1-ss(.62,1,u)); z=1+.05*(1-u)**3
    dx,dy,gain,al,col,*extra=S(t,e,s)
    # camera push: sample everything, fields included, through the same zoom
    zx=np.float32((x-960)/z+960)/2; zy=np.float32((y-540)/z+540)/2
    cam=(lambda a:cv2.remap(np.float32(a),zx,zy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)) if z>1.00001 else (lambda a:a)
    mx=(X4-W/2)/z+W/2-2*up(cam(dx+0*x)); my=(Y4-H/2)/z+H/2-2*up(cam(dy+0*x))
    im=cv2.remap(src,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    if gain is not None: im*=up(cam(gain+0*x))[...,None]
    if isinstance(al,tuple): im*=(1+cv2.remap(al[1],mx,my,cv2.INTER_LINEAR)*up(cam(al[2])))[...,None]
    elif al is not None:
        a=up(cam(al))[...,None]; im=im*(1-a)+a*col*255
    if extra: im*=(1+cv2.remap(extra[0][0],mx,my,cv2.INTER_LINEAR)*up(cam(extra[0][1])))[...,None]
    l=float(ss(0,.24,u))                      # dusk into daylight over the first ~2.4 s
    if l<1:
        dusk=(im*.35+im.mean(2,keepdims=True)*.65)*np.float32([.34,.22,.17]); im=(dusk*(1-l)+im*l)*float(ss(0,.05,u))
    return np.clip(im+.5,0,255).astype(np.uint8)
if mode=='test':
    print(name,'end diff',np.abs(frame(N-1).astype(int)-src).max())
    fr=[cv2.resize(frame(int(k*FPS)),(1280,720),interpolation=cv2.INTER_AREA) for k in (2.5,4,5.5,7)]
    cv2.imwrite(f'{out}/{name}.jpg',np.vstack([np.hstack(fr[:2]),np.hstack(fr[2:])]))
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','21','-threads','4','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart','-an',f'{out}/{name}.mp4'],stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); assert p.wait()==0
