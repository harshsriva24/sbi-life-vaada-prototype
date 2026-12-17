"""Builds the IdeationX 3.0 idea-screening deck (native, editable PPTX).
Slides: 1 Cover · 2 Diagnosis · 3 Solution + impact + feasibility · 4 Thank you · 5-9 Annexures.
Run:  python3 build_deck.py     (needs python-pptx + Pillow; numbers come from impact_model.py)"""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import impact_model as IM

HERE = pathlib.Path(__file__).parent; ROOT = HERE.parent
A = HERE/"assets"; TEAM = ROOT/"assets"/"team"; LOGO = ROOT/"assets"/"logos"
PROTO_URL = "github.com/harshsriva24/sbi-life-vaada-prototype"      # updated after the repo is created
FONT = "Arial"
M = IM.compute(); R3 = M['rows']; TOT = M['tot']

# ---------- palette ----------
def rgb(h): h=h.lstrip('#'); return RGBColor(int(h[0:2],16),int(h[2:4],16),int(h[4:6],16))
WHITE="FFFFFF"; MUTE="B9B4E6"; INK="130E45"; CARD="1B1560"; CARD2="241B7A"; LINE="3A31A0"
MAG="FF4F9A"; CYAN="3CC8FF"; MINT="3FE0B5"; AMBER="FFC857"; CORAL="FF7A59"

# ---------- backgrounds (generated once) ----------
def make_bg(name, glow=((1500,900,MAG,0.55),(150,60,"2A9AD6",0.45))):
    p = A/name
    W,H = 1920,1080
    base = Image.new("RGB",(W,H),(19,14,69))
    px = base.load()
    for y in range(H):                      # vertical indigo gradient
        t=y/H; r=int(19+(43-19)*t); g=int(14+(19-14)*t); b=int(69+(104-69)*t)
        for x in range(0,W): px[x,y]=(r,g,b)
    for cx,cy,col,al in glow:               # soft coloured glows
        layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
        c=tuple(int(col[i:i+2],16) for i in (0,2,4))
        d.ellipse((cx-520,cy-420,cx+520,cy+420),fill=c+(int(255*al*0.35),))
        layer=layer.filter(ImageFilter.GaussianBlur(160)); base.paste(layer,(0,0),layer)
    base.save(p); return p
BG = make_bg("bg.png"); BG_COVER = make_bg("bg_cover.png",((1550,300,MAG,0.8),(250,950,"2A9AD6",0.6)))

# Devanagari wordmark for the cover, drawn as an image so it never depends on the viewer's fonts
def hindi_img(text, path, size=260, color=(255,255,255)):
    for f in ("/System/Library/Fonts/Kohinoor.ttc","/System/Library/Fonts/Supplemental/DevanagariMT.ttc","/System/Library/Fonts/ITFDevanagari.ttc"):
        try: font=ImageFont.truetype(f,size); break
        except Exception: font=None
    if not font: return None
    im=Image.new("RGBA",(1400,int(size*1.6)),(0,0,0,0)); d=ImageDraw.Draw(im); d.text((10,10),text,font=font,fill=color+(255,))
    im=im.crop(im.getbbox()); im.save(path); return path
HI = hindi_img("वादा", A/"vaada_hi.png")

prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

# ---------- helpers ----------
def R(s,x,y,w,h,fill=CARD,line=LINE,rad=0.12,lw=0.75,shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    sh=s.shapes.add_shape(shape,Inches(x),Inches(y),Inches(w),Inches(h))
    if shape==MSO_SHAPE.ROUNDED_RECTANGLE: sh.adjustments[0]=min(0.5,rad/min(w,h))
    if fill: sh.fill.solid(); sh.fill.fore_color.rgb=rgb(fill)
    else: sh.fill.background()
    if line: sh.line.color.rgb=rgb(line); sh.line.width=Pt(lw)
    else: sh.line.fill.background()
    sh.shadow.inherit=False
    return sh
def T(s,x,y,w,h,paras,size=10,color=WHITE,bold=False,align="l",anchor="t",ls=None,italic=False,after=0):
    tb=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=tb.text_frame; tf.word_wrap=True
    tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
    tf.vertical_anchor={"t":MSO_ANCHOR.TOP,"m":MSO_ANCHOR.MIDDLE,"b":MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras,str): paras=[paras]
    for i,p in enumerate(paras):
        para=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        para.alignment={"l":PP_ALIGN.LEFT,"c":PP_ALIGN.CENTER,"r":PP_ALIGN.RIGHT}[align]
        if ls: para.line_spacing=ls
        para.space_after=Pt(after)
        runs=p if isinstance(p,list) else [(p,{})]
        for txt,o in runs:
            r=para.add_run(); r.text=txt; f=r.font; f.name=FONT; f.size=Pt(o.get("size",size))
            f.bold=o.get("bold",bold); f.italic=o.get("italic",italic); f.color.rgb=rgb(o.get("color",color))
    return tb
def PIC(s,path,x,y,h=None,w=None):
    kw={}
    if h: kw["height"]=Inches(h)
    if w: kw["width"]=Inches(w)
    return s.shapes.add_picture(str(path),Inches(x),Inches(y),**kw)
def bg(s,path=BG): s.shapes.add_picture(str(path),0,0,prs.slide_width,prs.slide_height)
def label(s,x,y,w,text,color=CYAN): T(s,x,y,w,0.25,[[(text,{"bold":True,"color":color,"size":9})]])
def lockup(s,x=0.45,y=0.28,scale=1.0,tone=WHITE):
    """SBI Life wordmark redrawn for this concept: blue keyhole disc + name."""
    d=0.3*scale
    c=R(s,x,y,d,d,fill="2A9AD6",line=None,shape=MSO_SHAPE.OVAL)
    h=R(s,x+d*0.36,y+d*0.2,d*0.28,d*0.28,fill=WHITE,line=None,shape=MSO_SHAPE.OVAL)
    t=R(s,x+d*0.42,y+d*0.42,d*0.16,d*0.36,fill=WHITE,line=None,shape=MSO_SHAPE.RECTANGLE)
    T(s,x+d+0.08,y-0.01,2.2,d+0.05,[[("SBI ",{"bold":True,"color":tone,"size":15*scale}),("Life",{"bold":True,"color":MAG,"size":15*scale})]],anchor="m")
def header(s,active,title):
    for i,(n,t) in enumerate([("01","DIAGNOSIS"),("02","SOLUTION")]):
        on=(i==active)
        R(s,0.45+i*1.55,0.3,1.45,0.3,fill=MAG if on else None,line=None if on else LINE,rad=0.15)
        T(s,0.45+i*1.55,0.3,1.45,0.3,[[(n+"  ",{"bold":True,"size":9}),(t,{"bold":True,"size":9})]],color=WHITE if on else MUTE,align="c",anchor="m")
    T(s,7.4,0.28,5.5,0.3,[[("SBI Life ",{"bold":True,"size":10}),("IdeationX 3.0",{"bold":True,"color":MAG,"size":10}),("   ·   Team Challengers · IMT Ghaziabad",{"color":MUTE,"size":9})]],align="r",anchor="m")
    T(s,0.45,0.72,12.45,0.95,title,size=21,bold=True,ls=1.02)
def footer(s,n,note):
    T(s,0.45,7.14,10.9,0.25,note,size=7.5,color=MUTE)
    T(s,12.0,7.14,0.9,0.25,f"{n}",size=8,color=MUTE,align="r")
def tile(s,x,y,w,h,big,cap,color,src=None,bigw=1.4,bigsize=24):
    R(s,x,y,w,h,fill=CARD)
    T(s,x+0.14,y,bigw,h,[[(big,{"bold":True,"color":color,"size":bigsize})]],anchor="m")
    cy=y+0.1; ch=h-0.2
    T(s,x+0.14+bigw,cy,w-bigw-0.26,ch,[[(cap,{"size":9.5})]]+([[(src,{"size":7,"color":MUTE})]] if src else []),anchor="m",ls=1.0,after=2)
def bar(s,x,y,w,lab,val,color,note=None,maxv=100):
    T(s,x,y,w,0.2,[[(lab,{"size":9.5})]])
    R(s,x,y+0.25,w-0.6,0.13,fill="2B2290",line=None,rad=0.06)
    R(s,x,y+0.25,max(0.08,(w-0.6)*val/maxv),0.13,fill=color,line=None,rad=0.06)
    T(s,x+w-0.55,y+0.17,0.55,0.3,[[(note or f"{val}%",{"bold":True,"color":color,"size":12})]],align="r")
def strip(s,y,head,text,color=MAG):
    R(s,0.45,y,12.43,0.62,fill=CARD2,line=color,lw=1.25,rad=0.1)
    T(s,0.65,y,1.5,0.62,[[(head,{"bold":True,"color":color,"size":10})]],anchor="m")
    T(s,2.0,y,10.7,0.62,text,size=11,anchor="m",ls=1.0)
def phone(s,name,x,y,h): return PIC(s,A/f"{name}.png",x,y,h=h)
def circ(s,n,x,y,d): return PIC(s,TEAM/f"c_{n}.png",x,y,w=d)
def lines(*xs): return list(xs)
TEAMS=[("harsh","Harsh Srivastava"),("shwetambara","Shwetambara Sahay"),("shivam","Shivam Jhamb"),("tanish","Tanish Bhadury")]
SRC_COMMON="Sources on Annexure 5."

# =====================================================================
# 1 · COVER
# =====================================================================
s=prs.slides.add_slide(BLANK); bg(s,BG_COVER)
lockup(s,0.55,0.5,1.35)
T(s,0.55,1.05,6,0.3,[[("IdeationX 3.0  ·  Where Great Minds Multiply",{"color":MUTE,"size":11})]])
R(s,10.95,0.42,1.95,0.78,fill=WHITE,line=None,rad=0.12); PIC(s,LOGO/"imt-logo.png",11.03,0.5,h=0.62)
T(s,0.55,2.0,8.5,0.3,[[("IDEA SCREENING SUBMISSION   ·   INSURANCE FOR ALL BY 2047",{"bold":True,"color":CYAN,"size":11})]])
T(s,0.5,2.3,6.8,1.6,[[("Vaada",{"bold":True,"size":84})]])
if HI: PIC(s,HI,3.95,2.72,h=0.78)
T(s,0.55,3.95,6.2,0.9,[[("Protect the promises you have made.",{"bold":True,"size":22})]],ls=1.0)
T(s,0.55,4.85,6.0,1.2,[[("A first-salary entry point inside SBI Life SmartCare: a ₹3-a-day start, cover that grows with life, and a family that knows the promise exists.",{"size":12.5,"color":MUTE})]],ls=1.12)
for i,(k,nm) in enumerate(TEAMS):
    x=0.55+i*1.62; circ(s,k,x,5.95,0.72); T(s,x-0.18,6.72,1.1,0.4,[[(nm.split()[0],{"bold":True,"size":9}),],[(nm.split()[1],{"size":8,"color":MUTE})]],align="c")
T(s,6.9,6.1,3,0.3,[[("Team Challengers",{"bold":True,"size":12,"color":MAG})]])
T(s,6.9,6.42,4,0.3,[[("IMT Ghaziabad · PGDM",{"size":10,"color":MUTE})]])
phone(s,"map_sum",9.6,0.2+1.0,5.6)
phone(s,"stepup",11.4,2.1,4.9) if False else None

# =====================================================================
# 2 · DIAGNOSIS
# =====================================================================
s=prs.slides.add_slide(BLANK); bg(s)
header(s,0,[[("Young India is not refusing cover. It has nowhere to start: ",{}),("SmartCare begins at a policy number",{"color":MAG}),(", and a first-salary customer has none.",{})]])
# A · the gap
label(s,0.45,1.72,3.8,"A  ·  THE GAP IN NUMBERS")
tiles=[("85% → 28%","aware of life insurance, but own a policy",CYAN,"Policybazaar survey, Mar 2023, via Statista"),
       (">90%","mortality protection gap among 26–35 year-olds",CORAL,"Society of Actuaries, Jun 2025, citing Swiss Re"),
       ("22–40","the age band SBI Life says will drive category growth",AMBER,"SBI Life CEO and Chief of Brand, Jan 2026"),
       ("2.7%","life insurance penetration of GDP, FY25 (3.2% in FY22)",MINT,"IRDAI, via Statista")]
for i,(b,c,col,src) in enumerate(tiles): tile(s,0.45,2.0+i*1.1,3.8,1.0,b,c,col,src,bigw=1.7 if i==0 else 1.45,bigsize=20 if i==0 else 24)
# B · what we heard
label(s,4.45,1.72,4.7,"B  ·  WHAT WE HEARD  (our survey, n=31, Nov 2026)")
bx=4.45; bw=4.7
bar(s,bx,2.02,bw,"Trust family or friends a lot to explain insurance honestly",61,MINT)
bar(s,bx,2.5,bw,"Trust the insurer's own app or website a lot",32,CORAL)
bar(s,bx,2.98,bw,"Worry about data privacy when AI is involved",71,AMBER)
bar(s,bx,3.46,bw,"Prefer to buy with a person (26% fully online)",55,CYAN)
bar(s,bx,3.94,bw,"Late payers who cited forgetting or no reminder",100,MAG,note="5 of 5")
R(s,bx,4.55,bw,0.98,fill=CARD2,line=MAG,lw=1.0)
T(s,bx+0.15,4.6,bw-0.3,0.25,[[("THE 25–34 GROUP  (n=8, directional)",{"bold":True,"color":MAG,"size":8.5})]])
for i,(n,t_) in enumerate([("6 of 8","prefer UPI AutoPay"),("7 of 8","read WhatsApp easily"),("5 of 8","fine with AI behind an agent")]):
    xx=bx+0.15+i*1.5
    T(s,xx,4.85,1.45,0.3,[[(n,{"bold":True,"size":15,"color":WHITE})]]); T(s,xx,5.15,1.4,0.35,[[(t_,{"size":8.5,"color":MUTE})]],ls=1.0)
R(s,bx,5.62,bw,0.72,fill=CARD)
T(s,bx+0.15,5.66,bw-0.3,0.66,[[("“If it's hassle-free and doesn't give me a 1000 notifications everyday.”",{"italic":True,"size":9.5})],
   [("Student, 25–34, Odisha",{"size":7.5,"color":MUTE})]],ls=1.0,after=2)
# C · what SmartCare does today
label(s,9.35,1.72,3.6,"C  ·  WHAT SMARTCARE DOES TODAY")
phone(s,"login_today",9.35,2.0,3.35); phone(s,"login_vaada",11.2,2.0,3.35)
T(s,9.3,5.38,1.8,0.5,[[("Today",{"bold":True,"size":9,"color":CORAL})],[("Login needs a registered mobile, date of birth, captcha, OTP and a policy.",{"size":8,"color":MUTE})]],ls=1.0)
T(s,11.2,5.38,1.7,0.5,[[("With Vaada",{"bold":True,"size":9,"color":MINT})],[("A door for the customer with no policy yet.",{"size":8,"color":MUTE})]],ls=1.0)
T(s,9.35,5.98,3.5,0.35,[[("Play Store: 4.2★ · 8.47K reviews · 10 lakh+ installs. Every quick service is servicing: Pay Premium, Set Auto Debit, Revival.",{"size":7.5,"color":MUTE})]],ls=1.0)
strip(s,6.45,"SO WHAT",[[("Young India doesn't need convincing. It needs ",{}),("an entry point, a number it can see, and a bill it can carry.",{"bold":True,"color":MAG}),(" Barriers named: premiums feel too high, no urgency, prefer FD or gold, family decides.",{})]])
footer(s,2,"Primary research: Google Form shared on our own networks, Nov 2026, n=31 (74% aged 45–64, none under 25), so we treat it as direction, not proof. 25–34 sub-group n=8. "+SRC_COMMON)

# =====================================================================
# 3 · SOLUTION + IMPACT + FEASIBILITY
# =====================================================================
s=prs.slides.add_slide(BLANK); bg(s)
header(s,1,[[("Vaada makes the first step a ",{}),("₹3-a-day promise",{"color":MAG}),(", lets cover grow with life, and tells the family it exists, built inside SmartCare on SBI Life's own product and channel.",{})]])
label(s,0.45,1.72,4.2,"THE SOLUTION  ·  FOUR MOVES")
mv=[("1","PROMISE MAP","List who you look after. One protection number, with every line of the sum shown.","Answers: no urgency, unclear need",MAG),
    ("2","START SMALL","From ₹3 a day. Debit lands the day after salary, by UPI AutoPay or SBI account.","Answers: premiums feel too high",CYAN),
    ("3","GROWS WITH YOU","Smart Shield Plus Future Proofing: raise cover at a home loan, marriage or baby, in one tap.","Uses an existing SBI Life product",AMBER),
    ("4","FAMILY KEY","Nominee gets a WhatsApp card and a claim kit. A person confirms before any policy is issued.","Answers: family decides, claim doubt",MINT)]
for i,(n,t_,d,tag,col) in enumerate(mv):
    y=2.0+i*1.1; R(s,0.45,y,4.2,1.0,fill=CARD)
    R(s,0.58,y+0.14,0.36,0.36,fill=col,line=None,shape=MSO_SHAPE.OVAL); T(s,0.58,y+0.14,0.36,0.36,[[(n,{"bold":True,"size":12,"color":INK})]],align="c",anchor="m")
    T(s,1.05,y+0.1,3.5,0.25,[[(t_,{"bold":True,"size":10.5})]])
    T(s,1.05,y+0.35,3.5,0.45,[[(d,{"size":8.7,"color":MUTE})]],ls=1.0)
    T(s,1.05,y+0.77,3.5,0.2,[[(tag,{"bold":True,"size":7.8,"color":col})]])
# phones (fan)
label(s,4.85,1.72,3.8,"INSIDE THE EXISTING APP")
phone(s,"map_sum",4.78,2.1,3.55); phone(s,"start",6.1,2.1,3.55); phone(s,"family",7.42,2.1,3.55)
T(s,4.85,5.72,1.4,0.4,[[("Promise Map",{"size":8.5,"bold":True,"color":MAG})]]); T(s,6.2,5.72,1.4,0.4,[[("Start small",{"size":8.5,"bold":True,"color":CYAN})]]); T(s,7.5,5.72,1.4,0.4,[[("Family Key",{"size":8.5,"bold":True,"color":MINT})]])
T(s,4.85,5.98,4.0,0.4,[[("Working prototype, English and Hindi: ",{"size":8.3,"color":MUTE}),(PROTO_URL,{"size":8.3,"bold":True,"color":WHITE})]],ls=1.0)
# impact
label(s,9.15,1.72,3.8,"IMPACT  ·  base case, team estimate")
kp=[(f"{TOT['pol']/1000:.0f}K","young first-time policyholders in 3 years (55K in Year 3)",MAG),
    (f"₹{TOT['ape']:.0f} cr",f"APE over 3 years on ₹{TOT['cost']:.0f} cr cost ({TOT['ape']/TOT['cost']:.1f}×)",CYAN),
    (f"₹{TOT['cover']/1000:.1f}K cr","new cover for first-time buyers",AMBER),
    (f"{R3[2]['maps']/1e7/IM.YONO_CR*100:.1f}%","of YONO's 10.5 cr users reach the Year-3 target",MINT)]
for i,(b,c,col) in enumerate(kp):
    xx=9.15+(i%2)*1.93; yy=2.0+(i//2)*1.07
    R(s,xx,yy,1.85,0.99,fill=CARD)
    T(s,xx+0.1,yy+0.06,1.7,0.42,[[(b,{"bold":True,"size":19,"color":col})]]); T(s,xx+0.1,yy+0.5,1.68,0.46,[[(c,{"size":8,"color":MUTE})]],ls=1.0)
label(s,9.15,4.2,3.8,"FEASIBILITY  ·  why SBI Life can ship it")
ft=[("Product exists","Smart Shield Plus (Aug 2025) already has Future Proofing."),
    ("Channel exists","Banca ≈60% of FY26 APE; 40,000+ partner branches; YONO 10.5 cr users."),
    ("An add-on, not a rebuild","Four modules inside SmartCare, which has 10 lakh+ installs."),
    ("Responsible by design","Consent off by default, nudge cap, a person confirms every sale.")]
for i,(h_,d) in enumerate(ft):
    y=4.47+i*0.48
    R(s,9.15,y+0.05,0.22,0.22,fill=MINT,line=None,shape=MSO_SHAPE.OVAL); T(s,9.15,y+0.05,0.22,0.22,[[("✓",{"bold":True,"size":9,"color":INK})]],align="c",anchor="m")
    T(s,9.47,y,3.45,0.48,[[(h_+"  ",{"bold":True,"size":8.8}),(d,{"size":8.3,"color":MUTE})]],ls=1.0)
strip(s,6.45,"THE PILOT",[[("6 months, 2 cities (one metro, one Tier-2), SBI salary-account customers aged 22–30, with a control group. ",{}),("Scale only if map-to-policy ≥ 3% and nudge opt-outs stay below 10%.",{"bold":True,"color":MAG})]],color=MINT)
footer(s,3,"Impact is a team estimate from a 3-year funnel (Annexure 2): 33 lakh Promise Maps → 55% finish → 3–5% start a policy; avg premium ₹4,676 a year. APE = annualised premium equivalent. "+SRC_COMMON)

# =====================================================================
# 4 · THANK YOU
# =====================================================================
s=prs.slides.add_slide(BLANK); bg(s,BG_COVER)
lockup(s,0.55,0.5,1.35)
T(s,0.55,1.7,6.5,1.2,[[("Thank you",{"bold":True,"size":60})]])
T(s,0.58,2.95,6.2,0.9,[[("Protect the promises you have made.",{"bold":True,"size":20,"color":MAG})]])
T(s,0.58,3.65,6.0,1.6,[[("Start small. Grow with life. Let your family know.",{"size":13,"color":MUTE})],
   [("Rules set the number, AI explains it, and a person confirms.",{"size":13,"color":MUTE})]],ls=1.15,after=4)
R(s,0.58,5.1,6.1,0.95,fill=CARD,line=LINE)
T(s,0.78,5.18,5.8,0.3,[[("TRY THE PROTOTYPE",{"bold":True,"size":8.5,"color":CYAN})]])
T(s,0.78,5.45,5.8,0.5,[[(PROTO_URL,{"bold":True,"size":13})],[("Concept prototype · not an official SBI Life app · demo data only",{"size":8,"color":MUTE})]],ls=1.05)
for i,(k,nm) in enumerate(TEAMS):
    x=7.55+(i%2)*2.7; y=1.35+(i//2)*2.55
    circ(s,k,x,y,1.75); T(s,x-0.35,y+1.82,2.45,0.5,[[(nm,{"bold":True,"size":12})],[("Team Challengers",{"size":9,"color":MUTE})]],align="c")
R(s,10.95,6.75,1.95,0.5,fill=WHITE,line=None,rad=0.1); PIC(s,LOGO/"imt-logo.png",11.0,6.79,h=0.42)
T(s,7.55,6.88,3.3,0.3,[[("IMT Ghaziabad · IdeationX 3.0",{"size":9,"color":MUTE})]])

# =====================================================================
# ANNEXURES
# =====================================================================
def annex_header(s,no,title,sub):
    R(s,0.45,0.3,1.45,0.3,fill=AMBER,line=None,rad=0.15); T(s,0.45,0.3,1.45,0.3,[[(f"ANNEXURE {no}",{"bold":True,"size":9,"color":INK})]],align="c",anchor="m")
    T(s,7.4,0.28,5.5,0.3,[[("SBI Life ",{"bold":True,"size":10}),("IdeationX 3.0",{"bold":True,"color":MAG,"size":10}),("   ·   Team Challengers · IMT Ghaziabad",{"color":MUTE,"size":9})]],align="r",anchor="m") if False else None
    T(s,7.4,0.28,5.5,0.3,[[("Vaada  ·  Team Challengers · IMT Ghaziabad",{"color":MUTE,"size":9})]],align="r",anchor="m")
    T(s,0.45,0.72,12.45,0.6,[[(title,{"bold":True,"size":21})]],ls=1.0)
    T(s,0.45,1.28,12.4,0.4,[[(sub,{"size":11,"color":MUTE})]],ls=1.0)

# A1 · prototype walkthrough
s=prs.slides.add_slide(BLANK); bg(s)
annex_header(s,1,"The prototype: today's SmartCare, plus Vaada","Clickable, in English and Hindi, in a lookalike of the current app. Demo persona: Arjun, 24, first job in Pune, SBI salary account, no policy.")
shots=[("login_vaada","1  Door for no-policy customers","Same login as today, plus “No policy yet?”. Mobile number only.",MAG),
       ("map_sum","2  Promise Map","Maa–Papa, Riya's fees, an education loan: ₹42.2 lakh of promises. “Why this number?” shows the sum.",MAG),
       ("start","3  Start small","₹10 lakh at ₹3 a day, or the full ₹50 lakh at ₹475 a month. Level cover with Future Proofing.",CYAN),
       ("stepup","4  Grows with you","Three years later SBI sanctions a home loan. One tap raises cover to match the new promise.",AMBER),
       ("family","5  Family Key","Maa gets the WhatsApp card and the claim kit. She never sees premiums or health answers.",MINT)]
for i,(nm,t_,d,col) in enumerate(shots):
    x=0.55+i*2.5; phone(s,nm,x,1.8,3.7)
    T(s,x,5.58,2.2,0.25,[[(t_,{"bold":True,"size":10,"color":col})]]); T(s,x,5.85,2.2,0.7,[[(d,{"size":8.3,"color":MUTE})]],ls=1.02)
R(s,0.45,6.58,12.43,0.45,fill=CARD,line=LINE,rad=0.1)
T(s,0.62,6.58,12.1,0.45,[[("Also built: ",{"bold":True,"color":CYAN,"size":9.5}),("privacy and nudge controls (consent off by default, monthly cap), “Talk to a person”, “How Vaada uses AI”, and the existing Home, My Policy, Pay Premium and Profile screens.",{"size":9.5})]],anchor="m")
footer(s,5,"Concept prototype, not an official SBI Life app. Demo data only. Premiums are illustrative for a 24-year-old non-smoker.")

# A2 · impact model
s=prs.slides.add_slide(BLANK); bg(s)
annex_header(s,2,"Impact model: 82,000 first-time policyholders and ₹41 cr of APE in 3 years","Every input is a team assumption. The workbook (research/impact_model.xlsx) recalculates when any input changes; pilot data will replace them.")
rows=[("","Year 1","Year 2","Year 3","3-year"),
 ("Promise Maps started",f"{R3[0]['maps']/1e5:.0f} lakh",f"{R3[1]['maps']/1e5:.0f} lakh",f"{R3[2]['maps']/1e5:.0f} lakh",f"{TOT['maps']/1e5:.0f} lakh"),
 ("Finish the map (55%) → start a policy","3%","4%","5%",""),
 ("New policies",f"{R3[0]['pol']:,.0f}",f"{R3[1]['pol']:,.0f}",f"{R3[2]['pol']:,.0f}",f"{TOT['pol']:,.0f}"),
 ("Step-up policies (10% / 20% of earlier cohorts)","–",f"{R3[1]['step_pol']:,.0f}",f"{R3[2]['step_pol']:,.0f}",f"{sum(r['step_pol'] for r in R3):,.0f}"),
 ("Total APE (₹ crore)",f"{R3[0]['ape']:.1f}",f"{R3[1]['ape']:.1f}",f"{R3[2]['ape']:.1f}",f"{TOT['ape']:.1f}"),
 ("Programme cost (₹ crore)",f"{R3[0]['cost']}",f"{R3[1]['cost']}",f"{R3[2]['cost']}",f"{TOT['cost']}"),
 ("APE per ₹ of cost",f"{R3[0]['ape']/R3[0]['cost']:.1f}×",f"{R3[1]['ape']/R3[1]['cost']:.1f}×",f"{R3[2]['ape']/R3[2]['cost']:.1f}×",f"{TOT['ape']/TOT['cost']:.1f}×"),
 ("New cover created (₹ crore)",f"{R3[0]['cover']:,.0f}",f"{R3[1]['cover']:,.0f}",f"{R3[2]['cover']:,.0f}",f"{TOT['cover']:,.0f}")]
tx,ty=0.45,1.85; cw=[3.1,1.0,1.0,1.0,1.1]; rh=0.44
for ri,row in enumerate(rows):
    xx=tx; hdr=(ri==0)
    R(s,tx,ty+ri*rh,sum(cw),rh-0.03,fill=CARD2 if hdr else CARD,line=None,rad=0.06)
    for ci,val in enumerate(row):
        T(s,xx+0.1,ty+ri*rh,cw[ci]-0.2,rh-0.03,[[(val,{"bold":hdr or ri in (5,),"size":9.5,"color":MAG if hdr else (MINT if ri==5 and ci>0 else WHITE)})]],align="l" if ci==0 else "r",anchor="m")
        xx+=cw[ci]
# sensitivity
label(s,tx,ty+9*rh+0.12,6,"SENSITIVITY  ·  Year-3 map-to-policy conversion",AMBER)
for j,cv in enumerate((0.03,0.05,0.07)):
    mm=IM.compute(conv=[0.03,0.04,cv]); xx=tx+j*2.55
    R(s,xx,ty+9*rh+0.4,2.45,0.78,fill=CARD,line=(MINT if cv==0.05 else LINE))
    T(s,xx+0.12,ty+9*rh+0.45,2.2,0.3,[[(f"{int(cv*100)}%"+("  (base)" if cv==0.05 else ""),{"bold":True,"size":10,"color":MINT if cv==0.05 else MUTE})]])
    T(s,xx+0.12,ty+9*rh+0.72,2.25,0.45,[[(f"{mm['rows'][2]['pol']:,.0f} policies in Year 3 · ₹{mm['tot']['ape']:.0f} cr APE over 3 years",{"size":8.8})]],ls=1.0)
# assumptions
label(s,8.1,1.72,4.8,"KEY ASSUMPTIONS",CYAN)
ass=[("Premium","₹8.8 per lakh per month, plus 8% for Future Proofing (illustrative, 24-year-old non-smoker). Real rates come from SBI Life's rate card."),
     ("Mix of starting cover","35% choose ₹10 lakh, 45% ₹50 lakh, 20% ₹75 lakh. Average cover ₹41 lakh, average premium ₹4,676 a year."),
     ("Step-up","Average ₹35 lakh added, at ₹3,992 a year."),
     ("Reach","20 lakh Promise Maps in Year 3 is 1.9% of YONO's 10.5 crore registered users."),
     ("Cost, ₹14 cr","Build and integration ₹4 cr, advisor and branch confirmation capacity ₹6 cr, messaging and AI ₹2 cr, pilot measurement ₹2 cr."),
     ("Not counted","Renewal premiums. A 24-year-old customer pays about ₹1.7 lakh over 36 years. At SBI Life's FY26 VNB margin of 27.5%, first-year value is about ₹11 cr; the rest comes from renewals.")]
yy=2.0
for h_,d in ass:
    hh=0.55 if len(d)<110 else 0.85
    R(s,8.1,yy,4.78,hh,fill=CARD); T(s,8.22,yy+0.04,4.55,hh-0.06,[[(h_+"  ",{"bold":True,"size":9,"color":AMBER}),(d,{"size":8.5,"color":MUTE})]],ls=1.0,anchor="m")
    yy+=hh+0.08
footer(s,6,"Team estimates, illustrative. APE = annualised premium equivalent. VNB margin and YONO users as reported for FY26 and Q1 FY27. Sources on Annexure 5.")

# A3 · research
s=prs.slides.add_slide(BLANK); bg(s)
annex_header(s,3,"Primary research: who we asked, what they said, and where it falls short","31 adults, a Google Form shared on our own WhatsApp groups in Nov 2026. Questions were about insurance in general, not any one insurer.")
label(s,0.45,1.8,3.8,"WHO ANSWERED  (n=31)",CYAN)
prof=[("Age 25–34",8),("Age 45–54",15),("Age 55–64",8),("Metro",17),("Tier 2 or 3",14),("Hold a life policy",23),("Salaried",19)]
for i,(l,v) in enumerate(prof):
    y=2.08+i*0.52; T(s,0.45,y,2.2,0.2,[[(l,{"size":9.5})]]); R(s,0.45,y+0.24,2.7,0.12,fill="2B2290",line=None,rad=0.05); R(s,0.45,y+0.24,2.7*v/31,0.12,fill=CYAN,line=None,rad=0.05)
    T(s,3.2,y+0.14,0.9,0.3,[[(f"{v}  ({v/31*100:.0f}%)",{"size":9,"bold":True,"color":CYAN})]])
label(s,4.55,1.8,4.3,"WHAT THEY SAID  (share of 31 unless noted)",MAG)
fnd=[("Trust family or friends a lot","61%"),("Trust the insurer's app or website a lot","32%"),("Trust YouTube or Instagram creators a lot","10%"),
     ("Prefer to buy in person with an agent","55%"),("Worry about data privacy","71%"),("Want a human to decide","32%"),
     ("Very comfortable reading WhatsApp","74%"),("Fine with an agent using an AI app (very or OK)","65%"),("Likely to consider an agent's AI-app advice (4 or 5 of 5)","29%"),
     ("Late payers who forgot (of 5 who paid late)","5 of 5"),("Say a WhatsApp reminder would help (of 23 insured)","43%"),("Can pay at least ₹3,000 a year","81%")]
for i,(l,v) in enumerate(fnd):
    y=2.08+i*0.355; R(s,4.55,y,4.4,0.32,fill=CARD,line=None,rad=0.06)
    T(s,4.67,y,3.5,0.32,[[(l,{"size":8.8})]],anchor="m"); T(s,8.05,y,0.82,0.32,[[(v,{"bold":True,"size":10,"color":MAG})]],align="r",anchor="m")
label(s,9.2,1.8,3.7,"HONEST LIMITS  ·  AND WHAT WE DO ABOUT THEM",AMBER)
lim=[("Skews older.","74% are aged 45–64 and none is under 25. Vaada's core user is 22–30."),
     ("Our own networks.","Not a random sample. 45% are from Tier 2 or 3, 48% prefer Hindi."),
     ("Small groups.","The 25–34 cut is 8 people. We use it as direction only."),
     ("Next step.","Before the finals, a 100+ response survey of 18–30 year-olds on first-salary behaviour and the Promise Map, plus 5 depth interviews.")]
yy=2.08
for h_,d in lim:
    hh=0.95 if len(d)>85 else 0.78
    R(s,9.2,yy,3.68,hh,fill=CARD); T(s,9.32,yy+0.04,3.45,hh-0.08,[[(h_+" ",{"bold":True,"size":9,"color":AMBER}),(d,{"size":8.8,"color":MUTE})]],ls=1.02,anchor="m"); yy+=hh+0.1
strip(s,6.45,"READ-ACROSS",[[("Trust sits with people, AI is welcome behind them, privacy is the worry, and forgetting causes lapses. ",{}),("Each finding shaped a Vaada rule: human confirms, consent off by default, WhatsApp and AutoPay first.",{"bold":True,"color":MAG})]])
footer(s,7,"Raw responses (anonymous, no names or contact details) are kept by the team. Percentages are of 31 respondents unless stated; 23 hold a life policy.")

# A4 · teardown + risks
s=prs.slides.add_slide(BLANK); bg(s)
annex_header(s,4,"SmartCare today vs the Vaada add-on, and the risks we have planned for","We kept every existing screen. Vaada adds a front door, four modules and a trust layer.")
tab=[("","SmartCare today","With Vaada"),
 ("Who can start","Someone with a policy, or who knows how to find “Buy Online” in the menu","Anyone with a mobile number, no policy needed"),
 ("First question","Mobile, date of birth, captcha, OTP","“Who are you looking after?”"),
 ("The number","Quote tools and calculators","One number built from your promises, sum shown"),
 ("Price framing","Premium per plan","₹ a day, from ₹3; debit after salary"),
 ("Life changes","Frequency Change, Fund Switch","Future Proofing prompt at home loan, marriage, baby"),
 ("The family","Nominee details on a form","Nominee gets a WhatsApp card and a claim kit"),
 ("Consent and nudges","Not surfaced","Off by default, monthly cap, one-tap delete")]
cw=[1.55,2.75,2.75]; tx,ty,rh=0.45,1.8,0.55
for ri,row in enumerate(tab):
    xx=tx; hdr=ri==0
    R(s,tx,ty+ri*rh,sum(cw),rh-0.04,fill=CARD2 if hdr else CARD,line=None,rad=0.06)
    for ci,val in enumerate(row):
        T(s,xx+0.1,ty+ri*rh,cw[ci]-0.18,rh-0.04,[[(val,{"bold":hdr or ci==0,"size":8.6 if not hdr else 9.5,"color":[MAG,CORAL,MINT][ci] if hdr else (CYAN if ci==0 else WHITE)})]],anchor="m",ls=1.0)
        xx+=cw[ci]
label(s,7.75,1.72,5,"RISKS AND HOW WE HANDLE THEM",AMBER)
risk=[("Mis-selling to young first-time buyers","The rule-based number is shown line by line; a person confirms suitability before issue; free-look period applies."),
      ("Privacy and the DPDP Act, 2023","Every data use is a switch, off by default. Only the salary credit date and loan sanction events, never balances or spending."),
      ("Nudge fatigue","Monthly cap the customer sets (1, 2 or 4). Receipts do not count as nudges."),
      ("AI giving wrong advice","AI does not choose the cover or the policy. It explains the sum and picks a debit day."),
      ("Product and regulatory fit","Built on Smart Shield Plus as filed. No new product is assumed; Future Proofing limits come from the policy terms."),
      ("Under-insurance at the low end","₹3-a-day cover is a start, not an end. The Promise Map shows the gap, and step-up prompts close it.")]
yy=2.02
for h_,d in risk:
    R(s,7.75,yy,5.13,0.7,fill=CARD); T(s,7.88,yy+0.03,4.9,0.64,[[(h_+"  ",{"bold":True,"size":9,"color":AMBER}),(d,{"size":8.4,"color":MUTE})]],ls=1.0,anchor="m"); yy+=0.76
footer(s,8,"SmartCare observations from the Google Play listing and its screenshots (Dec 2026). Vaada screens are our concept, not an SBI Life product.")

# A5 · sources
s=prs.slides.add_slide(BLANK); bg(s)
annex_header(s,5,"Sources and notes","Every external number in the deck, with where it came from.")
srcs=[("Awareness 85%, ownership 28%","Policybazaar, “How India Buys Insurance” (Mar 2023, n=1,651), via Statista."),
 ("Protection gap, 87% overall and above 90% for ages 26–35","Society of Actuaries e-newsletter, “Indian Insurance Sector at Crossroads” (Jun 2025); Business Standard (Dec 2023), citing Swiss Re."),
 ("Penetration 2.7% (FY25), 3.2% (FY22); SBI Life largest private insurer by new business premium, ₹355.8 bn (FY25)","IRDAI, via Statista."),
 ("SBI Life targets ages 22–40; wants accessible products at the start of a career","exchange4media, interview with SBI Life's MD and CEO and Chief of Brand (21 Jan 2026)."),
 ("FY26 APE ₹242.7 bn, VNB margin 27.5%; channel mix about 60% bancassurance, 29% agency, 11% other","Brokerage notes on SBI Life FY26 results (Emkay, Angel One, JM Financial). One source shows a 52% bancassurance share for Q4 only."),
 ("9 bancassurance partners, 40,000+ partner branches, 3.1 lakh agents","SBI Life, as given in the IdeationX 3.0 brief."),
 ("YONO 10.5 crore registered users","SBI Q1 FY27 results, as reported (Aug 2026). Registered, not active, users."),
 ("Smart Shield Plus: Level Cover with Future Proofing (launched Aug 2025)","SBI Life press release, Aug 2025, and trade coverage. Increase limits and conditions are in the policy document."),
 ("SmartCare: 4.2★, 8.47K reviews, 10 lakh+ installs, screens and login flow","Google Play listing, SBI Life Smart Care (Dec 2026)."),
 ("IdeationX 3.0: 200 campuses, registration to 25 Dec 2026, finale Feb 2027","MediaInfoline, 8 Dec 2026."),
 ("Primary survey, n=31","Team Challengers Google Form, Nov 2026. Raw data held by the team."),
 ("Impact figures, premiums, costs","Team estimates; see Annexure 2.")]
for i,(a,b) in enumerate(srcs):
    y=1.78+i*0.405; R(s,0.45,y,12.43,0.37,fill=CARD,line=None,rad=0.06)
    T(s,0.58,y,5.9,0.37,[[(a,{"size":8.2,"bold":True})]],anchor="m",ls=1.0); T(s,6.6,y,6.2,0.37,[[(b,{"size":8,"color":MUTE})]],anchor="m",ls=1.0)
footer(s,9,"Concept deck for the IdeationX 3.0 idea-screening round. Not affiliated with or endorsed by SBI Life.")

out=HERE/"SBI_Life_IdeationX3_Vaada_TeamChallengers.pptx"; prs.save(out); print("saved",out)
