"""Builds the IdeationX 3.0 idea-screening deck as a native, editable PPTX (Montserrat throughout).
Slides: 1 Cover · 2 Diagnosis · 3 Solution + impact + feasibility · 4 Thank you · 5-13 Annexures.
Run:  python3 build_deck.py
Needs: python-pptx, Pillow, qrcode.  Reads ../research/survey_summary.json, ../research/market_data.json, impact_model.py.
Charts are native PowerPoint charts, so every number can be edited in PowerPoint (right-click > Edit Data)."""
import json, pathlib, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE, XL_TICK_MARK
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = pathlib.Path(__file__).parent; ROOT = HERE.parent
A = HERE/"assets"; TEAM = ROOT/"assets"/"team"; LOGO = ROOT/"assets"/"logos"; SC = ROOT/"research"/"smartcare-teardown"
sys.path.insert(0, str(HERE)); import impact_model as IM
SV = json.load(open(ROOT/"research"/"survey_summary.json")); MK = json.load(open(ROOT/"research"/"market_data.json"))
M = IM.compute(); R3 = M["rows"]; TOT = M["tot"]; N = SV["n"]
LIVE = "harshsriva24.github.io/sbi-life-vaada-prototype"
REPO = "github.com/harshsriva24/sbi-life-vaada-prototype"
FONT = "Montserrat"
FONT_R = str(pathlib.Path.home()/"Library/Fonts/Montserrat-Regular.ttf"); FONT_B = str(pathlib.Path.home()/"Library/Fonts/Montserrat-Bold.ttf")

# ---------------- palette ----------------
def rgb(h): h = h.lstrip("#"); return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
PAGE = "F3F2FA"; WHITE = "FFFFFF"; BORD = "DDD9F0"; INDIGO = "2F2A80"; MAG = "B3205E"; SKY = "2A9AD6"; MINT = "12A07C"
AMBER = "E8A317"; CORAL = "E4572E"; GREY = "C9C6DF"; TXT = "26244B"; MUT = "6A6892"; SOFT = "ECEAF8"
DMAG = "FF5BA1"; DCYAN = "47CCFF"; DMUTE = "BDB8EA"; DCARD = "221A6E"; DLINE = "3D34A6"      # on dark slides

# ---------------- cover background (generated once) ----------------
def make_bg(name, glows):
    W, H = 1920, 1080; img = Image.new("RGB", (W, H)); px = img.load()
    for y in range(H):
        t = y/H; c = (int(19+(46-19)*t), int(14+(20-14)*t), int(69+(108-69)*t))
        for x in range(W): px[x, y] = c
    for cx, cy, col, al in glows:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = tuple(int(col[i:i+2], 16) for i in (0, 2, 4))
        d.ellipse((cx-560, cy-460, cx+560, cy+460), fill=c+(int(255*al*0.38),)); L = L.filter(ImageFilter.GaussianBlur(170)); img.paste(L, (0, 0), L)
    img.save(A/name); return A/name
BG_COVER = make_bg("bg_cover.png", ((1450, 380, "FF4F9A", 0.85), (260, 980, "2A9AD6", 0.65)))

# ---------------- text measuring: catches overflow before we ever render ----------------
_FT = {}
def _f(bold):
    p = FONT_B if bold else FONT_R
    if p not in _FT: _FT[p] = ImageFont.truetype(p, 200)
    return _FT[p]
def para_height(runs, width_in, base, bold, ls):
    toks = []
    for txt, o in runs:
        for w in re.findall(r"\S+\s*|\s+", txt): toks.append((w, o.get("size", base), o.get("bold", bold)))
    avail = width_in*72; lines = 1; cur = 0; mx = base
    for w, sz, b in toks:
        wl = _f(b).getlength(w.rstrip())*sz/200; wf = _f(b).getlength(w)*sz/200; mx = max(mx, sz)
        if cur and cur+wl > avail: lines += 1; cur = 0
        cur += wf
    return lines*mx*1.22*(ls or 1.0)/72, lines
WARN = []; CUR = [0]

# ---------------- python-pptx helpers ----------------
prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5); BLANK = prs.slide_layouts[6]
def new_slide(dark=False):
    s = prs.slides.add_slide(BLANK); CUR[0] += 1
    if dark: s.shapes.add_picture(str(BG_COVER), 0, 0, prs.slide_width, prs.slide_height)
    else: s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(PAGE)
    return s
def R(s, x, y, w, h, fill=WHITE, line=BORD, rad=0.1, lw=0.75, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: sh.adjustments[0] = min(0.5, rad/min(w, h))
    if fill: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    else: sh.fill.background()
    if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(lw)
    else: sh.line.fill.background()
    sh.shadow.inherit = False; return sh
def T(s, x, y, w, h, paras, size=9, color=TXT, bold=False, align="l", anchor="t", ls=None, italic=False, after=0):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str): paras = [paras]
    tot = 0
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        if ls: para.line_spacing = ls
        para.space_after = Pt(after)
        runs = p if isinstance(p, list) else [(p, {})]
        for txt, o in runs:
            r = para.add_run(); r.text = txt; f = r.font; f.name = FONT; f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold); f.italic = o.get("italic", italic); f.color.rgb = rgb(o.get("color", color))
        hh, _ = para_height(runs, w, size, bold, ls); tot += hh + after/72
    if tot > h+0.04:
        first = "".join(t for t, _ in (paras[0] if isinstance(paras[0], list) else [(paras[0], {})]))[:42]
        WARN.append(f"slide {CUR[0]}: text needs {tot:.2f}in, box {h:.2f}in  «{first}»")
    return tb
def PIC(s, path, x, y, h=None, w=None):
    kw = {}
    if h: kw["height"] = Inches(h)
    if w: kw["width"] = Inches(w)
    return s.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)
def B(t, **o): return (t, {"bold": True, **o})
def C(t, color, **o): return (t, {"color": color, **o})

def card(s, x, y, w, h, title=None, tcolor=MAG, fill=WHITE, line=BORD):
    R(s, x, y, w, h, fill=fill, line=line, rad=0.09)
    if title: T(s, x+0.14, y+0.09, w-0.28, 0.2, [[B(title, color=tcolor, size=7.2)]])
def stat(s, x, y, w, h, big, cap, color=INDIGO, bs=15, cs=7, fill=SOFT, line=None):
    R(s, x, y, w, h, fill=fill, line=line, rad=0.07)
    T(s, x+0.1, y+0.05, w-0.2, 0.3, [[B(big, color=color, size=bs)]])
    T(s, x+0.1, y+0.05+bs*1.3/72, w-0.2, h-0.1-bs*1.3/72, [[(cap, {"size": cs, "color": MUT})]], ls=1.0)
def pill(s, x, y, w, text, fill=MAG, color=WHITE, size=7.5, h=0.24):
    R(s, x, y, w, h, fill=fill, line=None, rad=h/2); T(s, x, y, w, h, [[B(text, color=color, size=size)]], align="c", anchor="m")
def num(s, x, y, d, n, fill=MAG, color=WHITE, size=10):
    R(s, x, y, d, d, fill=fill, line=None, shape=MSO_SHAPE.OVAL)
    if n != "": T(s, x, y, d, d, [[B(str(n), color=color, size=size)]], align="c", anchor="m")
def lockup(s, x, y, scale=1.0, tone=WHITE, mag=DMAG):
    d = 0.3*scale
    R(s, x, y, d, d, fill=SKY, line=None, shape=MSO_SHAPE.OVAL)
    R(s, x+d*0.36, y+d*0.2, d*0.28, d*0.28, fill=WHITE, line=None, shape=MSO_SHAPE.OVAL)
    R(s, x+d*0.42, y+d*0.42, d*0.16, d*0.36, fill=WHITE, line=None, shape=MSO_SHAPE.RECTANGLE)
    T(s, x+d+0.09, y, 2.6, d, [[B("SBI ", color=tone, size=15*scale), B("Life", color=mag, size=15*scale)]], anchor="m")
def header(s, tag, title_runs, tag_fill=MAG):
    pill(s, 0.4, 0.26, 1.55, tag, fill=tag_fill, size=7.5, h=0.26)
    T(s, 6.4, 0.26, 6.53, 0.26, [[B("SBI Life IdeationX 3.0", color=MAG, size=8), C("   ·   Team Challengers · IMT Ghaziabad", MUT, size=7.5)]], align="r", anchor="m")
    R(s, 0.4, 0.66, 0.07, 0.56, fill=MAG, line=None, rad=0.03)
    T(s, 0.6, 0.62, 12.33, 0.66, [title_runs], size=17, bold=True, color=INDIGO, ls=0.98, anchor="m")
def footer(s, n, note):
    T(s, 0.4, 7.12, 11.9, 0.3, [[(note, {"size": 6.4, "color": MUT})]], ls=1.0)
    T(s, 12.2, 7.16, 0.73, 0.2, [[B(str(n), color=MUT, size=7.5)]], align="r")
def strip(s, y, head, runs, h=0.5, fill=INDIGO):
    R(s, 0.4, y, 12.53, h, fill=fill, line=None, rad=0.08)
    T(s, 0.58, y, 1.25, h, [[B(head, color="FF8DBE", size=8)]], anchor="m")
    T(s, 1.85, y, 10.95, h, [runs], size=8.6, color=WHITE, anchor="m", ls=1.0)
def hbars(s, x, y, w, items, rowh=0.215, labw=1.9, maxv=None, size=7.0):
    """Shape-based ranked bars: items = [(label, value, color, shown_text)]"""
    maxv = maxv or max(i[1] for i in items); bw = w-labw-0.45
    for k, (lab, v, col, shown) in enumerate(items):
        yy = y+k*rowh
        T(s, x, yy, labw-0.06, rowh, [[(lab, {"size": size})]], anchor="m", ls=0.95)
        R(s, x+labw, yy+rowh*0.27, bw, rowh*0.46, fill=SOFT, line=None, rad=0.04)
        R(s, x+labw, yy+rowh*0.27, max(0.05, bw*v/maxv), rowh*0.46, fill=col, line=None, rad=0.04)
        T(s, x+labw+bw+0.04, yy, 0.42, rowh, [[B(shown, color=col, size=size+0.4)]], anchor="m")
def segbar(s, x, y, w, h, parts, size=6.4):
    tot = sum(p[1] for p in parts); xx = x
    for lab, v, col in parts:
        ww = w*v/tot; R(s, xx, y, ww-0.02, h, fill=col, line=None, rad=0.03)
        T(s, xx, y, ww-0.02, h, [[B(f"{lab}", color=WHITE if col not in (GREY, SOFT) else TXT, size=size)]], align="c", anchor="m"); xx += ww

# ---------------- native charts ----------------
def set_skip(axis, n):
    el = axis._element; sk = etree.SubElement(el, qn("c:tickLblSkip")); sk.set("val", str(n))
    nm = el.find(qn("c:noMultiLvlLbl"))
    if nm is not None: nm.addprevious(sk)
def chart(s, kind, x, y, w, h, cats, series, colors, legend=False, labels=True, fmt="0", maxv=None, minv=0, gap=45, overlap=None,
          fs=7.2, point_colors=None, lab_pos=None, lab_colors=None, show_val=False, grid=False, reverse=False, lw=2.25, skip=None, lab_size=None, nolab=()):
    cd = CategoryChartData(); cd.categories = cats
    for n, v in series: cd.add_series(n, v)
    gf = s.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), cd); ch = gf.chart
    ch.font.name = FONT; ch.font.size = Pt(fs); ch.font.color.rgb = rgb(TXT); ch.has_title = False
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False; ch.legend.font.size = Pt(fs); ch.legend.font.name = FONT
    plot = ch.plots[0]
    if hasattr(plot, "gap_width"): plot.gap_width = gap
    if overlap is not None and hasattr(plot, "overlap"): plot.overlap = overlap
    va = ch.value_axis; va.visible = show_val; va.has_major_gridlines = grid
    if grid: va.major_gridlines.format.line.color.rgb = rgb(SOFT); va.major_gridlines.format.line.width = Pt(0.5)
    if show_val:
        va.tick_labels.font.size = Pt(fs); va.tick_labels.font.color.rgb = rgb(MUT); va.format.line.fill.background()
        va.tick_labels.number_format = fmt; va.tick_labels.number_format_is_linked = False
    if maxv is not None: va.maximum_scale = maxv
    va.minimum_scale = minv
    ca = ch.category_axis; ca.has_major_gridlines = False; ca.major_tick_mark = XL_TICK_MARK.NONE
    ca.tick_labels.font.size = Pt(fs); ca.tick_labels.font.name = FONT; ca.tick_labels.font.color.rgb = rgb(TXT)
    ca.format.line.color.rgb = rgb(GREY)
    if reverse: ca.reverse_order = True
    if skip: set_skip(ca, skip)
    line = kind in (XL_CHART_TYPE.LINE, XL_CHART_TYPE.LINE_MARKERS)
    for i, ser in enumerate(plot.series):
        if line:
            ser.format.line.color.rgb = rgb(colors[i]); ser.format.line.width = Pt(lw); ser.smooth = False; ser.marker.style = XL_MARKER_STYLE.NONE
        else:
            ser.format.fill.solid(); ser.format.fill.fore_color.rgb = rgb(colors[i]); ser.invert_if_negative = False
    if point_colors:
        for i, c in enumerate(point_colors):
            pt = plot.series[0].points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(c)
    if labels and not line:
        for i, ser in enumerate(plot.series):
            if i in nolab: continue
            dl = ser.data_labels; dl.show_value = True; dl.number_format = fmt; dl.number_format_is_linked = False
            dl.font.size = Pt(lab_size or fs); dl.font.name = FONT; dl.font.bold = True
            dl.font.color.rgb = rgb((lab_colors or [TXT]*len(colors))[i])
            if lab_pos: dl.position = lab_pos
    return ch
def pt_label(ch, idx, text, color, pos=XL_LABEL_POSITION.ABOVE, size=7.2):
    ser = ch.plots[0].series[0]; p = ser.points[idx]
    p.marker.style = XL_MARKER_STYLE.CIRCLE; p.marker.size = 7; p.marker.format.fill.solid(); p.marker.format.fill.fore_color.rgb = rgb(color); p.marker.format.line.color.rgb = rgb(WHITE)
    dl = p.data_label; dl.position = pos; tf = dl.text_frame; tf.text = text
    r = tf.paragraphs[0].runs[0]; r.font.size = Pt(size); r.font.bold = True; r.font.name = FONT; r.font.color.rgb = rgb(color)

TEAMS = [("harsh", "Harsh Srivastava"), ("shwetambara", "Shwetambara Sahay"), ("shivam", "Shivam Jhamb"), ("tanish", "Tanish Bhadury")]
def circ(s, k, x, y, d): return PIC(s, TEAM/f"c_{k}.png", x, y, w=d)
def phone(s, name, x, y, h): return PIC(s, A/f"{name}.png", x, y, h=h)
def pw(h): return h*852/1796           # width of a phone image for a given height

# ---------- small assets: QR code + cropped real SmartCare screenshots ----------
def make_assets():
    import qrcode
    q = qrcode.QRCode(border=1, box_size=10); q.add_data("https://"+LIVE+"/"); q.make(fit=True)
    q.make_image(fill_color="#2F2A80", back_color="white").save(A/"qr.png")
    crops = {"sc_login": ("02-login-mobile-dob-captcha-otp.png", (0, 0, 367, 478)), "sc_quick": ("01-home-quick-services.png", (0, 395, 367, 762)),
             "sc_menu": ("05-main-menu.png", (0, 0, 264, 330)), "sc_online": ("06-online-services.png", (0, 70, 369, 560))}
    for k, (f, box) in crops.items(): Image.open(SC/f).convert("RGB").crop(box).save(A/f"{k}.png")
make_assets()

# =====================================================================================================
# 1 · COVER
# =====================================================================================================
s = new_slide(dark=True)
lockup(s, 0.55, 0.45, 1.3)
T(s, 0.58, 0.98, 6, 0.25, [[C("IdeationX 3.0   ·   Where Great Minds Multiply", DMUTE, size=8.5)]])
R(s, 11.2, 0.38, 1.75, 0.7, fill=WHITE, line=None, rad=0.1); PIC(s, LOGO/"imt-logo.png", 11.28, 0.45, h=0.56)
T(s, 0.58, 1.75, 7.5, 0.25, [[B("IDEA SCREENING SUBMISSION   ·   INSURANCE FOR ALL BY 2047", color=DCYAN, size=8.5)]])
T(s, 0.52, 2.0, 4.0, 1.3, [[B("Vaada", size=70, color=WHITE)]])
PIC(s, A/"vaada_hi.png", 4.3, 2.38, h=0.72)
T(s, 0.58, 3.38, 6.9, 0.8, [[B("Protect the promises you have made.", size=21, color=WHITE)]], ls=1.0)
T(s, 0.58, 4.0, 6.5, 0.8, [[C("A first-salary entry point inside SBI Life SmartCare: a ₹3-a-day start, cover that grows at life's big moments, and a family that knows the promise exists.", DMUTE, size=10)]], ls=1.15)
tiles = [(f"{TOT['pol']/1000:.0f}K", "first-time policyholders in 3 years"), (f"₹{TOT['ape']:.0f} cr", f"APE on ₹{TOT['cost']:.0f} cr cost ({TOT['ape']/TOT['cost']:.1f}×)"),
         ("₹3/day", "price of the first ₹10 lakh of cover"), (f"{R3[2]['maps']/1e7/IM.YONO_CR*100:.1f}%", "of YONO's 10.5 cr users needed by Year 3")]
for i, (b, c) in enumerate(tiles):
    x = 0.58+i*1.78; R(s, x, 4.95, 1.68, 0.95, fill=DCARD, line=DLINE, rad=0.1)
    T(s, x+0.12, 5.02, 1.5, 0.35, [[B(b, size=15, color=DMAG)]]); T(s, x+0.12, 5.4, 1.46, 0.48, [[C(c, DMUTE, size=7)]], ls=1.0)
for i, (k, nm) in enumerate(TEAMS):
    x = 0.58+i*1.78; circ(s, k, x, 6.1, 0.62)
    T(s, x+0.7, 6.12, 1.05, 0.6, [[B(nm.split()[0], size=7.8, color=WHITE)], [C(nm.split()[1], DMUTE, size=7.3)]], anchor="m", ls=1.0)
T(s, 0.58, 6.9, 7, 0.22, [[B("Team Challengers", color=DMAG, size=8), C("   ·   PGDM, IMT Ghaziabad", DMUTE, size=8)]])
R(s, 8.0, 1.3, 4.8, 5.6, fill="2C2290", line=None, rad=0.3)
phone(s, "login_vaada", 7.75, 2.45, 4.1); phone(s, "family", 11.0, 2.45, 4.1); phone(s, "map_sum", 9.0, 1.55, 5.45)
T(s, 7.6, 7.08, 5.2, 0.22, [[C("Working prototype, EN + हिन्दी  ·  "+LIVE, DMUTE, size=7)]])

# =====================================================================================================
# 2 · DIAGNOSIS
# =====================================================================================================
s = new_slide()
header(s, "01  DIAGNOSIS", [("Young India is not refusing cover. It has nowhere to start: ", {}), C("SmartCare begins at a policy number", MAG), (", and a first-salary customer has none.", {})])
Y0 = 1.36
card(s, 0.4, Y0, 4.0, 2.5, "LIFE INSURANCE IS SHRINKING AS A SHARE OF THE ECONOMY")
pen = [(a, b) for a, b in MK["penetration_life"] if isinstance(b, (int, float))]
cats = [(a.replace("FY 20", "FY") if i % 4 == 0 or i == len(pen)-1 else "") for i, (a, b) in enumerate(pen)]
ch = chart(s, XL_CHART_TYPE.LINE, 0.42, Y0+0.3, 3.95, 1.82, cats, [("Life penetration, % of GDP", [b for a, b in pen])], [INDIGO], labels=False, minv=2, maxv=5, show_val=True, grid=True, fmt="0.0", skip=1, fs=7)
ipk = max(range(len(pen)), key=lambda i: pen[i][1]); pt_label(ch, ipk, f"{pen[ipk][1]}% (FY10)", MAG); pt_label(ch, len(pen)-1, "2.7%", CORAL, XL_LABEL_POSITION.BELOW)
T(s, 0.54, Y0+2.14, 3.75, 0.32, [[("Life penetration (premium as % of GDP), FY02 to FY25: down from 4.6% to 2.7% while the economy grew.", {"size": 6.8, "color": MUT})]], ls=1.0)
card(s, 0.4, Y0+2.58, 4.0, 2.5, "AWARE → CONSIDER → OWN: WHERE THE LEAK IS  (n=1,651)")
fun = MK["funnel"]
chart(s, XL_CHART_TYPE.BAR_CLUSTERED, 0.45, Y0+2.84, 3.9, 1.12, ["Aware of life insurance", "Considered buying", "Ever owned", "Own a policy today"], [("%", [v for _, v in fun])], [INDIGO],
      point_colors=[GREY, SKY, INDIGO, MAG], fmt='0"%"', maxv=105, reverse=True, gap=35, fs=7.2, lab_pos=XL_LABEL_POSITION.OUTSIDE_END)
stat(s, 0.52, Y0+4.0, 1.18, 0.95, ">90%", "protection gap, ages 26–35", CORAL, bs=14, cs=6.8)
stat(s, 1.76, Y0+4.0, 1.18, 0.95, "66%", "considered buying out of fear; 54% from prudence", MAG, bs=14, cs=6.8)
stat(s, 3.0, Y0+4.0, 1.3, 0.95, "22–40", "ages SBI Life itself says will drive growth", INDIGO, bs=14, cs=6.8)

card(s, 4.55, Y0, 4.45, 2.62, f"PRIMARY RESEARCH · WHO DO YOU TRUST TO EXPLAIN INSURANCE?  (n={N})")
order = sorted(SV["trust"].items(), key=lambda kv: -kv[1]["a_lot"])
short = {"Family or friends": "Family / friends", "A trained local person": "Trained local person", "Insurance company website / app": "Insurer's app / site", "An agent I know personally": "Agent I know",
         "Comparison website": "Comparison site", "Bank relationship manager": "Bank RM", "YouTube / Instagram creators": "YouTube / Insta"}
chart(s, XL_CHART_TYPE.BAR_STACKED_100, 4.58, Y0+0.28, 4.4, 2.3, [short[k] for k, _ in order],
      [("Trust a lot", [v["a_lot"] for _, v in order]), ("Somewhat", [v["somewhat"] for _, v in order]), ("Not much", [v["not_much"] for _, v in order])],
      [INDIGO, SKY, GREY], legend=True, gap=38, overlap=100, reverse=True, fs=7.2, lab_colors=[WHITE, WHITE, TXT])
card(s, 4.55, Y0+2.7, 4.45, 1.38, "WHAT STOPS PEOPLE  (of the 15 who named a barrier)")
bar = SV["barriers"]; fam = bar.get("Family decides (not me)", 0)
bi = [("Premiums feel too high", bar["Premiums feel too high"], MAG), ("No urgency, will do it later", bar["No urgency – will do it later"], CORAL), ("Prefer FD / gold / MF / property", bar["Prefer FD / gold / mutual funds / property"], AMBER),
      ("Family decides, not me", fam, SKY), ("Not sure the claim will be paid", bar["Not sure the claim will actually be paid"], INDIGO)]
hbars(s, 4.68, Y0+2.98, 4.2, [(a, b, c, f"{b}/15") for a, b, c in bi], rowh=0.215, labw=2.15, maxv=8, size=7)
card(s, 4.55, Y0+4.16, 4.45, 0.92, f"UNDER-35s TELL A DIFFERENT STORY  (n={SV['young_n']}, directional)", tcolor=INDIGO)
yg = SV["young"]
for i, (b, c, col) in enumerate([("8 of 8", "could pay ₹3,000+ a year", MINT), (f"{yg['upi_autopay']} of 8", "pick UPI AutoPay (2 of 23 older)", MAG), (f"{yg['whatsapp_very']} of 8", "very comfortable on WhatsApp", SKY), (f"{yg['barriers']['Premiums feel too high']} of 8", "say premiums feel too high", CORAL)]):
    x = 4.68+i*1.09; T(s, x, Y0+4.42, 1.05, 0.25, [[B(b, size=11, color=col)]]); T(s, x, Y0+4.66, 1.03, 0.4, [[(c, {"size": 6.5, "color": MUT})]], ls=1.0)

card(s, 9.15, Y0, 3.78, 3.66, "TODAY'S SMARTCARE LOGIN  vs  VAADA'S DOOR")
ph = 2.7; phone(s, "login_today", 9.45, Y0+0.34, ph); phone(s, "login_vaada", 11.35, Y0+0.34, ph)
T(s, 9.3, Y0+3.06, 1.85, 0.55, [[B("Today", size=7.5, color=CORAL)], [C("Mobile, DOB, captcha, OTP; a policy is assumed.", MUT, size=6.5)]], ls=1.0)
T(s, 11.25, Y0+3.06, 1.6, 0.55, [[B("With Vaada", size=7.5, color=MINT)], [C("“No policy yet?” Mobile number only.", MUT, size=6.5)]], ls=1.0)
card(s, 9.15, Y0+3.74, 3.78, 1.34, "SMARTCARE ON GOOGLE PLAY", tcolor=INDIGO)
for i, (b, c) in enumerate([("4.2★", "rating"), ("8.47K", "reviews"), ("10L+", "installs")]):
    x = 9.29+i*0.84; T(s, x, Y0+4.02, 0.8, 0.25, [[B(b, size=11, color=INDIGO)]]); T(s, x, Y0+4.26, 0.8, 0.2, [[(c, {"size": 6.5, "color": MUT})]])
T(s, 11.82, Y0+3.99, 1.05, 0.5, [[C("5 of 8 Quick Services are servicing tasks", MUT, size=6.5)]], ls=1.0)
T(s, 9.29, Y0+4.55, 3.55, 0.5, [[("Pay, auto-debit, revival, profile, life certificate: all assume a policy already exists. Nothing helps a customer decide how much cover to start with.", {"size": 6.7, "color": TXT})]], ls=1.02)
strip(s, 6.52, "SO WHAT", [("Young India does not need convincing (85% aware). It needs ", {}), B("an entry point, a number it can see, and a bill it can carry,", color="FF8DBE"), (" delivered by people and channels it already trusts.", {})], h=0.52)
footer(s, 2, "Sources: Policybazaar survey Mar 2023 (n=1,651) and IRDAI penetration series, via Statista; Society of Actuaries (Jun 2025) citing Swiss Re; exchange4media, 21 Jan 2026; Google Play (Dec 2026). Primary research: Google Form, own networks, Nov 2026, n=31 (74% aged 45–64, none under 25); under-35 group n=8. Full sources: Annexure 9.")

# =====================================================================================================
# 3 · SOLUTION + IMPACT + FEASIBILITY
# =====================================================================================================
s = new_slide()
header(s, "02  SOLUTION", [("Vaada turns the first salary into a ", {}), C("₹3-a-day promise", MAG), (", lets cover grow at life's big moments, and tells the family it exists, all inside SmartCare.", {})], tag_fill=INDIGO)
moves = [("PROMISE MAP", "List who you look after. One protection number, every line of the sum on show.", "6 of 15 see no urgency; the need feels abstract", "YONO / SBI salary data, with consent", MAG),
         ("START SMALL", "From ₹3 a day for the first ₹10 lakh. Debit lands the day after salary: UPI AutoPay or SBI account.", "6 of 15: premiums feel high; 6 of 8 under-35s want AutoPay", "Smart Shield Plus, Level Cover", SKY),
         ("GROWS WITH YOU", "Home loan, marriage, baby: one tap to raise cover, no fresh medicals (terms apply).", ">90% protection gap at 26–35 as life changes", "Smart Shield Plus: Future Proofing", AMBER),
         ("FAMILY KEY", "Nominee gets a WhatsApp card and a claim kit. A person confirms before any policy is issued.", "74% very comfortable on WhatsApp; 32% want a human", "3.1 lakh agents, 40,000+ bank branches", MINT)]
T(s, 0.4, 1.3, 4.1, 0.2, [[B("THE SOLUTION · FOUR MOVES, EACH ANSWERING A FINDING", color=MAG, size=7.2)]])
for i, (t_, d, heard, built, col) in enumerate(moves):
    y = 1.55+i*1.2; R(s, 0.4, y, 4.1, 1.14, fill=WHITE, line=BORD, rad=0.09); R(s, 0.4, y+0.1, 0.06, 0.94, fill=col, line=None, rad=0.02)
    num(s, 0.58, y+0.1, 0.3, i+1, fill=col, size=9)
    T(s, 0.98, y+0.1, 3.4, 0.2, [[B(t_, size=9, color=INDIGO)]]); T(s, 0.98, y+0.32, 3.45, 0.44, [[(d, {"size": 7.8})]], ls=1.0)
    T(s, 0.58, y+0.78, 3.85, 0.16, [[B("HEARD  ", color=col, size=6.7), (heard, {"size": 6.9, "color": MUT})]], ls=1.0)
    T(s, 0.58, y+0.95, 3.85, 0.16, [[B("BUILT ON  ", color=INDIGO, size=6.7), (built, {"size": 6.9, "color": MUT})]], ls=1.0)
T(s, 4.65, 1.3, 4.1, 0.2, [[B("ONE CUSTOMER, THREE YEARS: ARJUN, 24, PUNE", color=MAG, size=7.2)]])
R(s, 4.65, 1.55, 4.1, 0.88, fill=WHITE, line=BORD, rad=0.09)
steps = [("DAY 0", "No policy. Mobile number only"), ("DAY 1", "Promise Map: ₹42.2L → ₹50L"), ("DAY 2", "₹10L at ₹3/day, AutoPay"), ("MONTH 1", "Debit lands day after salary"), ("YEAR 3", "₹38L home loan → raise to ₹80L")]
R(s, 4.85, 1.755, 3.7, 0.03, fill=GREY, line=None, rad=0.01)
for i, (a, b) in enumerate(steps):
    x = 4.7+i*0.8; num(s, x+0.31, 1.67, 0.18, "", fill=MAG if i < 4 else INDIGO)
    T(s, x, 1.9, 0.8, 0.14, [[B(a, size=6, color=INDIGO)]], align="c"); T(s, x+0.02, 2.05, 0.76, 0.36, [[(b, {"size": 5.8, "color": MUT})]], align="c", ls=0.98)
R(s, 4.65, 2.5, 4.1, 2.95, fill=WHITE, line=BORD, rad=0.09)
ph = 2.3
for nm_, x, cap, col in zip(["map_sum", "start", "family"], [4.85, 6.17, 7.49], ["Promise Map", "Start small", "Family Key"], [MAG, SKY, MINT]):
    phone(s, nm_, x, 2.58, ph); T(s, x-0.2, 4.93, 1.6, 0.18, [[B(cap, size=7.3, color=col)]], align="c")
T(s, 4.75, 5.12, 3.9, 0.3, [[(f"Live prototype, English and Hindi: {LIVE}", {"size": 6.2, "color": MUT})]], align="c", ls=1.0)
R(s, 4.65, 5.52, 4.1, 0.9, fill=SOFT, line=None, rad=0.09)
T(s, 4.8, 5.57, 3.85, 0.8, [[B("Price check  ", color=MAG, size=8), ("₹10 lakh of cover is about ₹1,140 a year (₹95 a month). Every under-35 respondent said they could pay at least ₹3,000 a year, yet half said premiums feel too high. ", {"size": 7.8}), B("The problem is framing, not budget.", size=7.8, color=INDIGO)]], ls=1.03)
T(s, 8.9, 1.3, 4.0, 0.2, [[B("IMPACT · 3-YEAR BASE CASE (TEAM ESTIMATE)", color=MAG, size=7.2)]])
kp = [(f"{TOT['pol']/1000:.0f}K", "first-time policyholders; 55K in Year 3", MAG), (f"₹{TOT['ape']:.0f} cr", f"APE on ₹{TOT['cost']:.0f} cr cost ({TOT['ape']/TOT['cost']:.1f}×)", INDIGO),
      (f"₹{TOT['cover']/1000:.1f}K cr", "new life cover for first-time buyers", SKY), (f"{R3[2]['maps']/1e7/IM.YONO_CR*100:.1f}%", "of YONO's 10.5 cr users: the Year-3 reach", MINT),
      (f"₹{TOT['vnb']:.0f} cr", "first-year value at 27.5% VNB margin", AMBER), ("₹1.7 L", "lifetime premium per customer, 36 years", CORAL)]
for i, (b, c, col) in enumerate(kp):
    stat(s, 8.9+(i % 2)*2.03, 1.55+(i//2)*0.74, 1.97, 0.68, b, c, col, bs=13, cs=6.4, fill=WHITE, line=BORD)
card(s, 8.9, 3.82, 4.03, 1.33, "APE vs PROGRAMME COST, ₹ CRORE")
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, 8.93, 4.02, 3.98, 1.12, ["Year 1", "Year 2", "Year 3"], [("APE", [round(r["ape"], 1) for r in R3]), ("Cost", [r["cost"] for r in R3])], [INDIGO, MAG],
      fmt="0.0", gap=60, overlap=-10, fs=7, lab_pos=XL_LABEL_POSITION.OUTSIDE_END, maxv=34, lab_colors=[INDIGO, MAG])
T(s, 11.5, 3.86, 1.35, 0.2, [[B("■ ", color=INDIGO, size=6.5), ("APE   ", {"size": 6.5}), B("■ ", color=MAG, size=6.5), ("Cost", {"size": 6.5})]], align="r")
card(s, 8.9, 5.22, 4.03, 1.2, "FEASIBILITY: WHY SBI LIFE CAN SHIP IT", tcolor=MINT)
fe = [("Product", "Future Proofing live since Aug 2025"), ("Channel", "banca ≈60% of FY26 APE; 40,000+ branches"), ("Reach", "YONO 10.5 cr users; SmartCare 10L+ installs"), ("Build", "add-on screens on the existing app"), ("Safeguards", "consent off by default; human confirms sale")]
for i, (a, b) in enumerate(fe):
    y = 5.5+i*0.185; T(s, 9.04, y, 0.95, 0.18, [[B("✓ "+a, size=6.4, color=MINT)]]); T(s, 9.98, y, 2.92, 0.18, [[(b, {"size": 6.5})]])
R(s, 0.4, 6.52, 12.53, 0.52, fill=INDIGO, line=None, rad=0.08)
T(s, 0.58, 6.52, 1.2, 0.52, [[B("THE PILOT", color="FF8DBE", size=8)]], anchor="m")
pc = [("6 months, 2 cities", "one metro and one Tier-2"), ("Who", "SBI salary-account customers, 22–30"), ("How", "against a control group"), ("Scale only if", "map-to-policy ≥3%, opt-outs <10%")]
for i, (a, b) in enumerate(pc):
    T(s, 1.7+i*2.85, 6.56, 2.75, 0.44, [[B(a, size=7.6, color=WHITE)], [C(b, "D7D3F5", size=7.1)]], anchor="m", ls=1.0)
footer(s, 3, "Impact is a team estimate (Annexure 2): 33 lakh Promise Maps over 3 years, 55% finish, 3–5% start a policy; average premium ₹4,676 a year; step-ups from earlier cohorts included. APE = annualised premium equivalent. Premiums illustrative for a 24-year-old non-smoker. Sources: Annexure 9.")

# =====================================================================================================
# 4 · THANK YOU
# =====================================================================================================
s = new_slide(dark=True)
lockup(s, 0.55, 0.45, 1.3)
T(s, 0.55, 1.35, 6.6, 1.0, [[B("Thank you", size=50, color=WHITE)]])
T(s, 0.58, 2.45, 6.8, 0.4, [[B("Protect the promises you have made.", size=17, color=DMAG)]])
T(s, 0.58, 2.95, 6.7, 0.7, [[C("Insurance for All by 2047 starts with a first salary and a first promise. Start small, grow with life, let the family know.", DMUTE, size=11)]], ls=1.15)
for i, (b, c) in enumerate([(f"{TOT['pol']/1000:.0f}K", "first-time policyholders in 3 years"), (f"₹{TOT['ape']:.0f} cr", "APE, 2.9× programme cost"), (f"₹{TOT['cover']/1000:.1f}K cr", "new life cover"), ("₹3/day", "to start")]):
    x = 0.58+i*1.72; R(s, x, 3.85, 1.62, 0.92, fill=DCARD, line=DLINE, rad=0.1)
    T(s, x+0.12, 3.92, 1.4, 0.35, [[B(b, size=14, color=DMAG)]]); T(s, x+0.12, 4.3, 1.4, 0.42, [[C(c, DMUTE, size=7)]], ls=1.0)
R(s, 0.58, 4.95, 6.8, 1.0, fill=DCARD, line=DLINE, rad=0.1)
T(s, 0.75, 5.02, 1.4, 0.2, [[B("OUR ASK", color=DCYAN, size=7.5)]])
T(s, 0.75, 5.25, 6.5, 0.68, [[("Approve a ", {}), B("6-month, two-city pilot of Vaada inside SmartCare", color=WHITE), (", with a control group. Scale only if it clears the gates: map-to-policy ≥3% and nudge opt-outs below 10%.", {})]], size=9.4, color="E4E0FA", ls=1.1)
R(s, 0.58, 6.1, 1.0, 0.95, fill=WHITE, line=None, rad=0.1); PIC(s, A/"qr.png", 0.66, 6.15, h=0.85)
T(s, 1.75, 6.12, 5.6, 0.95, [[B("TRY THE PROTOTYPE  (scan or visit)", color=DCYAN, size=7.5)], [B(LIVE, size=9, color=WHITE)], [C("Code, model and research: "+REPO, DMUTE, size=6.8)], [C("Concept prototype · not an official SBI Life app · demo data only", DMUTE, size=6.8)]], ls=1.1, after=2)
for i, (k, nm) in enumerate(TEAMS):
    x = 8.0+(i % 2)*2.5; y = 1.0+(i//2)*2.75
    R(s, x-0.1, y-0.1, 2.3, 2.62, fill=DCARD, line=DLINE, rad=0.12); circ(s, k, x+0.2, y, 1.7)
    T(s, x-0.05, y+1.8, 2.2, 0.5, [[B(nm, size=9.5, color=WHITE)], [C("Team Challengers", DMUTE, size=7.5)]], align="c", ls=1.05)
R(s, 11.2, 6.62, 1.75, 0.62, fill=WHITE, line=None, rad=0.1); PIC(s, LOGO/"imt-logo.png", 11.27, 6.68, h=0.5)
T(s, 8.0, 6.72, 3.1, 0.4, [[C("PGDM, IMT Ghaziabad", DMUTE, size=8)], [C("SBI Life IdeationX 3.0", DMUTE, size=8)]], ls=1.1)

# =====================================================================================================
# ANNEXURES
# =====================================================================================================
def annex(no, title, sub):
    s = new_slide(); pill(s, 0.4, 0.26, 1.55, f"ANNEXURE {no}", fill=AMBER, color=INDIGO, size=7.5, h=0.26)
    T(s, 6.4, 0.26, 6.53, 0.26, [[B("Vaada", color=MAG, size=8), C("   ·   Team Challengers · IMT Ghaziabad", MUT, size=7.5)]], align="r", anchor="m")
    R(s, 0.4, 0.66, 0.07, 0.56, fill=AMBER, line=None, rad=0.03)
    T(s, 0.6, 0.62, 12.33, 0.32, [[B(title, size=15.5, color=INDIGO)]], anchor="m")
    T(s, 0.6, 0.97, 12.33, 0.28, [[(sub, {"size": 8.2, "color": MUT})]], anchor="m", ls=1.0)
    return s

# ---- A1 prototype walkthrough
s = annex(1, "The prototype: today's SmartCare, plus Vaada", "Clickable and bilingual, in a lookalike of the current app. Demo persona: Arjun, 24, first job in Pune, SBI salary account, no policy.")
shots = [("login_vaada", "1  A door for no-policy customers", "Same login as today plus “No policy yet?”. Mobile number only.", "Kept: SmartCare login, captcha, OTP", MAG),
         ("map_sum", "2  Promise Map", "Maa–Papa, Riya's fees and an education loan add up to ₹42.2 lakh. “Why this number?” shows the sum.", "New: rules set the number, shown line by line", MAG),
         ("start", "3  Start small", "₹10 lakh at ₹3 a day, or ₹50 lakh at ₹475 a month. Level cover with Future Proofing.", "New: price as ₹ a day; debit after salary", SKY),
         ("stepup", "4  Grows with you", "SBI sanctions a ₹38 lakh home loan; one tap raises cover to ₹80 lakh.", "New: life-moment prompt, consent-gated", AMBER),
         ("family", "5  Family Key", "Maa gets the WhatsApp card and the claim kit; she never sees premiums or health answers.", "New: nominee as a user", MINT)]
for i, (nm_, t_, d, tag, col) in enumerate(shots):
    x = 0.4+i*2.02; R(s, x, 1.38, 1.94, 4.95, fill=WHITE, line=BORD, rad=0.09)
    phone(s, nm_, x+(1.94-pw(3.45))/2, 1.46, 3.45)
    T(s, x+0.1, 4.98, 1.76, 0.34, [[B(t_, size=7.6, color=col)]], ls=1.0); T(s, x+0.1, 5.3, 1.76, 0.62, [[(d, {"size": 6.9})]], ls=1.0)
    T(s, x+0.1, 5.88, 1.76, 0.4, [[B(tag, size=6.4, color=INDIGO)]], ls=1.0)
R(s, 10.55, 1.38, 2.38, 4.95, fill=INDIGO, line=None, rad=0.09)
T(s, 10.72, 1.5, 2.1, 0.2, [[B("BY THE NUMBERS", color="FF8DBE", size=7.5)]])
for i, (b, c) in enumerate([("18", "screens, including every existing SmartCare tab"), ("2", "languages: English and Hindi (346 strings each)"), ("0", "API calls, servers or ₹ to run the demo"), ("7", "guided jumps in the demo panel"), ("3", "consents, each off by default")]):
    y = 1.82+i*0.88; T(s, 10.72, y, 0.7, 0.4, [[B(b, size=20, color=WHITE)]], anchor="m"); T(s, 11.4, y, 1.45, 0.58, [[C(c, "D7D3F5", size=7)]], anchor="m", ls=1.0)
strip(s, 6.45, "ALSO BUILT", [("Privacy and nudge cap (1, 2 or 4 a month), ", {}), B("“Talk to a person”", color="FF8DBE"), (" (call, branch slot, chat), “How Vaada uses AI”, and the existing Home, My Policy, Pay Premium and Profile screens.", {})], h=0.58)
footer(s, 5, "Concept prototype, not an official SBI Life app. Demo data only; nothing leaves the browser. Premiums illustrative for a 24-year-old non-smoker. Live: "+LIVE)

# ---- A2 impact model
s = annex(2, "Impact model: 82,000 first-time policyholders and ₹41 cr of APE in 3 years", "Every input is a team assumption, listed here. The workbook (research/impact_model.xlsx) recalculates when any input changes; pilot data will replace them.")
rows = [("", "Year 1", "Year 2", "Year 3", "3 years"),
        ("Promise Maps started", f"{R3[0]['maps']/1e5:.0f} lakh", f"{R3[1]['maps']/1e5:.0f} lakh", f"{R3[2]['maps']/1e5:.0f} lakh", f"{TOT['maps']/1e5:.0f} lakh"),
        ("Finish the map (55%), then start a policy", "3%", "4%", "5%", ""),
        ("New policies", f"{R3[0]['pol']:,.0f}", f"{R3[1]['pol']:,.0f}", f"{R3[2]['pol']:,.0f}", f"{TOT['pol']:,.0f}"),
        ("Step-up policies (10% / 20% of earlier cohorts)", "–", f"{R3[1]['step_pol']:,.0f}", f"{R3[2]['step_pol']:,.0f}", f"{sum(r['step_pol'] for r in R3):,.0f}"),
        ("Total APE, ₹ crore", f"{R3[0]['ape']:.1f}", f"{R3[1]['ape']:.1f}", f"{R3[2]['ape']:.1f}", f"{TOT['ape']:.1f}"),
        ("Programme cost, ₹ crore", f"{R3[0]['cost']}", f"{R3[1]['cost']}", f"{R3[2]['cost']}", f"{TOT['cost']}"),
        ("APE per ₹1 of cost", f"{R3[0]['ape']/R3[0]['cost']:.1f}×", f"{R3[1]['ape']/R3[1]['cost']:.1f}×", f"{R3[2]['ape']/R3[2]['cost']:.1f}×", f"{TOT['ape']/TOT['cost']:.1f}×"),
        ("New cover created, ₹ crore", f"{R3[0]['cover']:,.0f}", f"{R3[1]['cover']:,.0f}", f"{R3[2]['cover']:,.0f}", f"{TOT['cover']:,.0f}")]
cw = [3.05, 0.78, 0.78, 0.78, 0.86]; tx, ty, rh = 0.4, 1.38, 0.33
for ri, row in enumerate(rows):
    R(s, tx, ty+ri*rh, sum(cw), rh-0.03, fill=INDIGO if ri == 0 else (SOFT if ri == 5 else WHITE), line=None if ri == 0 else BORD, rad=0.05); xx = tx
    for ci, v in enumerate(row):
        col = WHITE if ri == 0 else (MAG if ri == 5 and ci else TXT)
        T(s, xx+0.08, ty+ri*rh, cw[ci]-0.14, rh-0.03, [[B(v, size=7.2, color=col) if (ri in (0, 5) or ci == 4) else (v, {"size": 7.2, "color": col})]], align="l" if ci == 0 else "r", anchor="m"); xx += cw[ci]
card(s, 0.4, 4.45, 6.25, 1.0, "SENSITIVITY: YEAR-3 MAP-TO-POLICY CONVERSION  (3-year APE, ₹ crore)", tcolor=AMBER)
for j, cv in enumerate((0.03, 0.05, 0.07)):
    mm = IM.compute(conv=[0.03, 0.04, cv]); x = 0.55+j*2.0
    R(s, x, 4.76, 1.9, 0.62, fill=MINT if cv == 0.05 else SOFT, line=None, rad=0.07)
    T(s, x+0.1, 4.79, 1.7, 0.2, [[B(f"{int(cv*100)}%" + ("  base case" if cv == 0.05 else ""), size=7, color=WHITE if cv == 0.05 else MUT)]])
    T(s, x+0.1, 4.97, 1.75, 0.4, [[B(f"₹{mm['tot']['ape']:.0f} cr", size=11, color=WHITE if cv == 0.05 else INDIGO), C(f"  {mm['rows'][2]['pol']:,.0f} policies", WHITE if cv == 0.05 else MUT, size=6.2)]], anchor="m")
card(s, 0.4, 5.53, 6.25, 0.88, "HOW THE FUNNEL READS", tcolor=INDIGO)
T(s, 0.54, 5.78, 5.98, 0.6, [[("33 lakh Maps → 18 lakh finish → 82K policies: ", {"size": 7.6}), B("2.5% of maps started become a policy.", size=7.6, color=MAG), (" The Year-3 target of 20 lakh Maps is 1.9% of YONO's 10.5 cr registered users: a sliver of the base, not a breakthrough.", {"size": 7.6})]], ls=1.05)
card(s, 6.8, 1.38, 6.13, 2.45, "APE BY SOURCE (LEFT) AND PROGRAMME COST (RIGHT), ₹ CRORE")
chart(s, XL_CHART_TYPE.COLUMN_STACKED, 6.85, 1.62, 3.9, 2.18, ["Year 1", "Year 2", "Year 3"], [("New policies", [round(r["ape_new"], 1) for r in R3]), (f"Step-ups (₹{R3[0]['ape_step']:.0f} / {R3[1]['ape_step']:.1f} / {R3[2]['ape_step']:.1f} cr)", [round(r["ape_step"], 1) for r in R3])], [INDIGO, SKY],
      legend=True, fmt="0.0", gap=55, overlap=100, fs=7, lab_colors=[WHITE, WHITE], nolab=(1,))
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, 10.75, 1.62, 2.15, 2.18, ["Y1", "Y2", "Y3"], [("Cost", [r["cost"] for r in R3])], [MAG], fmt="0", gap=70, fs=7, lab_pos=XL_LABEL_POSITION.OUTSIDE_END, maxv=8, lab_colors=[MAG])
ass = [("Premium", "₹8.8 per lakh per month, +8% for Future Proofing. Illustrative; the real rate card replaces it."), ("Starting cover mix", "35% ₹10 lakh, 45% ₹50 lakh, 20% ₹75 lakh. Average cover ₹41 lakh; average premium ₹4,676 a year."),
       ("Step-up", "₹35 lakh added on average, at ₹3,992 a year."), ("Cost, ₹14 cr", "Build and integration ₹4 cr, advisor and branch capacity ₹6 cr, messaging and AI ₹2 cr, measurement ₹2 cr."),
       ("Not counted", "Renewals. A 24-year-old pays about ₹1.7 lakh over 36 years; first-year value at 27.5% VNB margin is ≈₹11 cr."), ("Reach", "20 lakh Maps in Year 3 = 1.9% of YONO's 10.5 cr registered (not active) users.")]
for i, (a, b) in enumerate(ass):
    x = 6.8+(i % 2)*3.1; y = 3.92+(i//2)*0.82; R(s, x, y, 3.03, 0.76, fill=WHITE, line=BORD, rad=0.07)
    T(s, x+0.1, y+0.05, 2.85, 0.68, [[B(a, size=7.4, color=MAG)], [(b, {"size": 7.1})]], ls=1.0, after=1)
strip(s, 6.5, "READ THIS AS", [("a scoping model, not a forecast. ", {}), B("Reach, conversion and cost are the three levers; the pilot exists to replace each with a measured number.", color="FF8DBE")], h=0.5)
footer(s, 6, "Team estimates, illustrative. APE = annualised premium equivalent. VNB margin 27.5% and YONO 10.5 cr users as reported for FY26 and Q1 FY27 (Annexure 9). Sensitivity changes only the Year-3 conversion rate.")

# ---- A3 research 1
s = annex(3, "Primary research (1/3): who we asked, who they trust, how they want to be reached", f"A Google Form shared on our own networks in Nov 2026, {N} respondents. Questions covered insurance in general, not any one insurer.")
card(s, 0.4, 1.38, 12.53, 1.18, f"WHO ANSWERED  (n={N})", tcolor=INDIGO)
demo = [("Age", [("25–34 · 8", 8, SKY), ("45–54 · 15", 15, INDIGO), ("55–64 · 8", 8, MAG)]),
        ("City", [(f"Metro · {SV['metro']}", SV["metro"], INDIGO), (f"Tier 2/3 · {SV['tier23']}", SV["tier23"], SKY)]),
        ("Life policy", [(f"Hold one · {SV['insured']}", SV["insured"], MINT), (f"None · {N-SV['insured']}", N-SV["insured"], CORAL)]),
        ("Language", [(f"English · {SV['language']['English']}", SV["language"]["English"], INDIGO), (f"Hindi · {SV['language']['Hindi']}", SV["language"]["Hindi"], AMBER)]),
        ("Work: salaried, home, business, other", [("Salaried · 19", 19, INDIGO), ("5", 5, SKY), ("4", 4, MAG), ("3", 3, GREY)])]
for i, (lab, parts) in enumerate(demo):
    x = 0.55+i*2.48; T(s, x, 1.68, 2.3, 0.16, [[B(lab, size=6.8, color=MUT)]]); segbar(s, x, 1.86, 2.34, 0.3, parts)
T(s, 0.55, 2.25, 12.2, 0.28, [[B("Skew: ", size=6.8, color=CORAL), ("74% are aged 45–64 and none is under 25, because we asked our own networks. Vaada's core user is 22–30, so every finding is read as direction and the under-35 cut (n=8) as a hint.", {"size": 6.8, "color": MUT})]], ls=1.0)
card(s, 0.4, 2.65, 4.6, 3.78, "TRUST IN EACH SOURCE TO EXPLAIN INSURANCE HONESTLY")
chart(s, XL_CHART_TYPE.BAR_STACKED_100, 0.43, 2.9, 4.55, 3.5, [short[k] for k, _ in order], [("Trust a lot", [v["a_lot"] for _, v in order]), ("Somewhat", [v["somewhat"] for _, v in order]), ("Not much", [v["not_much"] for _, v in order])],
      [INDIGO, SKY, GREY], legend=True, gap=38, overlap=100, reverse=True, fs=7.2, lab_colors=[WHITE, WHITE, TXT], fmt="0;;;")
card(s, 5.12, 2.65, 4.0, 3.78, "COMFORT WITH EACH WAY OF BEING REACHED")
co = SV["comfort"]; ordc = sorted(co.items(), key=lambda kv: -(kv[1]["very"]*2+kv[1]["ok"]))
chart(s, XL_CHART_TYPE.BAR_STACKED_100, 5.15, 2.9, 3.95, 3.5, [k for k, _ in ordc], [("Very comfortable", [v["very"] for _, v in ordc]), ("OK", [v["ok"] for _, v in ordc]), ("Not comfortable", [v["not"] for _, v in ordc])],
      [MINT, SKY, CORAL], legend=True, gap=38, overlap=100, reverse=True, fs=7.2, lab_colors=[WHITE, WHITE, WHITE], fmt="0;;;")
card(s, 9.24, 2.65, 3.69, 1.9, "HOW WOULD YOU PREFER TO BUY?  (n=31)")
pb = SV["prefer_buy"]
hbars(s, 9.36, 2.93, 3.5, [("In person with an agent", pb["In person with an agent, who also helps me pay"], INDIGO, "17"), ("Fully online by myself", pb["Fully online by myself"], SKY, "8"), ("At my bank branch", pb["At my bank branch"], MAG, "4"),
                         ("Agent on phone or WhatsApp", pb["Talk to an agent on phone / WhatsApp, then pay online"], AMBER, "2")], rowh=0.24, labw=1.75, maxv=17)
T(s, 9.36, 3.92, 3.5, 0.58, [[B("Last policy bought: ", size=6.7, color=INDIGO), (f"16 of 23 through an agent, 4 through a bank, 2 online. Only {pb['Fully online by myself']} of 31 want to go fully online.", {"size": 6.7, "color": MUT})]], ls=1.02)
card(s, 9.24, 4.63, 3.69, 1.8, "WHAT THIS MEANS FOR VAADA", tcolor=MAG)
for i, (a, b) in enumerate([("People first.", "A person confirms every sale; AI sits behind."), ("WhatsApp, not apps.", "23 of 31 are very comfortable reading it."), ("Voice bots lose.", "13 of 31 are not comfortable with one."), ("Bank is a bridge.", "Only 7 of 31 trust their RM a lot; use salary data, not a sales pitch.")]):
    T(s, 9.38, 4.9+i*0.375, 3.45, 0.36, [[B(a+" ", size=6.7, color=INDIGO), (b, {"size": 6.7})]], ls=1.0)
strip(s, 6.52, "READ-ACROSS", [("Trust sits with people and channels they already use: ", {}), B("a person confirms every sale, WhatsApp carries the messages, and the bank supplies the salary moment, not the sales pitch.", color="FF8DBE")], h=0.5)
footer(s, 7, f"Source: Team Challengers primary survey, Google Form, Nov 2026, n={N}; raw responses are held privately (no names or contact details collected). Percentages are of 31 unless stated; 23 hold a life policy. Trust chart sorted by 'trust a lot'.")

# ---- A4 research 2
s = annex(4, "Primary research (2/3): what stops people, what they can pay, what worries them", "Barriers, lapses and money, from the same 31 respondents. The pattern: forgetting and framing, not refusal.")
card(s, 0.4, 1.38, 4.1, 2.45, "WHAT STOPS OR STOPPED YOU?  (the 15 who named a barrier)")
bl = sorted(SV["barriers"].items(), key=lambda kv: -kv[1]); nm_map = {"Premiums feel too high": "Premiums feel too high", "No urgency – will do it later": "No urgency, will do it later", "Prefer FD / gold / mutual funds / property": "Prefer FD / gold / MF / property",
      "No spare money right now": "No spare money right now", "Family decides (not me)": "Family decides, not me", "Not sure the claim will actually be paid": "Not sure the claim will be paid", "I do not understand the products": "Do not understand products",
      "Fear of being mis-sold by agents": "Fear of being mis-sold", "Paperwork or medical tests are a hassle": "Paperwork / medicals a hassle"}
bl = [(k, v) for k, v in bl if k in nm_map]; bcol = [MAG, CORAL, AMBER, SKY, INDIGO, MINT, GREY, GREY, GREY]
hbars(s, 0.52, 1.67, 3.9, [(nm_map[k], v, bcol[i], f"{v}") for i, (k, v) in enumerate(bl)], rowh=0.225, labw=2.0, maxv=7)
card(s, 4.62, 1.38, 4.1, 2.45, "WHAT WOULD MAKE YOU TRUST A SELLER?  (pick up to 3, n=31)")
td = sorted(SV["trust_drivers"].items(), key=lambda kv: -kv[1]); tm = {"Shows an insurer ID and licence": "Shows insurer ID and licence", "She is known to my family / community": "Known to my family / community", "Explains in my language": "Explains in my language",
      "Helps with claims": "Helps with claims", "Does not push a high premium": "Does not push a high premium", "Gives a simple written summary": "Gives a simple written summary", "Backed by an insurer I trust": "Backed by an insurer I trust"}
hbars(s, 4.74, 1.67, 3.9, [(tm[k], v, [INDIGO, INDIGO, SKY, SKY, MAG, MAG, GREY][i], str(v)) for i, (k, v) in enumerate(td)], rowh=0.255, labw=2.1, maxv=16)
T(s, 4.74, 3.5, 3.9, 0.3, [[B("Licence and a known face tie for first. ", size=6.5, color=INDIGO), ("Vaada shows both on every screen.", {"size": 6.5, "color": MUT})]], ls=1.0)
card(s, 8.84, 1.38, 4.09, 2.45, "WHAT WORRIES YOU ABOUT AI IN INSURANCE?  (pick up to 2)")
aw = SV["ai_worry"]
hbars(s, 8.96, 1.67, 3.9, [("My data privacy", aw["My data privacy"], MAG, f"{aw['My data privacy']}"), ("Wrong or biased advice", aw["Wrong or biased advice"], CORAL, f"{aw['Wrong or biased advice']}"), ("I want a human to decide", aw["I want a human to decide"], AMBER, f"{aw['I want a human to decide']}"),
                         ("Do not understand how it works", aw["I do not understand how it works"], GREY, "1"), ("Nothing: not worried", aw["Nothing – I am not worried"], GREY, "1")], rowh=0.25, labw=2.0, maxv=22)
T(s, 8.96, 3.0, 3.9, 0.8, [[B("71% name privacy. ", size=6.6, color=MAG), ("So consents default OFF, data use is limited to the salary-credit date and loan-sanction events, and the AI only explains a number the rules already set.", {"size": 6.6, "color": MUT})]], ls=1.03)
card(s, 0.4, 3.93, 4.1, 2.5, "LAPSES: WHY IT HAPPENS AND WHAT WOULD HELP")
T(s, 0.54, 4.2, 3.85, 0.42, [[B("5 of 23", size=15, color=CORAL), C("   paid late; all 5 said they forgot", MUT, size=7)]], anchor="m")
hp = SV["help_pay"]
hbars(s, 0.52, 4.68, 3.9, [("WhatsApp reminder", hp["WhatsApp reminder in my language"], MINT, "10"), ("UPI AutoPay", hp["UPI AutoPay (auto-debit)"], SKY, "6"), ("Agent visit or call", hp["Agent visit or call before the due date"], AMBER, "5"),
                          ("Paid-and-covered summary", hp["Simple summary of what I paid and what is covered"], INDIGO, "5"), ("Due date matched to income", hp["Due date matched to my income cycle (salary / harvest)"], GREY, "1")], rowh=0.245, labw=2.0, maxv=10)
T(s, 0.54, 5.95, 3.85, 0.44, [[("Asked of 23 insured, pick up to 2. ", {"size": 6.4, "color": MUT}), B("Vaada: WhatsApp + AutoPay on the day after salary.", size=6.4, color=INDIGO)]], ls=1.0)
card(s, 4.62, 3.93, 4.1, 2.5, "COULD YOU COMFORTABLY PAY PER YEAR FOR COVER?")
af = SV["afford"]; ak = ["I cannot afford any right now", "Below ₹3,000", "₹3,000 – ₹6,000", "₹6,000 – ₹12,000", "₹12,000 – ₹24,000", "Above ₹24,000"]
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, 4.66, 4.2, 4.0, 1.7, ["Cannot", "<₹3K", "₹3–6K", "₹6–12K", "₹12–24K", ">₹24K"], [("n", [af.get(k, 0) for k in ak])], [INDIGO], point_colors=[CORAL, GREY, MINT, MINT, MINT, MINT], gap=40, fs=7, lab_pos=XL_LABEL_POSITION.OUTSIDE_END, maxv=9)
T(s, 4.76, 5.93, 3.85, 0.47, [[B("25 of 31 (81%) ", size=6.5, color=MINT), ("can pay ₹3,000+ a year; all 5 who cannot are over 45. Vaada's first ₹10 lakh costs about ₹1,140 a year.", {"size": 6.5, "color": MUT})]], ls=1.02)
card(s, 8.84, 3.93, 4.09, 2.5, "HOW WOULD YOU LIKE TO PAY?  (n=31)")
pp = SV["pay_pref"]
hbars(s, 8.96, 4.22, 3.9, [("Bank auto-debit (NACH)", pp["Bank auto-debit (NACH / ECS)"], INDIGO, "10"), ("UPI, manual each time", pp["UPI – I pay manually each time"], SKY, "9"), ("UPI AutoPay", pp["UPI AutoPay (auto-debit)"], MAG, "8"), ("Cash or cheque via agent", pp["Cash / cheque via agent"], AMBER, "3"), ("Card", pp["Card"], GREY, "1")], rowh=0.26, labw=1.9, maxv=11)
T(s, 8.96, 5.62, 3.9, 0.78, [[B("18 of 31 ", size=6.6, color=INDIGO), ("choose an auto-debit (NACH or UPI AutoPay). Among under-35s it is 6 of 8 for UPI AutoPay alone, so Vaada offers UPI AutoPay or the SBI account, timed to salary.", {"size": 6.6, "color": MUT})]], ls=1.03)
strip(s, 6.52, "READ-ACROSS", [("Nobody refused insurance. ", {}), B("The barriers are urgency, framing and forgetting, so Vaada shows the need (Promise Map), shrinks the price (₹3 a day) and removes the lapse (AutoPay + WhatsApp).", color="FF8DBE")], h=0.5)
footer(s, 8, f"Source: Team Challengers primary survey, Nov 2026, n={N}. Barrier base: the 15 respondents who named at least one barrier (others said 'already well covered'). Multi-select questions sum to more than 100%.")

# ---- A5 research 3
s = annex(5, "Primary research (3/3): under-35s vs 45+, in their own words, and where we fall short", "The comparison that matters for a first-salary product is the small one. We show it, label it directional, and say how we will fix it.")
card(s, 0.4, 1.38, 6.1, 3.3, f"UNDER-35s (n={SV['young_n']}) vs 45+ (n={SV['older_n']}): SHARE OF EACH GROUP")
yg, og = SV["young"], SV["older"]; yn, on = SV["young_n"], SV["older_n"]
cmp_ = [("Very comfortable on WhatsApp", yg["whatsapp_very"]/yn*100, og["whatsapp_very"]/on*100), ("Choose UPI AutoPay", yg["upi_autopay"]/yn*100, og["upi_autopay"]/on*100),
        ("Very comfortable: agent + AI app", yg["ai_agent_very"]/yn*100, og["ai_agent_very"]/on*100), ("Worry about privacy", yg["privacy"]/yn*100, og["privacy"]/on*100),
        ("Trust family / friends a lot", yg["trust_family"]/yn*100, og["trust_family"]/on*100), ("Trust insurer app / site a lot", yg["trust_app"]/yn*100, og["trust_app"]/on*100)]
chart(s, XL_CHART_TYPE.BAR_CLUSTERED, 0.45, 1.65, 6.0, 3.0, [c[0] for c in cmp_], [("Under-35s (n=8)", [round(c[1]) for c in cmp_]), ("45+ (n=23)", [round(c[2]) for c in cmp_])], [MAG, INDIGO], legend=True, fmt='0"%"', gap=45, overlap=-5, reverse=True, fs=7.2, lab_pos=XL_LABEL_POSITION.OUTSIDE_END, maxv=112, lab_colors=[MAG, INDIGO])
card(s, 6.62, 1.38, 6.31, 3.3, "IN THEIR OWN WORDS  (“what would make buying or renewing easier?”)", tcolor=INDIGO)
for i, (q, who) in enumerate(SV["quotes"]):
    col = i % 2; row = i//2; x = 6.76+col*3.07; y = 1.7+row*0.98; yc = MAG if "25–34" in who else INDIGO
    R(s, x, y, 2.97, 0.9, fill=SOFT, line=None, rad=0.07); R(s, x, y+0.1, 0.05, 0.7, fill=yc, line=None, rad=0.02)
    T(s, x+0.14, y+0.06, 2.76, 0.58, [[(f"“{q}”", {"size": 8, "italic": True})]], ls=1.02); T(s, x+0.14, y+0.67, 2.76, 0.2, [[B(who, size=6.1, color=yc)]])
card(s, 0.4, 4.78, 6.1, 1.65, "WHAT THE COMPARISON SAYS", tcolor=MAG)
for i, (a, b) in enumerate([("Payments change with age.", "6 of 8 under-35s choose UPI AutoPay against 2 of 23 older. Vaada's AutoPay default is built for the young."), ("Everyone is on WhatsApp.", "7 of 8 and 16 of 23 are very comfortable, so it is the one channel that suits both."),
                            ("Trust in apps is thin at every age.", "2 of 8 and 8 of 23 trust an insurer's app a lot, which is why a person confirms every sale.")]):
    T(s, 0.54, 5.04+i*0.46, 5.85, 0.44, [[B(a+" ", size=7.4, color=INDIGO), (b, {"size": 7.4})]], ls=1.02)
card(s, 6.62, 4.78, 6.31, 1.65, "HONEST LIMITS, AND WHAT WE DO ABOUT THEM", tcolor=CORAL)
for i, (a, b) in enumerate([("Skews older.", "74% are 45–64; none is under 25. Vaada's core user is 22–30."), ("Our own networks.", "Not a random sample: 45% Tier 2/3, 48% prefer Hindi, 52% women."),
                            ("Small cut.", "The under-35 group is 8 people. We treat it as a hint."), ("Fix before the finals.", "A 100+ response survey of 18–30 year-olds on first-salary behaviour and the Promise Map, plus 5 depth interviews.")]):
    T(s, 6.76, 5.04+i*0.34, 6.05, 0.34, [[B(a+" ", size=7.2, color=CORAL), (b, {"size": 7.2})]], ls=1.0)
strip(s, 6.52, "BOTTOM LINE", [("Primary research gives direction and design rules; ", {}), B("market data (Annexure 7) and SBI Life's own targets give scale.", color="FF8DBE"), (" The pilot gives the numbers.", {})], h=0.5)
footer(s, 9, f"Source: Team Challengers primary survey, Nov 2026, n={N}. Under-35 = age group 25–34. Quotes are verbatim answers with light spelling fixes only. 45+ comparison base is 23 respondents.")

# ---- A6 SmartCare teardown
s = annex(6, "SmartCare teardown: what the app does today, and what Vaada adds", "From the current Google Play listing and screenshots (Dec 2026). We keep every existing screen; Vaada adds a front door, four modules and a trust layer.")
card(s, 0.4, 1.38, 6.0, 2.95, "THE REAL APP TODAY  (Google Play screenshots, personal data blurred at source)")
sh = [("sc_login", "1", "Login: mobile, email or policy; DOB, captcha, OTP"), ("sc_quick", "2", "Quick Services: 8 tiles, 5 are servicing tasks"), ("sc_menu", "3", "Menu: “Buy Online” sits under the hamburger"), ("sc_online", "4", "Online Services: view, manage, renew")]
x = 0.53
for nm_, n_, cap in sh:
    wi = 1.36; R(s, x-0.03, 1.69, wi+0.06, 1.95, fill=None, line=GREY, rad=0.04); PIC(s, A/f"{nm_}.png", x, 1.72, w=wi); num(s, x+0.05, 1.77, 0.24, n_, fill=MAG, size=8)
    T(s, x, 3.7, wi, 0.6, [[(cap, {"size": 6.5})]], ls=1.0); x += wi+0.12
card(s, 0.4, 4.4, 6.0, 0.8, "PATTERN", tcolor=MAG)
T(s, 0.54, 4.64, 5.75, 0.55, [[("The app is a servicing tool. Every path starts from an existing policy; buying sits in the menu, and PMJJBY (a ₹2 lakh scheme) is the only visible protection offer, against a ₹42 lakh need in our example.", {"size": 6.9})]], ls=1.04)
tab = [("", "SmartCare today", "With Vaada"), ("Who can start", "Someone with a policy; others find “Buy Online” in the menu", "Anyone with a mobile number; no policy needed"), ("First question", "Mobile, date of birth, captcha, OTP", "“Who are you looking after?”"),
       ("The number", "Calculators and quotes, per product", "One number from your promises; sum shown"), ("Price framing", "Premium per plan", "₹ a day, from ₹3; debit after salary"),
       ("Life changes", "Frequency Change, Fund Switch, loans", "Home loan, marriage, baby: raise cover in one tap"), ("The family", "Nominee details on a form", "Nominee gets a WhatsApp card and claim kit"),
       ("Trust layer", "Not surfaced in the app", "Consent off by default, nudge cap, “Talk to a person”")]
card(s, 0.4, 5.27, 6.0, 0.45, None); T(s, 0.54, 5.27, 5.75, 0.45, [[B("What we keep: ", size=7, color=MINT), ("the 4-tab bar, OTP login with captcha, Auto Debit and online revival, Knowledge Center, Locate Us.", {"size": 7})]], anchor="m", ls=1.0)
cw = [1.0, 2.65, 2.65]; tx, ty, rh = 6.55, 1.38, 0.54
for ri, row in enumerate(tab):
    R(s, tx, ty+ri*rh, sum(cw), rh-0.04, fill=INDIGO if ri == 0 else WHITE, line=None if ri == 0 else BORD, rad=0.06); xx = tx
    for ci, v in enumerate(row):
        col = WHITE if ri == 0 else (INDIGO if ci == 0 else (TXT if ci == 1 else MINT))
        T(s, xx+0.08, ty+ri*rh, cw[ci]-0.14, rh-0.04, [[B(v, size=6.8 if ri else 7.4, color=col) if (ri == 0 or ci == 0 or ci == 2) else (v, {"size": 6.8, "color": col})]], anchor="m", ls=1.0); xx += cw[ci]
for i, (b, c, col) in enumerate([("4.2★", "Google Play rating", INDIGO), ("8.47K", "reviews", MAG), ("10L+", "installs", SKY), ("4 tabs", "Home, My Policy, Pay Premium, Profile", MINT)]):
    stat(s, 0.4+i*3.15, 5.82, 3.05, 0.6, b, c, col, bs=12, cs=6.8, fill=WHITE, line=BORD)
strip(s, 6.52, "DESIGN RULE", [("We copied the app's real look (indigo-to-magenta header, lavender background, white cards, the four tabs) so Vaada reads as ", {}), B("part of SmartCare, not a new app.", color="FF8DBE")], h=0.5)
footer(s, 10, "Screenshots: SBI Life SmartCare on Google Play (public listing), used for analysis; personal data in them is blurred at source. Vaada screens are our concept, not an SBI Life product.")

# ---- A7 market
s = annex(7, "Market: why SBI Life is the right insurer to ship Vaada, and why now", "Public data, charted. SBI Life leads private insurers on scale and bank distribution; its experience score and young-customer reach are where Vaada adds most.")
card(s, 0.4, 1.38, 4.1, 2.62, "PRIVATE LIFE INSURERS BY NEW BUSINESS PREMIUM, FY25  (₹ bn)")
nbmap = {"SBI Life Insurance Company": "SBI Life", "HDFC Life Insurance Company": "HDFC Life", "ICICI Prudential Life Insurance Company": "ICICI Pru", "Bajaj Allianz Life Insurance Company": "Bajaj Allianz",
         "MaxLife Insurance Company": "Max Life", "TATA AIA Life Insurance Company": "Tata AIA", "Aditya Birla Sun Life Insurance Company": "ABSL", "Kotak Mahindra Life Insurance": "Kotak Life"}
nb = [(nbmap.get(n, n), v) for n, v in MK["nbp_fy25"] if n in nbmap]
chart(s, XL_CHART_TYPE.BAR_CLUSTERED, 0.43, 1.62, 4.05, 2.35, [n for n, _ in nb], [("₹ bn", [round(v, 1) for _, v in nb])], [GREY], point_colors=[MAG]+[GREY]*7, fmt="0", gap=35, reverse=True, lab_pos=XL_LABEL_POSITION.OUTSIDE_END, maxv=430)
card(s, 4.62, 1.38, 4.1, 2.62, "NET PROMOTER SCORE, 2023: SBI LIFE RANKS 5TH OF 10")
nps = MK["nps"]
chart(s, XL_CHART_TYPE.BAR_CLUSTERED, 4.65, 1.62, 4.05, 2.35, [n for n, _ in nps], [("NPS", [v for _, v in nps])], [GREY], point_colors=[MAG if n == "SBI Life" else GREY for n, _ in nps], fmt="0", gap=35, reverse=True, lab_pos=XL_LABEL_POSITION.OUTSIDE_END, maxv=75)
card(s, 8.84, 1.38, 4.09, 2.62, "LIC vs PRIVATE INSURERS: SHARE OF MARKET, %")
sl = MK["share_lic_private"]
chart(s, XL_CHART_TYPE.COLUMN_STACKED, 8.87, 1.62, 4.03, 2.35, [a.replace("FY 20", "FY") for a, _, _ in sl], [("LIC", [round(b) for _, b, _ in sl]), ("Private", [round(c) for _, _, c in sl])], [GREY, INDIGO], legend=True, gap=40, overlap=100, fs=7, lab_colors=[TXT, WHITE])
card(s, 0.4, 4.1, 4.1, 2.33, "HOW LIFE INSURANCE IS BOUGHT: SHARE OF NEW BUSINESS, %")
chn = MK["channels"]
chart(s, XL_CHART_TYPE.COLUMN_STACKED, 0.43, 4.34, 4.05, 2.07, [a.replace("FY 20", "FY") for a, *_ in chn], [("Banca", [r[2] for r in chn]), ("Agency", [r[1] for r in chn]), ("Direct", [r[5] for r in chn]), ("Other", [r[3]+r[4] for r in chn])],
      [MAG, INDIGO, SKY, GREY], legend=True, gap=40, overlap=100, fs=6.8, lab_colors=[WHITE, WHITE, WHITE, TXT], lab_size=6.5)
card(s, 4.62, 4.1, 4.1, 2.33, "SBI LIFE FY26 SCORECARD", tcolor=INDIGO)
sc = [("₹242.7 bn", "APE, +13%"), ("₹66.7 bn", "value of new business"), ("27.5%", "VNB margin"), ("≈60%", "of APE via banca"), ("₹4,622 cr", "protection NBP"), ("3.1 lakh", "agents")]
for i, (b, c) in enumerate(sc): stat(s, 4.74+(i % 3)*1.3, 4.42+(i//3)*0.95, 1.24, 0.88, b, c, MAG if i in (2, 3) else INDIGO, bs=11, cs=6.4)
card(s, 8.84, 4.1, 4.09, 2.33, "WHY NOW", tcolor=MINT)
for i, (a, b) in enumerate([("Product ready.", "Smart Shield Plus with Future Proofing launched Aug 2025."), ("Brand ready.", "“Karo poore apne iraade, Apno se kiye sabhi vaade” and the Jolly & Polly campaign frame insurance as an enabler (Jan 2026)."),
                            ("Customers ready.", "Rural internet users 548 mn vs urban 410 mn (2025); SBI Life's CEO names the 22–40s as the growth cohort."), ("Rails ready.", "UPI AutoPay, DPDP consent norms, and Bima Sugam, live since Dec 2026.")]):
    T(s, 8.98, 4.37+i*0.51, 3.85, 0.5, [[B(a+" ", size=7.2, color=MINT), (b, {"size": 7.2})]], ls=1.0)
strip(s, 6.52, "SO WHAT", [("SBI Life sells ≈60% of its business through bank partners, yet 55% of our respondents still want a person beside them. ", {}), B("Vaada fits that grain: a bank-led first salary, a person at the last step.", color="FF8DBE")], h=0.5)
footer(s, 11, "Sources: IRDAI annual report 2025, Hansa Research / Media Infoline 2023, LIC investor presentation Feb 2025, Benori Knowledge 2022 (all via Statista); SBI Life FY26 results as reported by Emkay, Angel One and JM Financial; exchange4media Jan 2026. Channel data ends FY22; the ≈60% banca figure is SBI Life's own FY26 mix.")

# ---- A8 risks and pilot
s = annex(8, "Risks, safeguards and the 6-month pilot plan", "What could go wrong, what we built to stop it, and how we will know. Every gate is a number the pilot can measure.")
tab = [("Risk", "Safeguard in the design", "Metric we watch"),
       ("Mis-selling to first-time buyers", "Rule-based number shown line by line; a person confirms suitability before issue; free-look period applies", "Complaints and cancellations in free-look vs control"),
       ("Privacy and the DPDP Act, 2023", "Every data use is a switch, off by default; only salary-credit date and loan-sanction event, never balances or spending", "Consent rate; delete requests; zero data incidents"),
       ("Nudge fatigue", "Customer sets a monthly cap of 1, 2 or 4; receipts do not count as nudges", "Opt-out rate below 10%"),
       ("AI gives wrong advice", "AI does not choose cover or plan; it explains the sum and picks a debit day", "Advisor overrides; “this number is wrong” taps"),
       ("Product and regulatory fit", "Built on Smart Shield Plus as filed; no new product assumed; Future Proofing limits come from the policy terms", "Compliance sign-off before launch"),
       ("Under-insurance at the low end", "₹3 a day is a start, not an end: the Promise Map shows the gap and step-up prompts close it", "Share who raise cover within 12 months")]
cw = [2.0, 3.4, 2.3]; tx, ty, rh = 0.4, 1.38, 0.58
for ri, row in enumerate(tab):
    R(s, tx, ty+ri*rh, sum(cw), rh-0.04, fill=INDIGO if ri == 0 else WHITE, line=None if ri == 0 else BORD, rad=0.06); xx = tx
    for ci, v in enumerate(row):
        T(s, xx+0.08, ty+ri*rh, cw[ci]-0.14, rh-0.04, [[B(v, size=7.4 if ri == 0 else 6.7, color=WHITE if ri == 0 else MAG) if (ri == 0 or ci == 0) else (v, {"size": 6.6, "color": TXT if ci == 1 else INDIGO})]], anchor="m", ls=1.0); xx += cw[ci]
card(s, 8.3, 1.38, 4.63, 4.0, "6-MONTH PILOT PLAN", tcolor=INDIGO)
gx = 10.0; gw = 2.85
for i, m_ in enumerate(["M1", "M2", "M3", "M4", "M5", "M6"]): T(s, gx+i*gw/6, 1.66, gw/6, 0.18, [[B(m_, size=6.8, color=MUT)]], align="c")
gantt = [("Consent and compliance review", 0, 2, MAG), ("Build add-on and rules engine", 0, 3, INDIGO), ("Advisor and branch training", 1, 3, SKY), ("Launch in 2 cities", 3, 4, MINT), ("Run with control group", 3, 6, AMBER), ("Read gates, decide scale", 5, 6, CORAL)]
for i, (lab, a, b, col) in enumerate(gantt):
    y = 1.92+i*0.46; T(s, 8.42, y, 1.55, 0.36, [[(lab, {"size": 6.6})]], anchor="m", ls=1.0); R(s, gx, y+0.06, gw, 0.24, fill=SOFT, line=None, rad=0.04); R(s, gx+a*gw/6, y+0.06, (b-a)*gw/6, 0.24, fill=col, line=None, rad=0.05)
T(s, 8.42, 4.72, 4.4, 0.62, [[B("Where: ", size=6.7, color=INDIGO), ("one metro and one Tier-2 city. ", {"size": 6.7}), B("Who: ", size=6.7, color=INDIGO), ("SBI salary-account customers aged 22–30 with no SBI Life policy, split into Vaada and control.", {"size": 6.7})]], ls=1.04)
card(s, 0.4, 5.5, 7.9, 0.93, "THE GATES: SCALE ONLY IF ALL FOUR ARE MET", tcolor=MINT)
for i, (b, c) in enumerate([("≥55%", "Promise Maps finished"), ("≥3%", "finished maps that start a policy"), ("<10%", "nudge opt-outs"), ("≥ control", "90-day persistency")]):
    x = 0.55+i*1.95; T(s, x, 5.78, 1.8, 0.3, [[B(b, size=13, color=MINT)]]); T(s, x, 6.08, 1.85, 0.3, [[(c, {"size": 6.7, "color": MUT})]], ls=1.0)
card(s, 8.3, 5.5, 4.63, 0.93, "IF A GATE IS MISSED", tcolor=CORAL)
T(s, 8.44, 5.76, 4.4, 0.65, [[("Fix the failing step (framing, price or channel) and re-run for 3 months, or stop. Year-2 and Year-3 budgets are released only after the gates clear.", {"size": 7.6})]], ls=1.04)
strip(s, 6.52, "PRINCIPLE", [("Small, measured, reversible: ", {}), B("a pilot inside an app SBI Life already runs, on a product it already sells, with a control group deciding whether it scales.", color="FF8DBE")], h=0.5)
footer(s, 12, "Pilot design and gates are team proposals. DPDP = Digital Personal Data Protection Act, 2023. Free-look period as per IRDAI policyholder regulations and the policy document.")

# ---- A9 sources
s = annex(9, "Sources and notes", "Every external number in the deck, and where it came from. Team estimates are labelled as such.")
srcs = [("Awareness 85%, consideration 55%, ownership 28%; reasons: promotions 85%, fear 66%, prudence 54%", "Policybazaar, “How India Buys Insurance” (Feb–Mar 2023, n=1,651, ages 23+), via Statista."),
        ("Life penetration 4.6% (FY10) to 2.7% (FY25); private insurers' NBP FY25; SBI Life ₹355.8 bn", "IRDAI, Insurance in India 2025 and IRDAI annual report 2025, via Statista."),
        ("Protection gap above 90% for ages 26–35", "Society of Actuaries e-newsletter “Indian Insurance Sector at Crossroads” (Jun 2025); Business Standard (Dec 2023), citing Swiss Re."),
        ("SBI Life targets ages 22–40; customers want to start early with affordable products", "exchange4media, interview with SBI Life's MD and CEO and Chief of Brand (21 Jan 2026)."),
        ("FY26 APE ₹242.7 bn, VNB ₹66.7 bn, VNB margin 27.5%, banca ≈60% of APE, protection NBP ₹4,622 cr", "Brokerage notes on SBI Life FY26 results (Emkay, Angel One, JM Financial). One source shows 52% banca for a single quarter."),
        ("LIC 71.8% to 58.9% market share (FY17–FY24); channel mix FY17–FY22; NPS 2023 (SBI Life 57)", "LIC investor presentation (Feb 2025); Benori Knowledge (2022); Hansa Research / Media Infoline (2023); all via Statista."),
        ("9 banca partners, 40,000+ partner branches, 3.1 lakh agents, 1,244 offices", "SBI Life, as given in the IdeationX 3.0 case brief."),
        ("YONO 10.5 crore registered users (registered, not active)", "SBI Q1 FY27 results, as reported (Aug 2026)."),
        ("Smart Shield Plus with Future Proofing (launched Aug 2025)", "SBI Life press release (Aug 2025) and trade coverage. Increase limits and conditions are in the policy document."),
        ("SmartCare 4.2★, 8.47K reviews, 10 lakh+ installs; screens and login flow", "Google Play listing, SBI Life Smart Care (Dec 2026)."),
        ("Rural internet users 548 mn vs urban 410 mn (2025)", "Kantar and IAMAI, via Business Standard and Statista (Jan 2026)."),
        ("Bima Sugam live from Dec 2026; IdeationX 3.0 (200 campuses, finale Feb 2027)", "MediaInfoline, 8 Dec 2026."),
        ("Primary survey, n=31 (Nov 2026)", "Team Challengers Google Form. Aggregates in research/survey_summary.json; raw rows held privately."),
        ("Impact, premium, cost, pilot gates", "Team estimates and proposals; see Annexures 2 and 8. Workbook: research/impact_model.xlsx.")]
for i, (a, b) in enumerate(srcs):
    y = 1.38+i*0.4; R(s, 0.4, y, 12.53, 0.36, fill=WHITE, line=BORD, rad=0.05)
    num(s, 0.5, y+0.075, 0.2, i+1, fill=INDIGO, size=6.5)
    T(s, 0.82, y, 5.7, 0.36, [[B(a, size=6.9, color=INDIGO)]], anchor="m", ls=0.98); T(s, 6.65, y, 6.2, 0.36, [[(b, {"size": 6.7, "color": MUT})]], anchor="m", ls=0.98)
footer(s, 13, "Concept deck for the IdeationX 3.0 idea-screening round. Not affiliated with or endorsed by SBI Life. Prototype: "+LIVE)

out = HERE/"SBI_Life_IdeationX3_Vaada_TeamChallengers.pptx"; prs.save(out); print("saved", out, "·", len(prs.slides), "slides")
print("\n".join(WARN) if WARN else "no text-fit warnings")
