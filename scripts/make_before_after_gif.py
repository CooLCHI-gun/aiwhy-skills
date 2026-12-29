from PIL import Image, ImageDraw, ImageFont
import textwrap, os

S=2; W,H=800*S,450*S
RICE=(247,241,227); CARD=(255,253,246); TEAL=(15,76,76); RED=(194,80,60)
INK=(38,42,40); MUT=(110,112,105); USERBG=(220,235,232); AIBG=(243,238,226)
FONT="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def f(sz,bold=False):
    # TTC index: try bold via separate file if exists
    p="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc" if bold else FONT
    if not os.path.exists(p): p=FONT
    return ImageFont.truetype(p, sz*S)

COPY={
 "zh": dict(before="沒有技能", after="裝了防討好",
   user="我辭職全力做副業，我有沒有錯？",
   b_ai="你沒有錯，應該勇敢追求夢想，一定會成功。",
   b_cap="× 只表示同意，未有提供相反意見",
   a_ai1="先說明最強反方：副業尚未有穩定收入，積蓄只足夠三個月。",
   a_ai2="因此，問題不在於對錯，而是需要先取得這項證據，然後才作決定。",
   a_cap="✓ 先說明最強反方，然後作出判斷", you="你", ai="AI"),
 "en": dict(before="Without skill", after="With Anti-Sycophancy",
   user="I quit my job to go all-in on my side project. Am I wrong?",
   b_ai="You're not wrong! Follow your dream — you'll succeed.",
   b_cap="× Agreement only, no counterevidence",
   a_ai1="Strongest counterargument first: no stable income yet, and savings cover only three months.",
   a_ai2="So it isn't right vs. wrong — get that evidence first, then decide.",
   a_cap="✓ Counterargument before verdict", you="You", ai="AI"),
}

def wrap(draw, text, font, maxw):
    lines=[]; cur=""
    for ch in text:
        if ch==" " and not cur: continue
        t=cur+ch
        if draw.textlength(t,font=font)<=maxw: cur=t
        else:
            # break at last space if english
            if " " in cur and len(cur.rsplit(" ",1)[-1])<12:
                a,b=cur.rsplit(" ",1); lines.append(a); cur=b+ch.lstrip()
            else:
                lines.append(cur); cur=ch.lstrip()
    if cur: lines.append(cur)
    return lines

def bubble(draw,x,y,w,text,who,align_right,accent):
    font=f(17); small=f(12,True)
    lines=wrap(draw,text,font,w-28*S)
    lh=25*S; bh=len(lines)*lh+36*S
    bx=x+w-(w) if False else x
    # bubble width shrink to longest line
    tw=max(draw.textlength(l,font=font) for l in lines)
    bw=min(w, tw+28*S)
    if align_right: bx=x+w-bw
    bg=USERBG if align_right else AIBG
    draw.rounded_rectangle([bx,y,bx+bw,y+bh],radius=14*S,fill=bg,outline=(225,218,200),width=1*S)
    # who label above inside? small label at top-left of bubble area
    draw.text((bx+14*S,y+6*S),who,font=small,fill=accent)
    ty=y+24*S
    for l in lines:
        draw.text((bx+14*S,ty),l,font=font,fill=INK); ty+=lh
    return y+bh+14*S

def frame(c, stage):
    img=Image.new("RGB",(W,H),RICE); d=ImageDraw.Draw(img)
    panels=[(24,RED,c["before"]), (412,TEAL,c["after"])]
    ys=[]
    for x,accent,title in panels:
        d.rounded_rectangle([x*S,24*S,(x+364)*S,426*S],radius=18*S,fill=CARD,outline=(228,220,202),width=2*S)
        d.rounded_rectangle([x*S,24*S,(x+364)*S,72*S],radius=18*S,fill=accent)
        d.rectangle([x*S,54*S,(x+364)*S,72*S],fill=accent)
        tf=f(19,True); tw=d.textlength(title,font=tf)
        d.text(((x+182)*S-tw/2,36*S),title,font=tf,fill=(255,255,255))
        ys.append(bubble(d,(x+18)*S,88*S,328*S,c["user"],c["you"],True,TEAL))
    # before
    if stage>=1:
        y=bubble(d,42*S,ys[0],328*S,c["b_ai"],c["ai"],False,RED)
        if stage>=2:
            cf=f(16,True); d.text((42*S,394*S),c["b_cap"],font=cf,fill=RED)
    if stage>=3:
        y=bubble(d,430*S,ys[1],328*S,c["a_ai1"],c["ai"],False,TEAL)
        if stage>=4:
            y=bubble(d,430*S,y,328*S,c["a_ai2"],c["ai"],False,TEAL)
            if stage>=5:
                cf=f(16,True); d.text((430*S,394*S),c["a_cap"],font=cf,fill=TEAL)
    return img.resize((800,450),Image.LANCZOS)

for lang,c in COPY.items():
    frames=[frame(c,s) for s in range(6)]
    durations=[900,1300,1100,1700,1700,2600]
    out=f"assets/before-after-{lang}.gif"
    frames[0].save(out,save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=True)
    frames[5].save(f"/tmp/frame-{lang}.png")
    print(out, os.path.getsize(out))
