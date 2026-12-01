#!/usr/bin/env python3
"""TapeScope demo video builder.
Visuals: data-card slides rendered from REAL live values (fresh probe
2026-12-01, X Layer mainnet block 77,360,724 + testnet registry read-back).
The VM's Chromium is policy-locked to the browser tool, so real app
screenshots were not available to this pipeline; every number on the cards
is a verbatim live eth_call result (docs/LIVE-SNAPSHOT.md + fresh probe).
VO: Helio TTS (demo/vo/s*.mp3), script = SUBMISSION/DEMO_SCRIPT.md beats.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/okx-xlayer-tapeout/demo")
SLIDES = os.path.join(BASE, "slides")
os.makedirs(SLIDES, exist_ok=True)

BG = (7, 10, 20); PANEL = (13, 18, 32); PANEL2 = (17, 24, 48); LINE = (30, 42, 74)
GOLD = (242, 193, 78); GOLD2 = (255, 217, 138); TEXT = (232, 236, 245)
MUTED = (147, 160, 189); OK = (87, 217, 119); BAD = (255, 107, 107)

FD = "/usr/share/fonts/truetype/liberation"
def F(name, size): return ImageFont.truetype(f"{FD}/{name}", size)
H1 = F("LiberationSans-Bold.ttf", 64); H2 = F("LiberationSans-Bold.ttf", 46)
BODY = F("LiberationSans-Regular.ttf", 33); BODYB = F("LiberationSans-Bold.ttf", 33)
SMALL = F("LiberationSans-Regular.ttf", 27); MONO = F("LiberationMono-Regular.ttf", 27)
MONOS = F("LiberationMono-Regular.ttf", 23); BIG = F("LiberationSans-Bold.ttf", 120)

W, H = 1920, 1080
LOGO = Image.open(os.path.expanduser("~/workspace/okx-xlayer-tapeout/SUBMISSION/logo.png")).convert("RGBA")

def canvas():
    img = Image.new("RGB", (W, H), BG)
    return img, ImageDraw.Draw(img)

def panel(d, x, y, w, h, fill=PANEL):
    d.rounded_rectangle([x, y, x + w, y + h], radius=18, fill=fill, outline=LINE, width=2)

def badge(d, x, y, text):
    tw = d.textlength(text, font=SMALL)
    d.rounded_rectangle([x, y, x + tw + 36, y + 46], radius=23, fill=PANEL, outline=LINE, width=2)
    d.text((x + 18, y + 8), text, font=SMALL, fill=MUTED)
    return x + tw + 52

def kv(d, x, y, k, v, vcolor=TEXT, kfont=BODY, vfont=BODYB, kw=430):
    d.text((x, y), k, font=kfont, fill=MUTED)
    d.text((x + kw, y), v, font=vfont, fill=vcolor)
    return y + 52

FOOT = "Live eth_call reads · X Layer mainnet block 77,360,724 · 2026-12-01"

# ---------- S1: problem / title ----------
img, d = canvas()
img.paste(LOGO.resize((200, 200)), (90, 80), LOGO.resize((200, 200)))
d.text((320, 105), "TapeScope", font=H1, fill=TEXT)
d.text((322, 185), "The trust layer for TapeOut on X Layer", font=H2, fill=GOLD)
y = 330
for line in ["TapeOut lets anyone tape out digital circuits as on-chain assets.",
             "Hundreds of processors are already registered — but there is:",
             ""]:
    d.text((90, y), line, font=BODY, fill=TEXT); y += 50
for line in ["•  no neutral way to check what a processor or circuit really is",
             "•  no record of who has independently verified a circuit"]:
    d.text((120, y), line, font=BODYB, fill=GOLD2); y += 54
y += 26
d.text((90, y), "TapeScope fills that gap.", font=H2, fill=TEXT)
x = 90; y = 880
for b in ["Mainnet: read-only", "Registry: X Layer testnet", "No wallet needed"]:
    x = badge(d, x, y, b)
d.text((90, 1000), FOOT, font=SMALL, fill=MUTED)
img.save(f"{SLIDES}/s1.png")

# ---------- S2: live overview ----------
img, d = canvas()
d.text((90, 60), "Live ecosystem overview", font=H1, fill=TEXT)
d.text((90, 145), "Every value below is a live read from TapeOut's own contracts, pinned to one block.", font=BODY, fill=MUTED)
panel(d, 90, 230, 830, 560)
d.text((130, 260), "TAPOUT FACTORY", font=BODYB, fill=GOLD)
d.text((130, 320), "466", font=BIG, fill=GOLD2)
d.text((130, 450), "registered processors", font=BODY, fill=MUTED)
y = 540
y = kv(d, 130, y, "Sealed", "No — upgradeable", kw=300)
y = kv(d, 130, y, "Owner", "", kw=300)
d.text((130, y - 6), "0xb3d85b42a045c1a88d800cad0f55d2566a4d3138", font=MONOS, fill=TEXT)
y += 46
y = kv(d, 130, y, "Factory", "", kw=300)
d.text((130, y - 6), "0x1f09daefa827f02cbb40967cc91b259763760761", font=MONOS, fill=TEXT)
panel(d, 1000, 230, 830, 560)
d.text((1040, 260), "CIRCUIT MARKET", font=BODYB, fill=GOLD)
y = 340
y = kv(d, 1040, y, "Trading fee", "1%  (100 bps)", kw=340); y += 14
y = kv(d, 1040, y, "Next listing ID", "4", kw=340); y += 14
y = kv(d, 1040, y, "Sealed", "No — upgradeable", kw=340); y += 14
y = kv(d, 1040, y, "Market", "", kw=340)
d.text((1040, y - 6), "0xd89f358c48a7B632c9845af2a02A32eB90DD75DB", font=MONOS, fill=TEXT)
d.text((90, 1000), FOOT, font=SMALL, fill=MUTED)
img.save(f"{SLIDES}/s2.png")

# ---------- S3: processor browser ----------
img, d = canvas()
d.text((90, 60), "Every processor, resolved live", font=H1, fill=TEXT)
d.text((90, 145), "Each processor is its own contract, resolved from the factory by index.", font=BODY, fill=MUTED)
panel(d, 90, 230, 1740, 620)
rows = [
    ("#", "Name", "Circuits", "Transistors minted", "Mint price", "Tape-out fee"),
    ("0", "OnlyTestXLayer", "105", "100,000 / 100,000", "0", "0.0013 OKB"),
    ("1", "My4004", "99", "100,000 / 100,000", "0.00066", "0.0013 OKB"),
    ("2", "Xehemoth", "26", "183 / 100,000", "0.01", "0.0013 OKB"),
    ("465", "Chess Arena", "0", "4,130 / 100,000", "0", "0.0013 OKB"),
]
cols = [130, 300, 700, 920, 1330, 1560]
y = 262
for ri, row in enumerate(rows):
    for ci, cell in enumerate(row):
        fnt = BODYB if ri == 0 else BODY
        col = GOLD if ri == 0 else (GOLD2 if ci == 1 and ri > 0 else TEXT)
        d.text((cols[ci], y), cell, font=fnt, fill=col)
    y += 62
    if ri == 0:
        d.line([120, y - 14, 1800, y - 14], fill=LINE, width=2)
    y += 18
d.text((130, y + 6), "…all 466 processors, browsable in the app — with creator, contract and OKLink links in the detail view.", font=BODY, fill=MUTED)
d.text((90, 1000), FOOT, font=SMALL, fill=MUTED)
img.save(f"{SLIDES}/s3.png")

# ---------- S4: lookup + verify ----------
img, d = canvas()
d.text((90, 60), "Circuit lookup & address verification", font=H1, fill=TEXT)
panel(d, 90, 190, 1740, 380)
d.text((130, 220), "CIRCUIT LOOKUP  —  ownerOf, live", font=BODYB, fill=GOLD)
y = 300
y = kv(d, 130, y, "Processor", "#0 — OnlyTestXLayer", kw=300)
y = kv(d, 130, y, "Circuit ID", "1  (TapeOut circuit IDs are 1-based)", kw=300)
y = kv(d, 130, y, "Current holder", "", kw=300)
d.text((130, y - 6), "0x571d447f4f24688ec35ccf07f1d6993655f6af15", font=MONO, fill=TEXT)
panel(d, 90, 620, 1740, 300)
d.text((130, 650), "VERIFY AN ADDRESS  —  the factory's own isCPU registry", font=BODYB, fill=GOLD)
y = 730
d.text((130, y), "Circuit market contract", font=BODY, fill=MUTED)
d.text((130, y + 50), "0xd89f358c48a7B632c9845af2a02A32eB90DD75DB", font=MONO, fill=TEXT)
d.rounded_rectangle([1180, 726, 1790, 800], radius=14, fill=PANEL2, outline=BAD, width=2)
d.text((1210, 744), "×  Not a TapeOut processor", font=BODYB, fill=BAD)
d.text((130, 850), "The anti-scam check: look-alike contracts fail it instantly.", font=BODY, fill=MUTED)
d.text((90, 1000), FOOT, font=SMALL, fill=MUTED)
img.save(f"{SLIDES}/s4.png")

# ---------- S5a: registry ----------
img, d = canvas()
d.text((90, 60), "Attestations: trust, anchored on-chain", font=H1, fill=TEXT)
d.text((90, 145), "Facts are half the problem — trust is the other half.", font=BODY, fill=MUTED)
panel(d, 90, 230, 1740, 560)
d.text((130, 260), "TAPESCOPE REGISTRY  —  our contract, X Layer testnet (chain 1952)", font=BODYB, fill=GOLD)
y = 340
y = kv(d, 130, y, "Address", "", kw=300)
d.text((130, y - 6), "0x56e38555babf525eb1a65b9ffb4f8589d1d13335", font=MONO, fill=TEXT); y += 46
y = kv(d, 130, y, "Attestations", "1 recorded", kw=300)
y = kv(d, 130, y, "Contract tests", "10 / 10 Foundry tests passing", kw=300)
y = kv(d, 130, y, "Admin / owner", "None — permissionless claim log", kw=300)
y = kv(d, 130, y, "Revocation", "Only by the attestation's author", kw=300)
d.text((130, y + 20), "Anyone who re-checks a circuit's data anchors a signed, timestamped verdict.", font=BODY, fill=MUTED)
d.text((90, 1000), "Registry state read live from X Layer testnet · 2026-12-01", font=SMALL, fill=MUTED)
img.save(f"{SLIDES}/s5a.png")

# ---------- S5b: attestation #0 ----------
img, d = canvas()
d.text((90, 60), "Attestation #0 — already on-chain", font=H1, fill=TEXT)
panel(d, 90, 190, 1740, 700)
d.text((130, 220), "FIRST RECORDED ATTESTATION", font=BODYB, fill=GOLD)
y = 300
y = kv(d, 130, y, "Processor", "0x839bdD6f…1B98574e  (#0 OnlyTestXLayer)", kw=300)
y = kv(d, 130, y, "Circuit ID", "1", kw=300)
y = kv(d, 130, y, "Verdict", "Verified", vcolor=OK, kw=300)
y = kv(d, 130, y, "Data hash", "0x7f84b321…529cbf811  (keccak256 of verified data)", kw=300)
y = kv(d, 130, y, "Attester", "0x30BB58e9…18b9Eb80", kw=300)
y = kv(d, 130, y, "Transaction", "", kw=300)
d.text((130, y - 6), "0xaff0855ef9b971ec7230e8f79c9f50161d1f58452e143bb4e67ce577145ad1dd", font=MONOS, fill=TEXT)
y += 40
d.text((130, y + 16), "Read back from the registry and verified field-by-field.", font=BODY, fill=MUTED)
d.text((90, 1000), "X Layer testnet (1952) · TapeScopeRegistry", font=SMALL, fill=MUTED)
img.save(f"{SLIDES}/s5b.png")

# ---------- S6: close ----------
img, d = canvas()
lg = LOGO.resize((280, 280))
img.paste(lg, (W // 2 - 140, 130), lg)
d.text((W // 2, 450), "Verify before you trust.", font=H1, fill=TEXT, anchor="ma")
d.text((W // 2, 545), "Explore every TapeOut circuit — and let verification itself", font=BODY, fill=MUTED, anchor="ma")
d.text((W // 2, 595), "become on-chain reputation.", font=BODY, fill=MUTED, anchor="ma")
y = 720
for label, val in [("Live app", "rujekk.github.io/tapescope"),
                   ("Source", "github.com/Rujekk/tapescope"),
                   ("Built solo for", "OKX X Layer — TapeOut Accelerate")]:
    tw = d.textlength(label + "   ", font=BODYB) + d.textlength(val, font=BODY)
    x = W // 2 - tw // 2
    d.text((x, y), label + "   ", font=BODYB, fill=GOLD)
    d.text((x + d.textlength(label + "   ", font=BODYB), y), val, font=BODY, fill=TEXT)
    y += 58
img.save(f"{SLIDES}/s6.png")
print("slides done:", sorted(os.listdir(SLIDES)))

# ---------- assembly ----------
def assemble():
    import json
    vo = {}
    for i in range(1, 7):
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                              "-of", "json", f"{BASE}/vo/s{i}.mp3"], capture_output=True, text=True).stdout
        vo[i] = float(json.loads(out)["format"]["duration"])
    nominal = {1: 20, 2: 30, 3: 35, 4: 30, 5: 35, 6: 15}
    TARGET = 165.0
    slack_total = TARGET - sum(vo[i] + 1.3 for i in vo)
    dur = {i: vo[i] + 1.3 + slack_total * nominal[i] / sum(nominal.values()) for i in vo}
    clips = [("s1", dur[1]), ("s2", dur[2]), ("s3", dur[3]), ("s4", dur[4]),
             ("s5a", dur[5] / 2), ("s5b", dur[5] / 2), ("s6", dur[6])]
    tmp = os.path.join(BASE, "tmp"); os.makedirs(tmp, exist_ok=True)
    vlist = []
    for idx, (name, dd) in enumerate(clips):
        n = round(dd * 30)
        zexpr = f"1+0.05*on/{n}" if idx % 2 == 0 else f"1.05-0.05*on/{n}"
        out = f"{tmp}/{name}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", f"{SLIDES}/{name}.png",
                        "-filter_complex", f"scale=2560:1440,zoompan=z='{zexpr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps=30,format=yuv420p",
                        "-t", str(dd), "-c:v", "libx264", "-crf", "19", "-preset", "medium", out], check=True)
        vlist.append(out)
    alist = []
    for i in range(1, 7):
        out = f"{tmp}/a{i}.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{BASE}/vo/s{i}.mp3",
                        "-af", f"apad,atrim=0:{dur[i]:.3f}", "-ar", "48000", out], check=True)
        alist.append(out)
    with open(f"{tmp}/v.txt", "w") as f:
        f.write("\n".join(f"file '{p}'" for p in vlist))
    with open(f"{tmp}/a.txt", "w") as f:
        f.write("\n".join(f"file '{p}'" for p in alist))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/v.txt",
                    "-c", "copy", f"{tmp}/video.mp4"], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/a.txt",
                    "-c", "copy", f"{tmp}/audio.wav"], check=True)
    total = sum(d for _, d in clips)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{tmp}/video.mp4", "-i", f"{tmp}/audio.wav",
                    "-filter:v", f"fade=t=in:st=0:d=0.5,fade=t=out:st={total - 0.9:.2f}:d=0.9",
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "19", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{total:.2f}",
                    f"{BASE}/tapescope-demo.mp4"], check=True)
    print("segment durations:", {k: round(v, 2) for k, v in dur.items()}, "total:", round(total, 2))

assemble()
