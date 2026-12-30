# -*- coding: utf-8 -*-
"""星轨 · Stellar 动态素材：代码逐帧渲染 + 编码，无缝循环、静音"""
import sys, math, subprocess, time
from PIL import Image, ImageDraw
import gen_static as G

OUT = "/data/workspace/stellar-theme/motion"
FPS, SECS = 60, 12
N = FPS*SECS

def encoder(path, w, h, crf=15):
    cmd = ["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
           "-s",f"{w}x{h}","-r",str(FPS),"-i","-","-an","-c:v","libx264",
           "-preset","medium","-crf",str(crf),"-pix_fmt","yuv420p",
           "-movflags","+faststart","-tune","animation",path]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)

# --------------------------------------------------- 动态卡片背景 1080x720
def card_frame(t, base):
    W,H = 1080,720
    m = (1-math.cos(2*math.pi*t))/2          # 0→1→0 形变
    rot = math.sin(2*math.pi*t)*0.95         # 转出去再转回来
    im = base.copy()
    d = ImageDraw.Draw(im,"RGBA")
    # OLD 雾态柔光（随 m 淡出）
    if m < 0.999:
        a = (1-m)*0.9
        G.glow(d,(760,360),300,G.BLUE_L,52*a,10)
        G.glow(d,(300,520),240,G.PURPLE,40*a,10)
    # 主体：细雾 → 清晰张开 → 回细雾，边转边变
    G.draw_orbit_system(d, 760, 360, 0.30,
                        0.42+0.58*m, rot, m*0.85, False, False)
    # 左侧副星图，反向同步
    G.draw_orbit_system(d, 250, 500, 0.115,
                        0.30+0.55*m, -rot*0.8, m*0.6, False, False)
    # 左侧留白标签
    f = G.font(24)
    d.text((60,70),"STELLAR / ORBIT 04",font=f,fill=G.rgba(G.INK2,150))
    d.text((60,105),"A-01 ACTIVE",font=G.font(20),fill=G.rgba(G.INK2,120))
    for i in range(60):
        x=(i*137)%W; y=(i*311)%H
        d.ellipse([x-2,y-2,x+2,y+2],fill=G.rgba(G.BLUE_L,70+60*m))
    return im

def make_card():
    print("card: start",flush=True)
    base = G.bg_gradient(1080,720)
    p = encoder(f"{OUT}/星轨_动态卡片背景_终版.mp4",1080,720)
    for i in range(N):
        fr = card_frame(i/N, base).convert("RGB")
        p.stdin.write(fr.tobytes())
        if i%120==0: print("card",i,flush=True)
    p.stdin.close(); p.wait()
    print("card done",p.returncode,flush=True)

# --------------------------------------------------- 动态壁纸 1080x2400
PARTICLES=[]
def init_particles():
    import random
    random.seed(20261231)
    for i in range(260):
        PARTICLES.append(dict(
            x=random.uniform(-120,1200),
            y0=random.uniform(-300,2700),
            z=random.uniform(0.18,1.0),
            shape=i%6,
            spin=random.uniform(0,2*math.pi),
            vs=random.uniform(0.7,1.6)))

def particle(d, p, t, W, H):
    span = H+400
    y = ((p["y0"] + t*span*2) % span) - 200
    # 向消失点收拢（远处横向收窄）
    vanish_x, vanish_y = W*0.52, H*0.10
    k = (1-p["z"])*0.32
    x = p["x"]*(1-k) + vanish_x*k
    yy = y*(1-k*0.25) + vanish_y*k*0.25
    z = p["z"]
    r = (5+30*z)
    a = (55+185*z)
    col = [G.BLUE_L, G.PURPLE, G.CYAN, G.WHITE][int(p["spin"]*2)%4]
    ang = p["spin"] + t*2*math.pi*p["vs"]
    # 近景拖尾
    if z>0.72:
        d.line([x,yy-r*2.2,x,yy],fill=G.rgba(col,a*0.35),width=max(1,int(3*z)))
    if p["shape"]==0:
        G.star4(d,(x,yy),r,col,a)
    elif p["shape"]==1:
        G.diamond(d,(x,yy),r,col,a,ang,max(1,int(2.5*z)))
    elif p["shape"]==2:
        G.hexmark(d,(x,yy),r*0.8,col,a,ang,max(1,int(2.5*z)))
    elif p["shape"]==3:
        # 倾斜环片翻面
        rx,ry = r, r*abs(math.cos(ang))*0.55+2
        d.ellipse([x-rx,yy-ry,x+rx,yy+ry],outline=G.rgba(col,a),width=max(1,int(3*z)))
    elif p["shape"]==4:
        d.ellipse([x-r*0.45,yy-r*0.45,x+r*0.45,yy+r*0.45],fill=G.rgba(col,a))
    else:
        d.line([x-r,yy,x+r,yy],fill=G.rgba(col,a),width=max(1,int(3*z)))
    if z>0.8:
        G.glow(d,(x,yy),r*2.2,col,22,5)

def make_wall_base():
    """静态部分预渲染：渐变、极光、小字、波形、网格"""
    im = G.bg_gradient(1080,2400)
    d = ImageDraw.Draw(im,"RGBA")
    f=G.font(19)
    for x,y,txt in [(790-880*0.72,1430+980*0.72,"STELLAR / ORBIT 04"),
                    (790-880*0.72,1430+1020*0.72,"A-01 ACTIVE"),
                    (790+520*0.72,1430+980*0.72,"LAT 26.07 N"),
                    (790+520*0.72,1430+1020*0.72,"SIG LOCKED"),
                    (790-880*0.72,1430-1000*0.72,"STELLAR OBSERVATORY")]:
        d.text((x,y),txt,font=f,fill=G.rgba(G.INK2,130))
    G.waveform(d,790-880*0.72,1430+1070*0.72,G.BLUE_L,150,22,10)
    return im

def wall_frame(t, base):
    m = (1-math.cos(2*math.pi*t))/2
    rot = math.sin(2*math.pi*t)*0.85
    im = base.copy()
    d = ImageDraw.Draw(im,"RGBA")
    # 大轨道系统形变 + 反向往复转
    G.draw_orbit_system(d,790,1430,0.72,1.0,rot,m*0.9,False,True)
    # 伪 3D 粒子雨
    for p in PARTICLES:
        particle(d,p,t,1080,2400)
    return im

def make_wall():
    print("wall: start",flush=True)
    init_particles()
    base = make_wall_base()
    p = encoder(f"{OUT}/星轨_动态壁纸_在轨.mp4",1080,2400,crf=17)
    for i in range(N):
        fr = wall_frame(i/N, base).convert("RGB")
        p.stdin.write(fr.tobytes())
        if i%120==0: print("wall",i,flush=True)
    p.stdin.close(); p.wait()
    print("wall done",p.returncode,flush=True)

if __name__=="__main__":
    t0=time.time()
    which=sys.argv[1] if len(sys.argv)>1 else "all"
    if which in ("all","card"): make_card()
    if which in ("all","wall"): make_wall()
    print("elapsed",round(time.time()-t0,1),flush=True)
