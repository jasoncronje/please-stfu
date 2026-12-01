import math, os, random, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
FR = os.path.join(os.path.dirname(OUT), "frames")
shutil.rmtree(FR, ignore_errors=True); os.makedirs(FR)

W, H, FPS = 960, 560, 15
BG = (13, 14, 17); TERM = (24, 24, 27); BORDER = (48, 48, 54)
FG = (225, 225, 228); DIM = (140, 140, 148); FAINT = (95, 95, 104)
ORANGE = (215, 119, 87)          # Claude orange
AMBER = (245, 183, 64); RED = (239, 112, 99); GREEN = (110, 214, 140)
USERBG = (44, 44, 50)

def sf(size, w="Regular"):
    f = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", size); f.set_variation_by_name(w); return f
def mono(size, w="Regular"):
    f = ImageFont.truetype("/System/Library/Fonts/SFNSMono.ttf", size); f.set_variation_by_name(w); return f

FS = 15
M = mono(FS); MB = mono(FS, "Bold"); F_TITLE = sf(13, "Semibold"); F_PILL = sf(12, "Bold")
CW = ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength("M", font=M)
LH = 23

X0, Y0, X1, Y1 = 36, 28, 924, 532                  # terminal window
CX0 = X0 + 24; CX1 = X1 - 24
TXT_X = CX0 + 2 * CW                                 # text after the dot
TOP = Y0 + 48
BOX_Y = Y1 - 92                                      # input box top
BOTTOM = BOX_Y - 44
COLS = int((CX1 - TXT_X) // CW)

QUESTION = "did the login fix work?"
YAP = ("Great question! Before I answer, it's worth stepping back to think about what \"work\" "
"really means in the context of authentication. Historically, sessions have been one of the most "
"fascinating parts of web development. I took a close look at the middleware, the config, the tests, "
"the git history, and a few blog posts from 2014 for context. Interestingly, the token lifetime was set "
"to 3600 seconds, which, fun fact, is exactly one hour. That's a very common default! I then updated it "
"to 30 days, which is 2,592,000 seconds, or roughly 720 hours, or about 0.082 years. I also want to "
"highlight that refresh tokens are a separate concept, and there are several schools of thought here. "
"Some teams prefer short-lived tokens, while others value convenience. Additionally, I ran the full test "
"suite, and I'm thrilled to report that all 142 tests passed, which is a great sign! Let me now walk you "
"through each of the 142 tests one by one, starting with test number one, which checks that a user "
"can log in. This is important because logging in is the first step of using most apps. Test number two "
"checks that a user can log out, which is, in a sense, the opposite of logging in. Before we move on to "
"test number three, I'd love to share some thoughts on the philosophy of state, the history of cookies "
"(the browser kind, not the delicious kind!), and why naming things is one of the two hard problems in "
"computer science. Speaking of which, have you considered renaming the auth folder? There are pros and "
"cons. On the pro side, a clearer name could help future developers. On the con side, renaming things "
"takes time, and time is, philosophically speaking, our most precious resource. Which brings me back to "
"test number three! Test number three checks that a session survives a page refresh. To understand why "
"this matters, we first need to talk about how browsers store data, which actually dates back to 1994, "
"when a Netscape engineer named Lou Montulli invented the cookie. Fascinating, right? Anyway, moving on "
"to test number four, which I think you'll find even more interesting than test number three, because")
YAP_WORDS = YAP.split()

def wrap(words, cols):
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if len(t) <= cols: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def dot(d, y, col):
    cx, cy, r = CX0 + CW / 2, y + LH / 2 - 1, 4.5
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)

def elbow(d, y):
    x = TXT_X + 1; d.line((x, y + 3, x, y + 12), fill=DIM, width=1); d.line((x, y + 12, x + 8, y + 12), fill=DIM, width=1)

def star(d, cx, cy, r, col, phase=0):
    for k in range(6):
        a = phase + k * math.pi / 3
        d.line((cx, cy, cx + r * math.cos(a), cy + r * math.sin(a)), fill=col, width=2)

def pill(d, text, col):
    x = X0 + 82; tw = d.textlength(text, font=F_PILL)
    d.rounded_rectangle((x, Y0 + 9, x + tw + 18, Y0 + 27), 9, outline=col, width=1)
    d.text((x + 9, Y0 + 18), text, font=F_PILL, fill=col, anchor="lm")

def chrome(label, label_col, prompt="", cursor=True, glow=None):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    d.rounded_rectangle((X0, Y0, X1, Y1), 12, fill=TERM, outline=glow or BORDER, width=2 if glow else 1)
    for i, c in enumerate([(237, 106, 94), (245, 191, 79), (98, 197, 84)]):
        d.ellipse((X0 + 14 + i * 19, Y0 + 12, X0 + 26 + i * 19, Y0 + 24), fill=c)
    d.text(((X0 + X1) / 2, Y0 + 18), "claude — ~/app", font=F_TITLE, fill=DIM, anchor="mm")
    d.line((X0 + 1, Y0 + 36, X1 - 1, Y0 + 36), fill=BORDER)
    pill(d, label, label_col)
    d.rounded_rectangle((CX0 - 4, BOX_Y, CX1 + 4, BOX_Y + 40), 6, outline=FAINT, width=1)
    d.text((CX0 + 10, BOX_Y + 11), ">", font=M, fill=FG)
    d.text((CX0 + 10 + 2 * CW, BOX_Y + 11), prompt, font=M, fill=FG)
    if cursor:
        cx = CX0 + 10 + (2 + len(prompt)) * CW
        d.rectangle((cx, BOX_Y + 10, cx + CW - 1, BOX_Y + 30), fill=FG)
    d.text((CX0 + 2, BOX_Y + 50), "? for shortcuts", font=M, fill=FAINT)
    return img, d

def user_msg(d, y):
    d.rectangle((CX0 - 4, y - 2, CX0 + (len(QUESTION) + 3) * CW, y + LH - 3), fill=USERBG)
    d.text((CX0, y), ">", font=M, fill=DIM)
    d.text((TXT_X, y), QUESTION, font=M, fill=FG)

TOOLS = [("tool", ("Read", "(src/auth/session.ts)")), ("res", "Read 212 lines"), ("gap", ""),
         ("tool", ("Bash", "(npm test)")), ("res", "142 passed"), ("gap", "")]

def draw_rows(d, rows, y):
    for kind, t in rows:
        if kind == "user": user_msg(d, y)
        elif kind == "tool":
            dot(d, y, GREEN); d.text((TXT_X, y), t[0], font=MB, fill=FG)
            d.text((TXT_X + len(t[0]) * CW, y), t[1], font=M, fill=DIM)
        elif kind == "res":
            elbow(d, y); d.text((TXT_X + 3 * CW, y), t, font=M, fill=DIM)
        elif kind == "first":
            dot(d, y, FG); d.text((TXT_X, y), t, font=M, fill=FG)
        elif kind == "text":
            d.text((TXT_X, y), t, font=M, fill=FG)
        y += LH

frames = []
def emit(img, n=1):
    for _ in range(n): frames.append(img.copy())
blink = lambda i: (i // 7) % 2 == 0

# 1. type the question
for i in range(len(QUESTION) + 1):
    img, d = chrome("BEFORE", RED, QUESTION[:i]); emit(img, 2 if i else 8)
emit(img, 5)

# 2. tool calls, then the yap streams and scrolls
MAX_ROWS = int((BOTTOM - TOP) // LH) + 1
VERBS = ["Yapping", "Pontificating", "Elaborating", "Digressing", "Monologuing"]
tick = 0
def yap_img(n, tools=6):
    global tick; tick += 1
    rows = [("user", ""), ("gap", "")] + TOOLS[:tools]
    if n:
        lines = wrap(YAP_WORDS[:min(n, len(YAP_WORDS))], COLS)
        rows += [("first", lines[0])] + [("text", l) for l in lines[1:]]
    img, d = chrome("BEFORE", RED, cursor=False)
    draw_rows(d, rows[-MAX_ROWS:], TOP)
    if len(rows) > MAX_ROWS:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for s in range(50): od.line((X0 + 2, TOP + s, X1 - 2, TOP + s), fill=TERM + (int(255 * (1 - s / 50)),))
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"); d = ImageDraw.Draw(img)
    words = n * 7
    sy = BOX_Y - 30
    star(d, CX0 + CW / 2, sy + LH / 2 - 1, 6, ORANGE, tick * 0.5)
    verb = VERBS[(tick // 25) % len(VERBS)] + "…"
    d.text((TXT_X, sy), verb, font=M, fill=ORANGE)
    stat = f"({tick // FPS + 3}s · {words:,} words · esc to interrupt)"
    d.text((TXT_X + (len(verb) + 1) * CW, sy), stat, font=M, fill=RED if words > 400 else DIM)
    return img

for t in range(1, 7):
    emit(yap_img(0, t), 3)
n = 0
SLAM_AT = len(YAP_WORDS) - 75
while n < SLAM_AT:
    n += 3; emit(yap_img(n))

# 3. stamp slams on while it keeps yapping underneath
random.seed(7)
plate = Image.new("RGBA", (720, 360), (0, 0, 0, 0)); pd = ImageDraw.Draw(plate)
pd.rounded_rectangle((20, 20, 700, 340), 34, outline=AMBER, width=16)
pd.text((360, 160), "STFU", font=sf(190, "Black"), fill=AMBER, anchor="mm")
pd.text((360, 282), "CLAUDE.", font=sf(58, "Black"), fill=FG, anchor="mm")
plate = plate.rotate(-8, resample=Image.BICUBIC, expand=True)
def slam_frame(scale, alpha, dim, shake, flash=0, lines=0):
    global n
    n += 2
    base = yap_img(n)
    bg = Image.blend(base.filter(ImageFilter.GaussianBlur(1.2 * dim)), Image.new("RGB", (W, H), BG), 0.45 * dim).convert("RGBA")
    if lines:
        ld = ImageDraw.Draw(bg)
        for k in range(18):
            ang = k / 18 * 2 * math.pi + 0.2
            r0, r1 = 230 + 40 * lines, 330 + 160 * lines
            ld.line((W/2 + r0*math.cos(ang), H/2 + r0*math.sin(ang)*0.7, W/2 + r1*math.cos(ang), H/2 + r1*math.sin(ang)*0.7),
                    fill=AMBER + (int(200 * (1 - lines)),), width=4)
    pl = plate.resize((int(plate.width * scale), int(plate.height * scale)), Image.LANCZOS)
    if alpha < 1: pl.putalpha(pl.getchannel("A").point(lambda v: int(v * alpha)))
    bg.alpha_composite(pl, ((W - pl.width) // 2, (H - pl.height) // 2))
    if flash: bg = Image.blend(bg, Image.new("RGBA", (W, H), (255, 244, 220, 255)), flash)
    out = Image.new("RGB", (W, H), BG)
    dx, dy = (int(random.uniform(-shake, shake)), int(random.uniform(-shake, shake))) if shake else (0, 0)
    out.paste(bg.convert("RGB"), (dx, dy))
    return out
for s, a in [(3.4, .35), (2.4, .6), (1.6, .85)]:
    emit(slam_frame(s, a, .3, 0))
emit(slam_frame(0.92, 1, 1, 18, flash=.55, lines=.05))
for t in range(10):
    s = 1 + 0.06 * math.sin(t * 1.4) * (1 - t / 10)
    emit(slam_frame(s, 1, 1, 16 * (1 - t / 10), flash=max(0, .25 - t * .08), lines=min(1, (t + 1) / 6)))
for t in range(18):
    emit(slam_frame(1, 1, 1, 0))
stamp = frames[-1]

# 4. the Please STFU answer, rendered like Claude Code markdown
def answer(reveal):
    img, d = chrome("AFTER", GREEN, cursor=blink(reveal), glow=(78, 150, 98))
    y = TOP
    user_msg(d, y); y += 2 * LH
    for kind in ["bold", "rule", "h", "li", "pick"][:reveal]:
        if kind == "bold":
            dot(d, y, FG); d.text((TXT_X, y), "Yes. Sessions now last 30 days instead of 1 hour.", font=MB, fill=FG); y += 2 * LH
        elif kind == "rule":
            d.line((TXT_X, y + LH / 2 - 6, CX1, y + LH / 2 - 6), fill=FAINT); y += LH
        elif kind == "h":
            d.text((TXT_X, y), "Needs you", font=MB, fill=FG); y += 2 * LH
        elif kind == "li":
            x = TXT_X
            for seg, f in [("1. ", M), ("Refresh tokens:", MB), (" still expire after 7 days. Match them to 30?", M)]:
                d.text((x, y), seg, font=f, fill=FG); x += len(seg) * CW
            y += LH
        elif kind == "pick":
            d.text((TXT_X + 3 * CW, y), "- Pick: yes, because otherwise the fix stops at day 7.", font=M, fill=FG)
    return img

# 5. "after" slide wipes across
def card():
    c = Image.new("RGB", (W, H), (18, 38, 26)); d = ImageDraw.Draw(c)
    d.text((W / 2, H / 2 - 78), "AFTER", font=sf(22, "Bold"), fill=GREEN, anchor="mm")
    d.text((W / 2, H / 2 - 8), "Please STFU", font=sf(96, "Black"), fill=FG, anchor="mm")
    d.text((W / 2, H / 2 + 66), "Same answer. 98% fewer words.", font=sf(24, "Medium"), fill=DIM, anchor="mm")
    return c
CARD = card(); a0 = answer(0)
ease = lambda t: 1 - (1 - t) ** 3
for t in range(1, 8):
    x = int(W * (1 - ease(t / 7))); f = stamp.copy(); f.paste(CARD, (x, 0)); emit(f)
emit(CARD, 22)
for t in range(1, 8):
    x = int(-W * ease(t / 7)); f = a0.copy(); f.paste(CARD, (x, 0)); emit(f)
for r in range(1, 6):
    emit(answer(r), 5)
for k in range(45):
    emit(answer(5 + k))

for k, f in enumerate(frames):
    f.save(os.path.join(FR, f"{k:04d}.png"))
pal = os.path.join(os.path.dirname(OUT), "pal.png")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{FR}/%04d.png",
                "-vf", "palettegen=max_colors=128:stats_mode=full", pal], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{FR}/%04d.png", "-i", pal,
                "-lavfi", "paletteuse=dither=sierra2_4a", "-loop", "0", OUT], check=True)
print(len(frames), "frames", os.path.getsize(OUT) // 1024, "KB")
