import os, math, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def blend(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1:
            px[i], px[i+1], px[i+2] = c
        else:
            px[i] = int(px[i] * (1-a) + c[0] * a)
            px[i+1] = int(px[i+1] * (1-a) + c[1] * a)
            px[i+2] = int(px[i+2] * (1-a) + c[2] * a)

def rect(x0, y0, x1, y1, c, a=1.0):
    for y in range(max(0,int(y0)), min(H,int(y1))):
        for x in range(max(0,int(x0)), min(W,int(x1))):
            blend(x, y, c, a)

def ellipse(cx, cy, rx, ry, c, a=1.0, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + 2
    for y in range(max(0,int(cy-R)), min(H,int(cy+R+1))):
        for x in range(max(0,int(cx-R)), min(W,int(cx+R+1))):
            dx, dy = x-cx, y-cy
            u = dx*cr + dy*sr
            v = -dx*sr + dy*cr
            if (u/rx)**2 + (v/ry)**2 <= 1:
                blend(x, y, c, a)

def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)

def ring(cx, cy, rx, ry, thick, c, a=1.0, rot=0.0, a0=0, a1=6.2832):
    steps = 900
    for i in range(steps+1):
        t = a0 + (a1-a0) * i / steps
        # point on rotated ellipse
        ex, ey = rx*math.cos(t), ry*math.sin(t)
        cr, sr = math.cos(rot), math.sin(rot)
        x, y = cx + ex*cr - ey*sr, cy + ex*sr + ey*cr
        circle(x, y, thick/2, c, a)

def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0,int(min(ys))), min(H,int(max(ys))+1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1,y1 = pts[i]; x2,y2 = pts[(i+1)%n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(max(0,int(nodes[i])), min(W,int(nodes[i+1])+1)):
                blend(x, y, c, a)

def line(x1,y1,x2,y2,thick,c,a=1.0):
    d = max(1, int(math.hypot(x2-x1,y2-y1)*2))
    for i in range(d+1):
        t=i/d
        circle(x1+(x2-x1)*t, y1+(y2-y1)*t, thick/2, c, a)

def curve(pts, thick, c, a=1.0):
    # quadratic-ish smoothing through points via catmull sampling
    P = [pts[0]] + pts + [pts[-1]]
    for s in range(len(P)-3):
        for i in range(41):
            t=i/40
            x = 0.5*((2*P[s+1][0])+(-P[s][0]+P[s+2][0])*t+(2*P[s][0]-5*P[s+1][0]+4*P[s+2][0]-P[s+3][0])*t*t+(-P[s][0]+3*P[s+1][0]-3*P[s+2][0]+P[s+3][0])*t**3)
            y = 0.5*((2*P[s+1][1])+(-P[s][1]+P[s+2][1])*t+(2*P[s][1]-5*P[s+2][1]+4*P[s+3][1]-P[s+3][1])*0+(2*P[s][1]-5*P[s+1][1]+4*P[s+2][1]-P[s+3][1])*t*t+(-P[s][1]+3*P[s+1][1]-3*P[s+2][1]+P[s+3][1])*t**3)
            circle(x,y,thick/2,c,a)

# palette
CREAM=(250,238,214); WALL=(244,222,188); WALL2=(236,205,165)
WOOD=(146,92,54); WOOD2=(122,74,42); WOODL=(176,118,70)
ORANGE=(238,145,52); ORANGE2=(216,112,34); DARK=(92,52,30)
CREAMCAT=(255,240,214); PINK=(244,150,150); BROWN=(74,42,24)
COFFEE=(92,48,24); COFFEE2=(122,70,34); TEAL=(38,128,128); TEALD=(24,96,102)
INK=(52,38,30); GOLD=(250,196,64)

def background():
    for y in range(H):
        t=y/H
        c=tuple(int(WALL[i]*(1-t)+WALL2[i]*t) for i in range(3))
        rect(0,y,W,y+1,c)
    # soft light blob
    ellipse(760,210,430,300,(255,246,220),0.35)
    ellipse(200,150,330,240,(255,248,228),0.25)
    # wall tiles faint
    for x in range(0,W,128):
        line(x,0,x,640,3,(225,195,155),0.55)
    for y in range(0,660,128):
        line(0,y,W,y,3,(225,195,155),0.55)
    # crooked picture frame (another casualty) top right
    poly([(700,78),(922,58),(936,238),(714,262)],(120,76,44))
    poly([(722,98),(902,82),(912,220),(734,240)],(190,220,214))
    ellipse(815,150,52,38,(250,210,90))
    poly([(740,232),(800,160),(850,205),(885,170),(908,228)],(92,150,120))
    line(700,78,936,238,4,(90,56,32),0.6)
    # hanging plant top left
    line(118,0,118,92,5,(110,80,50))
    poly([(70,92),(166,92),(148,168),(88,168)],(190,96,62))
    rect(62,82,174,104,(210,112,70))
    for (x,y,rx,ry,r) in [(70,70,58,24,-0.7),(118,48,62,26,0),(170,72,56,24,0.7),(92,92,50,20,-0.4),(150,94,50,20,0.4)]:
        ellipse(x,y,rx,ry,(74,150,92),1,r)
    # window light stripes on wall
    for i in range(3):
        poly([(560+i*120,0),(640+i*120,0),(470+i*120,640),(390+i*120,640)],(255,252,235),0.10)
    # table
    rect(0,640,W,H,WOOD)
    rect(0,640,W,668,WOODL)
    for y in (720,800,884,962):
        line(0,y,W,y,5,WOOD2,0.7)
    for (x,y,l) in [(80,700,220),(520,762,260),(140,846,300),(620,930,240),(60,980,200)]:
        curve([(x,y),(x+l*0.4,y-6),(x+l,y+4)],4,WOOD2,0.45)
    # table edge shadow under scene
    ellipse(512,902,470,86,(70,40,22),0.28)

def spill():
    # glossy coffee puddle spreading from mug toward cat, with drips
    ellipse(735,862,265,62,COFFEE)
    ellipse(640,884,210,48,COFFEE)
    ellipse(835,838,180,44,COFFEE2)
    ellipse(520,902,120,30,COFFEE)
    ellipse(920,896,92,28,COFFEE)
    ellipse(700,848,150,26,(150,92,48),0.75)
    ellipse(620,872,90,16,(170,112,62),0.65)
    # drips / splashes
    for (x,y,r) in [(452,888,13),(486,922,9),(958,842,11),(990,884,8),(560,838,8),(880,930,10),(410,918,7)]:
        circle(x,y,r,COFFEE)
    for (x,y) in [(500,850),(950,810),(600,820)]:
        line(x,y,x-14,y-26,6,COFFEE)
        circle(x-16,y-30,7,COFFEE)
    # coffee paw-print trail: from mug, straight to the cat. Damning.
    prints=[(612,846,-0.4),(548,868,0.3),(492,848,-0.3),(440,874,0.25)]
    for (x,y,r) in prints:
        ellipse(x,y,17,13,COFFEE2,0.92,r)
        for dx,dy in [(-16,-14),(-5,-19),(7,-19),(17,-13)]:
            ellipse(x+dx,y+dy,6,8,COFFEE2,0.92,r)

def mug():
    # tipped mug on its side, mouth facing left/down toward spill
    # shadow
    ellipse(800,880,190,36,(60,34,18),0.35)
    # handle behind, sticking up-right
    ring(905,712,72,88,30,TEALD,1,0.5,-1.2,2.4)
    ring(905,712,72,88,16,TEAL,1,0.5,-1.2,2.4)
    # body: rotated rounded shape via polygon + ellipses
    poly([(672,700),(872,640),(918,800),(716,866)],TEAL)
    ellipse(792,752,150,104,TEAL,1,-0.28)
    ellipse(792,740,150,96,(52,148,148),1,-0.28)
    # stripes on mug
    curve([(730,668),(760,760),(742,850)],20,(250,220,140),0.95)
    curve([(810,648),(842,742),(824,828)],20,(250,220,140),0.95)
    # mouth rim (left end)
    ellipse(682,782,58,96,TEALD,1,-0.28)
    ellipse(682,782,44,80,(250,240,220),1,-0.28)
    ellipse(686,786,34,64,COFFEE,1,-0.28)
    ellipse(676,756,16,30,(150,92,48),0.8,-0.28)
    # base rim right end
    ellipse(904,720,34,86,TEALD,1,-0.28)
    ellipse(904,720,22,68,(52,148,148),1,-0.28)
    # highlight
    curve([(720,690),(800,662),(868,668)],14,(255,255,255),0.35)
    # coffee still pouring out in a glossy ribbon
    curve([(668,812),(640,848),(648,884)],26,COFFEE)
    curve([(660,820),(640,850),(646,880)],10,COFFEE2)
    # faint steam curls rising clear of the mug (fresh spill!)
    for x in (660,740):
        curve([(x,640),(x-18,596),(x+14,556),(x-6,518)],7,(255,255,255),0.4)

def cat():
    # shadow
    ellipse(348,900,240,52,(60,34,18),0.35)
    # tail curled around front, tip thumping guiltily
    curve([(180,820),(150,900),(300,938),(500,920),(560,878)],58,ORANGE)
    curve([(180,820),(150,900),(300,938),(500,920),(560,878)],58,ORANGE)
    for (x,y) in [(205,884),(300,918),(410,922),(505,902)]:
        line(x,y-24,x+10,y+24,16,ORANGE2)
    ellipse(562,874,42,30,CREAMCAT,1,-0.4)
    # body: upright pear, sitting very, very properly
    ellipse(348,700,205,235,ORANGE)
    ellipse(348,742,128,178,CREAMCAT)
    # haunches
    ellipse(192,812,92,112,ORANGE,1,0.25)
    ellipse(508,812,92,112,ORANGE,1,-0.25)
    # body stripes
    for (x1,y1,x2,y2) in [(178,620,238,648),(168,700,232,722),(520,620,462,648),(532,700,468,722)]:
        line(x1,y1,x2,y2,18,ORANGE2)
    # front legs straight down, paws pressed neatly together: NOT touching anything
    rect(292,700,340,884,ORANGE)
    rect(360,700,408,884,ORANGE)
    ellipse(316,884,40,26,CREAMCAT)
    ellipse(384,884,40,26,CREAMCAT)
    line(350,720,350,872,7,ORANGE2,0.8)
    for x in (300,316,332,368,384,400):
        line(x,872,x,892,5,(190,150,120))
    # one front paw has coffee on it. Coincidence, surely.
    ellipse(398,884,20,15,COFFEE,0.9)
    circle(412,872,7,COFFEE)
    # ears, tall and alert (drawn wide so they clear the head)
    poly([(196,420),(216,222),(356,318)],ORANGE)
    poly([(500,420),(480,222),(340,318)],ORANGE)
    poly([(232,380),(244,272),(322,332)],PINK)
    poly([(464,380),(452,272),(374,332)],PINK)
    # head: big round, tilted slightly away from the crime scene
    ellipse(348,448,196,178,ORANGE)
    # ear tips re-asserted over head edge
    poly([(216,300),(228,232),(300,300)],ORANGE)
    poly([(480,300),(468,232),(396,300)],ORANGE)
    poly([(238,292),(246,258),(282,296)],PINK)
    poly([(458,292),(450,258),(414,296)],PINK)
    ellipse(348,520,128,96,CREAMCAT)
    # forehead stripes
    for dx in (-64,-22,22,64):
        line(348+dx,292,348+dx*0.8,352,17,ORANGE2)
    # cheek stripes
    for (x1,y1,x2,y2) in [(168,470,228,486),(176,522,232,526),(528,470,468,486),(520,522,464,526)]:
        line(x1,y1,x2,y2,15,ORANGE2)
    # HUGE innocent eyes, pupils slid sideways AWAY from mug (looking at nothing, officer)
    for cx in (272,424):
        ellipse(cx,452,58,66,(255,255,255))
        ellipse(cx,452,58,66,(255,255,255))
        ring(cx,452,58,66,7,INK)
        # iris pushed to far left edge of each eye
        circle(cx-30,446,30,(74,168,92))
        circle(cx-34,446,16,INK)
        circle(cx-42,434,8,(255,255,255))
        circle(cx-22,460,5,(255,255,255),0.9)
    # raised innocent brows, arched high in the middle
    curve([(222,378),(272,344),(322,376)],9,ORANGE2)
    curve([(374,376),(424,344),(474,378)],9,ORANGE2)
    # nose + tiny flat "who, me?" mouth
    poly([(330,526),(366,526),(348,548)],(232,110,120))
    curve([(348,548),(348,562),(326,570)],7,INK)
    curve([(348,548),(348,562),(372,568)],7,INK)
    # blush
    ellipse(216,540,36,20,PINK,0.55)
    ellipse(482,540,36,20,PINK,0.55)
    # whiskers, all perfectly still
    for (x1,y1,x2,y2) in [(250,532,128,506),(248,552,126,556),(254,572,150,604),
                          (446,532,568,506),(448,552,570,556),(442,572,546,604)]:
        line(x1,y1,x2,y2,6,(255,252,244),0.95)
    # tilted halo: the finishing touch of innocence
    ring(348,238,104,30,17,(214,150,40),1,-0.16)
    ring(348,236,104,30,10,GOLD,1,-0.16)
    ellipse(300,222,44,10,(255,240,180),0.8,-0.16)
    # sparkle of purity
    for (x,y,s) in [(150,300,20),(560,300,16),(520,180,13)]:
        poly([(x,y-s),(x+s*0.28,y-s*0.28),(x+s,y),(x+s*0.28,y+s*0.28),(x,y+s),(x-s*0.28,y+s*0.28),(x-s,y),(x-s*0.28,y-s*0.28)],(255,236,160),0.95)

FONT = {
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 'C':["01110","10001","10000","10000","10000","10001","01110"],
 'D':["11100","10010","10001","10001","10001","10010","11100"],
 'E':["11111","10000","10000","11110","10000","10000","11111"],
 'G':["01110","10001","10000","10111","10001","10001","01111"],
 'H':["10001","10001","10001","11111","10001","10001","10001"],
 'I':["01110","00100","00100","00100","00100","00100","01110"],
 'K':["10001","10010","10100","11000","10100","10010","10001"],
 'L':["10000","10000","10000","10000","10000","10000","11111"],
 'M':["10001","11011","10101","10101","10001","10001","10001"],
 'N':["10001","11001","10101","10011","10001","10001","10001"],
 'O':["01110","10001","10001","10001","10001","10001","01110"],
 'R':["11110","10001","10001","11110","10100","10010","10001"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'T':["11111","00100","00100","00100","00100","00100","00100"],
 'W':["10001","10001","10001","10101","10101","11011","10001"],
 ' ':["00000"]*7, '.':["00000","00000","00000","00000","00000","01100","01100"],
}

def text(s, cx, y, scale, c):
    w = len(s) * 6 * scale - scale
    x = cx - w // 2
    for ch in s:
        g = FONT[ch]
        for r in range(7):
            for col in range(5):
                if g[r][col] == '1':
                    rect(x+col*scale, y+r*scale, x+(col+1)*scale, y+(r+1)*scale, c)
        x += 6 * scale

def caption():
    # deadpan caption plaque, like evidence label
    rect(112,946,912,1006,(58,40,28))
    rect(120,952,904,1000,(252,244,224))
    text("IT WAS LIKE THAT WHEN I GOT HERE.", 512, 962, 4, INK)

def save(path):
    raw = b''.join(b'\x00' + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t+d) & 0xffffffff)
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

def main():
    background()
    spill()
    mug()
    cat()
    caption()
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, 'entry.png')
    n = save(path)
    with open(path, 'rb') as f:
        head = f.read(8)
    assert head[:4] == b'\x89PNG' and 0 < n <= 1048576, n
    print('entry.png', W, H, n, 'bytes')

if __name__ == '__main__':
    main()
