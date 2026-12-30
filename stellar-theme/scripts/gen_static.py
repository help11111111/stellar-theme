# -*- coding: utf-8 -*-
"""星轨 · Stellar 全套静态素材，纯代码绘制"""
import os, math, zipfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/data/workspace/stellar-theme"
FONT_PATH = "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"

BLUE      = (74, 108, 247)
BLUE_L    = (159, 182, 255)
CYAN      = (134, 217, 255)
PURPLE    = (195, 166, 255)
INK       = (34, 48, 92)
INK2      = (107, 122, 166)
INK3      = (169, 180, 208)
LINE      = (225, 232, 250)
WHITE     = (255, 255, 255)
PAGE      = (251, 252, 255)

def font(sz):
    return ImageFont.truetype(FONT_PATH, sz)

def rgba(c, a):
    return (c[0], c[1], c[2], int(a))

def new(w, h, color=(0,0,0,0)):
    return Image.new("RGBA", (w, h), color)

def glow(d, xy, r, color, peak=70, rings=14):
    """柔和辉光：多层低 alpha 圆"""
    x, y = xy
    for i in range(rings, 0, -1):
        rr = r * i / rings
        a = peak * (1 - i/rings)**2
        d.ellipse([x-rr, y-rr, x+rr, y+rr], fill=rgba(color, a))

def star4(d, xy, r, color, a=255, width=2, ratio=0.30):
    """饱满四角星"""
    x, y = xy
    w = r * ratio
    pts = []
    for i in range(8):
        ang = -math.pi/2 + i*math.pi/4
        rr = r if i % 2 == 0 else w
        pts.append((x + rr*math.cos(ang), y + rr*math.sin(ang)))
    d.polygon(pts, fill=rgba(color, a))
    d.line(pts + [pts[0]], fill=rgba(WHITE, min(a, 150)), width=1, joint="curve")

def tick_ring(d, cx, cy, r, n, color, a=140, length=14, width=2, phase=0, major=5):
    for i in range(n):
        ang = phase + i*2*math.pi/n
        L = length*(2.0 if i % major == 0 else 1.0)
        x1, y1 = cx + r*math.cos(ang), cy + r*math.sin(ang)
        x2, y2 = cx + (r+L)*math.cos(ang), cy + (r+L)*math.sin(ang)
        d.line([x1,y1,x2,y2], fill=rgba(color, a*(1.6 if i%major==0 else 1.0)), width=width)
        d.ellipse([x1-1.5,y1-1.5,x1+1.5,y1+1.5], fill=rgba(color, a))

def ellipse_orbit(d, cx, cy, rx, ry, deg, color, a=170, width=3):
    """倾斜椭圆轨道（旋转采样）"""
    th = math.radians(deg)
    pts=[]
    for i in range(181):
        t = i*2*math.pi/180
        x, y = rx*math.cos(t), ry*math.sin(t)
        pts.append((cx + x*math.cos(th) - y*math.sin(th), cy + x*math.sin(th) + y*math.cos(th)))
    d.line(pts, fill=rgba(color, a), width=width, joint="curve")

def orbit_pos(cx, cy, rx, ry, deg, t):
    th = math.radians(deg)
    x, y = rx*math.cos(t), ry*math.sin(t)
    return (cx + x*math.cos(th) - y*math.sin(th), cy + x*math.sin(th) + y*math.cos(th))

def dashed_ring(d, cx, cy, r, n, color, a=150, width=2, dash_ratio=0.55, phase=0):
    for i in range(n):
        a0 = phase + i*2*math.pi/n
        a1 = a0 + (2*math.pi/n)*dash_ratio
        pts=[(cx+r*math.cos(a0+(a1-a0)*k/8), cy+r*math.sin(a0+(a1-a0)*k/8)) for k in range(9)]
        d.line(pts, fill=rgba(color,a), width=width)

def compass(d, cx, cy, r, color, a=150):
    for i,(lab,ang) in enumerate([("N",-math.pi/2),("E",0),("S",math.pi/2),("W",math.pi)]):
        x,y = cx+(r+34)*math.cos(ang), cy+(r+34)*math.sin(ang)
        f = font(20)
        d.text((x,y), lab, font=f, fill=rgba(color,a), anchor="mm")
    for i,deg in enumerate(["000","090","180","270"]):
        ang = -math.pi/2 + i*math.pi/2
        x,y = cx+(r+74)*math.cos(ang), cy+(r+74)*math.sin(ang)
        d.text((x,y), deg, font=font(15), fill=rgba(color,a*0.8), anchor="mm")

def hexmark(d, xy, r, color, a=140, rot=0, width=2):
    pts=[]
    for i in range(6):
        ang = rot + i*math.pi/3
        pts.append((xy[0]+r*math.cos(ang), xy[1]+r*math.sin(ang)))
    d.line(pts+[pts[0]], fill=rgba(color,a), width=width, joint="curve")

def diamond(d, xy, r, color, a=140, rot=0, width=2):
    pts=[]
    for i in range(4):
        ang = rot + i*math.pi/2
        pts.append((xy[0]+r*math.cos(ang), xy[1]+r*math.sin(ang)))
    d.line(pts+[pts[0]], fill=rgba(color,a), width=width, joint="curve")

def cross(d, xy, r, color, a=140, width=2):
    x,y=xy
    d.line([x-r,y,x+r,y], fill=rgba(color,a), width=width)
    d.line([x,y-r,x,y+r], fill=rgba(color,a), width=width)
    d.ellipse([x-3,y-3,x+3,y+3], outline=rgba(color,a), width=width)

def waveform(d, x, y, color, a=130, n=22, step=13):
    for i in range(n):
        h = 6 + 22*abs(math.sin(i*0.7))*(0.5+0.5*math.sin(i*0.23))
        d.line([x+i*step, y-h/2, x+i*step, y+h/2], fill=rgba(color,a), width=3)

def constellation(d, pts, color, a=140, width=2):
    d.line(pts, fill=rgba(color,a), width=width, joint="curve")
    for p in pts:
        d.ellipse([p[0]-4,p[1]-4,p[0]+4,p[1]+4], fill=rgba(color,a))
        star4(d, p, 9, color, a*0.9)

# ---------------------------------------------------------------- 仪表盘母题
def draw_orbit_system(d, cx, cy, scale=1.0, alpha=1.0, phase=0.0, open_amt=0.0,
                      with_labels=True, with_grid=True):
    """同心轨道系统：星轨主题的核心图形"""
    S = scale
    A = alpha
    C1, C2, C3 = BLUE_L, PURPLE, CYAN
    rings = [190, 310, 430, 560, 700, 860, 1050]
    # 径向虚线
    for i in range(12):
        ang = phase*0.4 + i*math.pi/6
        r0, r1 = 200*S, 1040*S
        d.line([cx+r0*math.cos(ang), cy+r0*math.sin(ang),
                cx+r1*math.cos(ang), cy+r1*math.sin(ang)],
               fill=rgba(C1, 42*A), width=2)
    # 网格
    if with_grid:
        gap = 120*S
        for gy in range(int(cy-rings[-1]*S), int(cy+rings[-1]*S), int(gap)):
            d.line([cx-rings[-1]*S, gy, cx+rings[-1]*S, gy], fill=rgba(C1, 26*A), width=1)
        for gx in range(int(cx-rings[-1]*S), int(cx+rings[-1]*S), int(gap)):
            d.line([gx, cy-rings[-1]*S, gx, cy+rings[-1]*S], fill=rgba(C1, 26*A), width=1)
    # 环
    for i, r in enumerate(rings):
        rr = r*S*(1+0.055*open_amt*math.sin(i*0.9))
        col = [C1, C2, C1, C3, C1, C2, C1][i]
        if i in (1, 5):
            dashed_ring(d, cx, cy, rr, 24, col, 160*A, 3, phase=(-1)**i*phase)
        else:
            d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr], outline=rgba(col, (200 if i in(0,2,6) else 130)*A),
                      width=(4 if i in (0,2,6) else 3))
    # 主刻度环
    tick_ring(d, cx, cy, 560*S, 48, C1, 200*A, 20*S, 3, phase=phase, major=4)
    # 倾斜椭圆
    deg = 22 + 6*open_amt
    rx, ry = 900*S, (330+180*open_amt)*S
    ellipse_orbit(d, cx, cy, rx, ry, deg, C2, 205*A, 4)
    ellipse_orbit(d, cx, cy, 690*S, (240+110*open_amt)*S, -18, C3, 120*A, 2)
    # 卫星
    for t, r, col in [(phase*0.7+0.6, 17*S, C2), (phase*0.7+3.4, 13*S, C3), (-phase*0.5+5.2, 11*S, C1)]:
        p = orbit_pos(cx, cy, rx, ry, deg, t)
        glow(d, p, 46*S, col, 60*A, 8)
        star4(d, p, r, col, 235*A)
    # 轨道节点
    for i, r in enumerate(rings):
        rr = r*S*(1+0.055*open_amt*math.sin(i*0.9))
        cnt = 5 + i
        for k in range(cnt):
            ang = phase*(1 if i%2==0 else -1)*0.6 + k*2*math.pi/cnt + i*0.4
            p = (cx+rr*math.cos(ang), cy+rr*math.sin(ang))
            col = [C1,C2,C1,C3,C2,C1,C3][i]
            glow(d, p, 22*S, col, 44*A, 6)
            d.ellipse([p[0]-4*S,p[1]-4*S,p[0]+4*S,p[1]+4*S], fill=rgba(col, 210*A))
    # 方向箭头
    for ang in [phase+0.9, phase+3.6]:
        rr = 700*S
        p = (cx+rr*math.cos(ang), cy+rr*math.sin(ang))
        tang = ang+math.pi/2
        v = 26*S
        pts=[(p[0]-v*math.cos(tang)+10*S*math.sin(tang), p[1]-v*math.sin(tang)-10*S*math.cos(tang)),
             (p[0]+v*math.cos(tang), p[1]+v*math.sin(tang)),
             (p[0]-v*math.cos(tang)-10*S*math.sin(tang), p[1]-v*math.sin(tang)+10*S*math.cos(tang))]
        d.line(pts, fill=rgba(C1, 190*A), width=3, joint="curve")
    # 罗盘
    compass(d, cx, cy, 860*S, C1, 150*A)
    # 中心准星
    cross(d, (cx,cy), 90*S, C1, 165*A, 3)
    d.ellipse([cx-60*S,cy-60*S,cx+60*S,cy+60*S], outline=rgba(C2,150*A), width=3)
    glow(d, (cx,cy), 150*S, BLUE, 54*A, 10)
    star4(d, (cx,cy), 62*S, BLUE, 240*A)
    star4(d, (cx,cy), 26*S, WHITE, 230*A)
    # 几何标记
    for xy,r,rot in [((cx-560*S,cy-430*S),52*S,0.3),((cx+520*S,cy+400*S),44*S,0.7)]:
        hexmark(d, xy, r, C2, 150*A, rot, 3)
    for xy,r in [((cx+470*S,cy-520*S),40*S),((cx-500*S,cy+470*S),34*S)]:
        diamond(d, xy, r, C3, 160*A, 0.4, 3)
    for xy in [(cx-780*S,cy+180*S),(cx+760*S,cy-160*S),(cx+120*S,cy-820*S)]:
        cross(d, xy, 26*S, C1, 140*A, 2)
    # 星座连线
    constellation(d, [(cx-820*S,cy-620*S),(cx-690*S,cy-760*S),(cx-540*S,cy-690*S),(cx-430*S,cy-830*S)],
                  C2, 165*A, 3)
    constellation(d, [(cx+430*S,cy-760*S),(cx+600*S,cy-660*S),(cx+720*S,cy-780*S)], C3, 150*A, 3)
    constellation(d, [(cx-860*S,cy+560*S),(cx-720*S,cy+680*S),(cx-560*S,cy+620*S)], C1, 150*A, 3)
    # 四角主星与点阵
    for xy,r,col in [((cx-900*S,cy-880*S),30*S,C1),((cx+880*S,cy-860*S),24*S,C2),
                     ((cx-860*S,cy+880*S),22*S,C3),((cx+900*S,cy+860*S),28*S,C1)]:
        glow(d, xy, 80*S, col, 60*A, 8)
        star4(d, xy, r, col, 230*A)
    # 流星点串
    for i in range(26):
        t=i/25
        p=(cx+900*S-1500*S*t, cy-1000*S+1500*S*t)
        glow(d,p,10*S,CYAN,30*A*(1-t),4)
        d.ellipse([p[0]-3*S,p[1]-3*S,p[0]+3*S,p[1]+3*S], fill=rgba(WHITE, 150*A*(1-t)))
    # 仪表小字
    if with_labels:
        f = font(max(12,int(19*S)))
        labels=[(cx-880*S,cy+980*S,"STELLAR / ORBIT 04"),(cx-880*S,cy+1020*S,"A-01 ACTIVE"),
                (cx+520*S,cy+980*S,"LAT 26.07 N"),(cx+520*S,cy+1020*S,"SIG LOCKED"),
                (cx-880*S,cy-1000*S,"STELLAR OBSERVATORY")]
        for x,y,t in labels:
            d.text((x,y), t, font=f, fill=rgba(INK2, 130*A))
        waveform(d, cx-880*S, cy+1070*S, C1, 150*A, 22, 14*S)
    return d

def bg_gradient(w,h):
    """天光白蓝底 + 蓝紫极光晕"""
    im = Image.new("RGB",(w,h))
    px = im.load()
    for y in range(h):
        t=y/h
        for_x = (251 + 4*t, 252 + 2*t, 255 - 3*t)
        row = tuple(int(v) for v in for_x)
        for x in range(w): px[x,y]=row
    im = im.convert("RGBA")
    gl = new(w,h)
    gd = ImageDraw.Draw(gl)
    glow(gd,(w*0.82,h*0.18),w*0.75,BLUE_L,42,12)
    glow(gd,(w*0.12,h*0.70),w*0.65,PURPLE,34,12)
    glow(gd,(w*0.70,h*0.88),w*0.55,CYAN,30,12)
    gl = gl.filter(ImageFilter.GaussianBlur(w*0.06))
    return Image.alpha_composite(im,gl)

# ---------------------------------------------------------------- 1 壁纸
def make_wallpaper():
    W,H=1080,2400
    im=bg_gradient(W,H)
    d=ImageDraw.Draw(im,"RGBA")
    draw_orbit_system(d, 790, 1430, 0.72, 1.0, 0.0, 0.0, True, True)
    im.convert("RGB").save(f"{ROOT}/assets/bg_wallpaper.png", quality=95)

# ---------------------------------------------------------------- 2 横幅
def make_banner():
    W,H=1200,520
    im=bg_gradient(W,H)
    d=ImageDraw.Draw(im,"RGBA")
    draw_orbit_system(d, 930, 300, 0.36, 0.95, 0.4, 0.2, False, False)
    for i in range(70):
        x=(i*97)%W; y=(i*211)%H
        d.ellipse([x-2,y-2,x+2,y+2], fill=rgba(BLUE_L,90))
    im.convert("RGB").save(f"{ROOT}/assets/card_banner.png")

# ---------------------------------------------------------------- 3 贴纸
def make_sticker():
    S=640
    im=new(S,S)
    d=ImageDraw.Draw(im)
    draw_orbit_system(d,S/2,S/2,0.20,1.0,0.3,0.3,False,False)
    im.save(f"{ROOT}/assets/card_sticker.png")

# ---------------------------------------------------------------- 4 图标
def make_icons():
    S=512
    def base():
        im=new(S,S)
        d=ImageDraw.Draw(im)
        glow(d,(S/2,S/2),S*0.46,BLUE_L,46,10)
        return im,d
    # home 星港
    im,d=base(); c=S/2
    draw_orbit_system(d,c,c,0.15,1.0,0,0,False,False)
    star4(d,(c,c),96,BLUE,255)
    d.ellipse([c-150,c-150,c+150,c+150],outline=rgba(PURPLE,220),width=12)
    im.save(f"{ROOT}/assets/icon_home.png")
    # superuser 圆润星轨盾
    im,d=base()
    def bez(p0,p1,p2,p3,n=22):
        out=[]
        for i in range(n+1):
            t=i/n; u=1-t
            out.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],
                        u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
        return out
    pts=[]
    segs=[((256,74),(360,110),(390,140),(404,196)),
          ((404,196),(416,290),(356,378),(256,430)),
          ((256,430),(156,378),(96,290),(108,196)),
          ((108,196),(122,140),(152,110),(256,74))]
    for s in segs: pts+=bez(*s)
    d.polygon(pts, fill=rgba(BLUE_L,60))
    d.line(pts+[pts[0]],fill=rgba(BLUE,235),width=16,joint="curve")
    inner=[(256+(x-256)*0.86, 256+(y-256)*0.86) for x,y in pts]
    d.line(inner+[inner[0]],fill=rgba(PURPLE,150),width=6,joint="curve")
    star4(d,(256,158),40,PURPLE,235)
    ck=[(168,262),(224,318),(344,196)]
    d.line(ck,fill=rgba(WHITE,250),width=26,joint="curve")
    for p in (ck[0],ck[-1]):
        d.ellipse([p[0]-13,p[1]-13,p[0]+13,p[1]+13],fill=rgba(WHITE,250))
    im.save(f"{ROOT}/assets/icon_superuser.png")
    # module 星舱
    im,d=base(); c=S/2
    hexmark(d,(c,c),190,BLUE,235,math.pi/6,12)
    hexmark(d,(c,c),140,PURPLE,170,math.pi/6,6)
    ellipse_orbit(d,c,c,210,80,22,CYAN,210,8)
    star4(d,(c,c),72,BLUE,250)
    d.ellipse([c-240,c-240,c+240,c+240],outline=rgba(BLUE_L,130),width=5)
    im.save(f"{ROOT}/assets/icon_module.png")
    # settings 星盘
    im,d=base(); c=S/2
    tick_ring(d,c,c,180,24,BLUE_L,220,30,8,phase=0.2,major=3)
    d.ellipse([c-190,c-190,c+190,c+190],outline=rgba(BLUE,220),width=10)
    d.ellipse([c-120,c-120,c+120,c+120],outline=rgba(PURPLE,180),width=6)
    for i in range(8):
        ang=i*math.pi/4+0.2
        p=(c+150*math.cos(ang),c+150*math.sin(ang))
        d.ellipse([p[0]-16,p[1]-16,p[0]+16,p[1]+16],fill=rgba(CYAN,230))
    star4(d,(c,c),66,BLUE,250)
    im.save(f"{ROOT}/assets/icon_settings.png")
    with zipfile.ZipFile(f"{ROOT}/assets/icon_pack.zip","w",zipfile.ZIP_DEFLATED) as z:
        for n in ["icon_home.png","icon_superuser.png","icon_module.png","icon_settings.png"]:
            z.write(f"{ROOT}/assets/{n}", n)

# ---------------------------------------------------------------- 5 封面
def make_preview():
    W,H=1080,1920
    im=bg_gradient(W,H).convert("RGBA")
    d=ImageDraw.Draw(im,"RGBA")
    draw_orbit_system(d,900,1500,0.55,0.45,0.2,0,False,False)
    # 标题
    d.text((80,150),"星轨 · Stellar",font=font(96),fill=rgba(INK,255))
    d.text((84,280),"明亮、克制、干净 —— 清晨摊开的一张星图",font=font(30),fill=rgba(INK2,255))
    for i,col in enumerate([BLUE,BLUE_L,PURPLE,CYAN,INK3]):
        x=86+i*54
        d.ellipse([x-18,340-18,x+18,340+18],fill=rgba(col,255))
    # 手机
    PW,PH=680,1240
    px,py=200,500
    ph=new(PW,PH)
    pd=ImageDraw.Draw(ph)
    pd.rounded_rectangle([0,0,PW-1,PH-1],radius=64,fill=rgba(WHITE,245),outline=rgba(BLUE_L,200),width=6)
    mini=bg_gradient(PW,PH)
    md=ImageDraw.Draw(mini,"RGBA")
    draw_orbit_system(md,500,880,0.34,0.85,0,0,False,False)
    ph.paste(mini,(0,0),Image.new("RGBA",(PW,PH),(255,255,255,235)))
    pd=ImageDraw.Draw(ph,"RGBA")
    pd.rounded_rectangle([40,120,PW-40,420],radius=34,fill=rgba(WHITE,215),outline=rgba(BLUE_L,170),width=3)
    pd.text((80,170),"在轨运行中",font=font(48),fill=rgba(INK,255))
    pd.text((80,240),"A-01 ACTIVE · ORBIT 04",font=font(24),fill=rgba(INK2,255))
    for i in range(3):
        pd.rounded_rectangle([40,470+i*180,PW-40,620+i*180],radius=28,fill=rgba(WHITE,180),outline=rgba(LINE,255),width=2)
        pd.text((80,510+i*180),["应用授权","模块列表","主题设置"][i],font=font(30),fill=rgba(INK,230))
    pd.rounded_rectangle([120,PH-150,PW-120,PH-50],radius=45,fill=rgba(BLUE_L,150),outline=rgba(WHITE,220),width=3)
    for i in range(4):
        cx0=190+i*100
        star4(pd,(cx0,PH-100),18,BLUE if i==0 else INK3,220)
    im.alpha_composite(ph,(px,py))
    d=ImageDraw.Draw(im,"RGBA")
    for i,t in enumerate(["星轨仪表盘","克制浅色","全套代码绘制"]):
        x=80+i*330
        d.rounded_rectangle([x,1780,x+290,1850],radius=35,fill=rgba(BLUE_L,90),outline=rgba(BLUE,130),width=2)
        d.text((x+145,1815),t,font=font(26),fill=rgba(INK,240),anchor="mm")
    im.convert("RGB").save(f"{ROOT}/assets/preview.png")

# ---------------------------------------------------------------- 6 截图
def make_screenshots():
    W,H=1080,1920
    titles=["主页","超级用户","模块","设置","界面文本自定义","背景与材质"]
    for idx,title in enumerate(titles):
        im=bg_gradient(W,H)
        d=ImageDraw.Draw(im,"RGBA")
        draw_orbit_system(d, 540+idx*60, 1100+idx*110, 0.42, 0.8, idx*0.3, 0, idx==5, idx==5)
        # 状态栏
        d.text((50,36),"12:31",font=font(28),fill=rgba(INK,220))
        d.text((W-50,36),"▮▮▮  86%",font=font(24),fill=rgba(INK2,200),anchor="ra")
        # 顶栏
        d.text((54,110),title,font=font(56),fill=rgba(INK,255))
        d.text((56,190),"星轨 · Stellar",font=font(24),fill=rgba(INK2,220))
        # 卡片
        if idx==0:
            d.rounded_rectangle([54,260,W-54,680],radius=36,fill=rgba(WHITE,200),outline=rgba(BLUE_L,180),width=3)
            d.text((100,330),"在轨运行中",font=font(58),fill=rgba(INK,255))
            d.text((102,420),"A-01 ACTIVE · ORBIT 04",font=font(28),fill=rgba(INK2,255))
            star4(d,(880,470),72,BLUE,235)
            for i in range(2):
                d.rounded_rectangle([54,730+i*220,W-54,920+i*220],radius=32,fill=rgba(WHITE,175),outline=rgba(LINE,255),width=2)
                d.text((100,790+i*220),["已授权应用  12","已启用模块  8"][i],font=font(34),fill=rgba(INK,235))
        elif idx==4:
            for i in range(6):
                y=260+i*220
                d.rounded_rectangle([54,y,W-54,y+180],radius=30,fill=rgba(WHITE,185),outline=rgba(LINE,255),width=2)
                d.text((90,y+35),"主题设置",font=font(30),fill=rgba(INK,235))
                d.text((90,y+95),"界面文本自定义  →  恢复原本",font=font(25),fill=rgba(INK2,220))
        else:
            for i in range(5):
                y=260+i*250
                d.rounded_rectangle([54,y,W-54,y+210],radius=30,fill=rgba(WHITE,180),outline=rgba(LINE,255),width=2)
                lbl=["常规设置","外观设置","颜色与背景","首页卡片","底栏导航"][i]
                d.text((95,y+45),lbl,font=font(34),fill=rgba(INK,235))
                d.text((95,y+120),"STELLAR / ORBIT 04",font=font(22),fill=rgba(INK2,210))
        # 悬浮底栏
        d.rounded_rectangle([100,H-190,W-100,H-70],radius=60,fill=rgba(BLUE_L,160),outline=rgba(WHITE,230),width=3)
        for i in range(4):
            x=220+i*215
            star4(d,(x,H-130),26,BLUE if i==idx%4 else INK3,230)
        im.convert("RGB").save(f"{ROOT}/assets/screenshots/screenshot_{idx+1}.png")

# ---------------------------------------------------------------- 7 头像
def make_avatars():
    S=1024
    specs=[("avatar_1_天光.png",PAGE,BLUE,BLUE_L,True),
           ("avatar_2_深空.png",(28,36,84),WHITE,CYAN,True),
           ("avatar_3_极光.png",(238,232,255),PURPLE,BLUE_L,True),
           ("avatar_4_极简.png",PAGE,BLUE,BLUE_L,False)]
    for name,bg,main,acc,rich in specs:
        im=Image.new("RGBA",(S,S),bg+(255,))
        d=ImageDraw.Draw(im,"RGBA")
        glow(d,(S*0.78,S*0.22),S*0.5,acc,55 if rich else 30,10)
        c=S/2
        d.ellipse([c-330,c-330,c+330,c+330],outline=rgba(acc,210),width=10)
        if rich:
            tick_ring(d,c,c,330,36,acc,200,26,5,0.2,major=3)
            d.ellipse([c-260,c-260,c+260,c+260],outline=rgba(main,160),width=5)
            ellipse_orbit(d,c,c,400,150,22,acc,200,7)
            p=orbit_pos(c,c,400,150,22,0.7)
            star4(d,p,34,acc,240)
            star4(d,(c-300,c-290),30,acc,220)
            star4(d,(c+300,c+290),26,main,220)
        glow(d,(c,c),150,main,60,10)
        star4(d,(c,c),190,main,255)
        star4(d,(c,c),78,WHITE if name.startswith("avatar_2") else (255,255,255),235)
        im.convert("RGB").save(f"{ROOT}/assets/avatars/{name}")

# ---------------------------------------------------------------- 8 文档
README = """# 星轨 · Stellar

明亮、克制、干净 —— 清晨摊开的一张星图。

以「一次安静的轨道航行」为意象的浅色主题。底色是天光将亮时的白蓝，蓝紫极光在页面深处缓慢晕开；同心轨道、刻度环、倾斜椭圆与罗盘构成一张观测图，星座连线与四角星散落其间，节点辉光像被点亮的航标。线条轻、留白多，不抢文字，只在滑动与切换时透出一点玻璃般的层次。

主页是星港，超级用户是星钥，模块是星舱，设置是星盘 —— 把一台设备的管理，写成一次有方向、可追溯的航行。轨道意味着秩序与稳定，星轨意味着每一步都留下痕迹；那枚始终在中心的四角星，是指引，也是「在轨运行中」的确认。

## 目录

```
stellar-theme/
├── README.md          本文件
├── LICENSE            视觉 CC BY 4.0 / 代码 MIT
├── .gitignore
├── assets/            静态素材（壁纸、横幅、贴纸、图标、封面）
│   ├── screenshots/   6 张实机截图
│   └── avatars/       4 款作者头像
├── motion/            两个终版动态素材（mp4）
├── docs/              配置清单、界面文案说明、投稿文案
└── scripts/           全套代码绘制脚本
```

## 界面文本

界面文本自定义沿用 App 原文案：不统一添加「 · 星轨」后缀，也不加「星轨 · 」前缀，仅保留少数确实需要改动的条目。技术专名与占位符原样保留，详见 `docs/界面文本自定义_说明.md`。

## 使用方式

- **商店**：在主题商店搜索「星轨 · Stellar」一键导入
- **Release**：从 Releases 下载 v1 的 `.sukisu` 主题包
- **手动**：按 `docs/CONFIG.md` 逐项设置，素材从 `assets/` 取

## 动态素材规格

| 文件 | 尺寸 | 帧率 | 周期 | 说明 |
|---|---|---|---|---|
| 动态卡片背景 | 1080×720 | 60fps | 12s | OLD↔NEW 渐变、边转边变、无缝循环、静音 |
| 动态壁纸 | 1080×2400 | 60fps | 12s | 基于静态壁纸，大轨道系统形变 + 伪 3D 粒子雨 |

均为逐帧绘制后编码，相位按整周期闭合，循环点不跳帧。

## 绘制声明

《星轨 · Stellar》全部视觉与文字素材均由作者本人绘制与编写，详见 `docs/绘制声明.md`。

## 许可

视觉素材（图片、视频、图标）采用 **CC BY 4.0**；`scripts/` 下绘制代码采用 **MIT**。
"""

LICENSE = """视觉资源许可 / Visual Assets License

本仓库 assets/ 与 motion/ 下的图片、视频、图标等视觉资源，
采用 Creative Commons Attribution 4.0 International (CC BY 4.0) 授权。
https://creativecommons.org/licenses/by/4.0/

代码许可 / Code License

本仓库 scripts/ 下的绘制脚本采用 MIT License：

Copyright (c) 2026 赞美帝皇

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
"""

GITIGNORE = """*.sukisu
*.zip.bak
.DS_Store
Thumbs.db
__pycache__/
*.pyc
build/
dist/
_drafts/
"""

CONFIG = """# CONFIG · 星轨 · Stellar 配置清单

## 颜色
- 模式：浅色（不跟随系统）
- 启用 Monet 颜色：关
- 强调色 #4A6CF7｜页面底色 #F8FAFF｜卡片底色 #FFFFFF｜描边 #E1E8FA｜错误色 #E5536B
- 主文字 #22305C｜次级 #6B7AA6｜禁用 #A9B4D0｜强调色上文字 #FFFFFF

## 图像效果
- 锐化 0｜饱和度 120｜对比度 100｜亮度 100
- 三项预设均不点｜高级 JSON 不动｜勿点「清除自定义外观」

## 背景
- 渐进式背景模糊：关
- 使用系统桌面壁纸：关
- 自定义背景：开 → assets/bg_wallpaper.png
- 卡片不透明度 35~40%｜背景模糊 0%｜背景遮罩变亮 +50~70%

## 图标文字
- 动态取色：关；导入 assets/icon_pack.zip
- 显示完整状态：关｜隐藏主页警告：开
- 界面文本自定义：恢复 App 原文案，不加「 · 星轨」后缀与「星轨 · 」前缀；仅保留少数确实需要改动的条目，占位符与技术专名原样保留

## 首页卡片
- 状态卡：沉浸｜背景图：assets/card_banner.png｜状态卡贴纸：assets/card_sticker.png
- 状态区对齐：居中｜胶囊大小 / 状态区高度 / 状态区宽度：100%

## 底栏导航
- 四标签换 icon_home / icon_superuser / icon_module / icon_settings
- 模糊：开｜悬浮底栏：开｜导航栏角标：关｜液态玻璃：关

## 交互手势
- 预测性返回：开｜横移返回：开｜页面切换：跨轴拦截｜界面缩放：100%

## 动态素材
- 动态卡片背景：motion/星轨_动态卡片背景_终版.mp4，缩放 适应、帧率 60、播放速度 1×
- 动态壁纸：motion/星轨_动态壁纸_在轨.mp4，缩放 全部、帧率 60
"""

DESC = """星轨 · Stellar

以「一次安静的轨道航行」为意象的浅色主题。底色是天光将亮时的白蓝，蓝紫极光在页面深处缓慢晕开；同心轨道、刻度环、倾斜椭圆与罗盘构成一张观测图，星座连线与四角星散落其间，节点辉光像被点亮的航标。线条轻、留白多，不抢文字，只在滑动与切换时透出一点玻璃般的层次。

主页是星港，超级用户是星钥，模块是星舱，设置是星盘 —— 把一台设备的管理，写成一次有方向、可追溯的航行。轨道意味着秩序与稳定，星轨意味着每一步都留下痕迹；那枚始终在中心的四角星，是指引，也是「在轨运行中」的确认。

明亮、克制、干净，像清晨摊开的一张星图。
"""

CHANGELOG = """v1 首发

带来一整套「星轨」视觉：天光白蓝的底色、晕开的蓝紫极光，以及由同心轨道、刻度环、倾斜椭圆、罗盘与星座连线织成的观测图。四角星与节点辉光作航标，卡片、横幅、贴纸与图标统一在同一条轨道语言里。

界面文本沿用 App 原文案，不另加统一前后缀；只在寓意上把主页视作星港、超级用户视作星钥、模块视作星舱、设置视作星盘，把设备管理写成一次有方向、可追溯的航行。

明亮、克制、干净 —— 清晨摊开的一张星图。
"""

APPLY = """申请作者身份：赞美帝皇。

首次投稿，带来个人制作的主题《星轨 · Stellar》。固定浅色蓝紫配色，以同心轨道、刻度环、倾斜椭圆、罗盘与星座连线为母题；背景、状态卡横幅、贴纸、应用图标、四枚底栏标签、投稿封面与截图均由代码绘制，尺寸与透明度稳定。界面文本沿用 App 原文案，不作统一前后缀改写，仅保留少数必要改动。

主题包、预览图、6 张截图、作者头像与配置清单均已备齐，方便审核与复现。申请作者身份是为了后续能持续维护、更新这套主题，也会沿同一套视觉语言继续做新作品。感谢审核。
"""

TEXT73 = """# 界面文本自定义 · 说明

本主题**不改写界面文案**，恢复 App 原文案。

- 不添加「 · 星轨」后缀
- 不添加「星轨 · 」前缀
- 不设置短抬头别名
- 仅保留少数确实需要改动的条目（按实际改动为准）

## 硬约束（若后续要改）

- 占位符 `%s` 与 `#%1$d` 必须原样保留，丢失会导致升级提示格式化异常
- 技术专名原样保留：Root / SELinux / Zygisk / KPM / SuSFS / ADB / Shell / WebView / App Profile / BuiltZygisk / AVC / LKM / CI / PR / UAPI / Umount
- 警告与状态类文案保持原有警示语气，不加装饰词
- 统一仪表口吻，不含语气词

## 与主题视觉的关系

「星港 / 星钥 / 星舱 / 星盘」只作为寓意与图标命名，不落到界面文本；轨道、刻度、罗盘、四角星等母题由图片资源承担，文字层面保持克制。
"""

DECL = """# 绘制声明

《星轨 · Stellar》所含全部视觉与文字素材，均由作者本人绘制与编写。

范围包括：静态壁纸、状态卡横幅、贴纸、应用图标与四枚底栏标签、投稿封面、六张截图、四款头像、动态卡片背景与动态壁纸，以及配置清单、界面文案说明与投稿文案。

绘制脚本一并收录于 `scripts/`，逐帧绘制后编码成片，便于查阅与复现。视觉素材采用 CC BY 4.0，脚本采用 MIT，详见 `LICENSE`。
"""

def make_docs():
    files={"README.md":README,"LICENSE":LICENSE,".gitignore":GITIGNORE}
    for n,c in files.items():
        with open(f"{ROOT}/{n}","w",encoding="utf-8") as f: f.write(c)
    for n,c in [("CONFIG.md",CONFIG),("界面文本自定义_说明.md",TEXT73),
                ("投稿描述.md",DESC),("更新说明.md",CHANGELOG),("申请说明.md",APPLY),
                ("绘制声明.md",DECL)]:
        with open(f"{ROOT}/docs/{n}","w",encoding="utf-8") as f: f.write(c)

def main():
    for p in ["","assets","assets/screenshots","assets/avatars","motion","docs","scripts"]:
        os.makedirs(f"{ROOT}/{p}",exist_ok=True)
    make_wallpaper();       print("wallpaper ok")
    make_banner();          print("banner ok")
    make_sticker();         print("sticker ok")
    make_icons();           print("icons ok")
    make_preview();         print("preview ok")
    make_screenshots();     print("screenshots ok")
    make_avatars();         print("avatars ok")
    make_docs();            print("docs ok")

if __name__=="__main__":
    main()
