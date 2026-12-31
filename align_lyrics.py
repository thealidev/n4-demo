#!/usr/bin/env python3
"""Align the sung ZERO-DAY RESONANCE lyrics to whisper word timestamps,
produce lyrics.ass, and encode demo.mp4 (1080p) with correct sync."""
import json, re, os, subprocess, difflib

REPO = "/home/admin/.openclaw/workspace/n4-demo"
FFMPEG = "/home/admin/.local/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2"
MD = "/home/admin/.openclaw/workspace/ZERO_DAY_RESONANCE_LYRICS.md"

# ---------- parse lyrics md ----------
text = open(MD, encoding="utf-8").read()
lines = text.split("\n")

def norm_tokens(s):
    return re.findall(r"[a-z0-9']+", s.lower().replace("—", " "))

lyric_lines = []   # dicts: text, singer, tokens
cur_singer = "All"
header_re = re.compile(r"^\[(.+?)\]\s*[—-]")
singer_re = re.compile(r"^\((.+?)\)\s*$")

for ln in lines:
    s = ln.strip()
    if not s or s.startswith("#") or s.startswith("**"):
        continue
    if s.startswith("---"):
        continue
    m = header_re.match(s)
    if m:
        h = m.group(1)  # e.g. "Intro: Kaiya, Lumen"
        # header may name the singer(s) after the colon
        if ":" in h:
            who = h.split(":")[-1].strip()
            if "all" in who.lower():
                cur_singer = "All"
            else:
                cur_singer = who.split(",")[0].strip()
        else:
            cur_singer = "All"
        toks = norm_tokens(s)
        if toks:
            lyric_lines.append({"type": "header", "text": s.replace("—", "-"), "singer": None, "tokens": toks})
        continue
    sm = singer_re.match(s)
    if sm:
        cur_singer = sm.group(1).strip()
        continue
    # skip timestamp line of the form "0:00-0:12" alone
    if re.match(r"^\[?\d", s):
        continue
    toks = norm_tokens(s)
    if toks:
        lyric_lines.append({"type": "lyric", "text": s, "singer": cur_singer, "tokens": toks})

print(f"parsed {len(lyric_lines)} lyric lines")

# ---------- gather ASR words (merge two passes) ----------
asr_words = []
for fpath in ("/tmp/asr.json", "/tmp/asr_full.json"):
    if not os.path.exists(fpath):
        continue
    for seg in json.load(open(fpath)):
        for w in seg.get("words", []):
            raw = w["w"].strip()
            for t in norm_tokens(raw):
                asr_words.append({"t": t, "s": w["s"], "e": w["e"]})

# sort & dedupe overlapping (same text within 0.4s)
asr_words.sort(key=lambda x: (x["s"], x["e"]))
ded = []
for w in asr_words:
    if ded and w["t"] == ded[-1]["t"] and abs(w["s"] - ded[-1]["s"]) < 0.4:
        continue
    ded.append(w)
asr_words = ded
print(f"asr words: {len(asr_words)}")

# ---------- flatten lyric tokens for alignment ----------
flat = []
for li, ll in enumerate(lyric_lines):
    for ti, tok in enumerate(ll["tokens"]):
        flat.append((li, ti, tok))

lyr_tokens = [f[2] for f in flat]
asr_tokens = [w["t"] for w in asr_words]

sm = difflib.SequenceMatcher(None, lyr_tokens, asr_tokens, autojunk=False)
matches = sm.get_matching_blocks()
print(f"matching blocks: {len(matches)}")

# map lyric line -> list of matched asr times
line_times = {i: [] for i in range(len(lyric_lines))}
for (i, j, n) in matches:
    for k in range(n):
        li, ti, tok = flat[i + k]
        if li >= len(lyric_lines):
            continue
        aw = asr_words[j + k]
        line_times[li].append((aw["s"], aw["e"]))

# set each line's start/end
for i, ll in enumerate(lyric_lines):
    times = line_times[i]
    if times:
        ll["start"] = min(t[0] for t in times)
        ll["end"] = max(t[1] for t in times)
    else:
        ll["start"] = None
        ll["end"] = None

# interpolate missing (headers / unmatched lines)
known = [(i, ll["start"]) for i, ll in enumerate(lyric_lines) if ll["start"] is not None]
for i, ll in enumerate(lyric_lines):
    if ll["start"] is not None:
        continue
    prev = None; nxt = None
    for j, st in known:
        if j < i: prev = (j, st)
        elif j > i and nxt is None: nxt = (j, st)
    if prev and nxt:
        f = (i - prev[0]) / (nxt[0] - prev[0])
        ll["start"] = prev[1] + f * (nxt[1] - prev[1])
    elif nxt:
        ll["start"] = max(0, nxt[1] - 1)
    elif prev:
        ll["start"] = prev[1] + 1
    else:
        ll["start"] = 0

# ensure monotonic start times
last = 0
for ll in lyric_lines:
    if ll["start"] < last - 0.01:
        ll["start"] = last
    last = ll["start"]
print("timings (first 20):")
for ll in lyric_lines[:20]:
    print(f"  {ll['start']:6.2f} {ll['text'][:60]}")

# ---------- build ASS ----------
ASS_COLOR = {"Kaiya": "&H00E55D9B", "Lumen": "&H00C4CD4E", "Sola": "&H006DE6FF",
             "Vexa": "&H006B6BFF", "All": "&H00FFFFFF"}

def speaker_style(singer):
    if not singer: return "All"
    s = singer.split(",")[0].strip()
    return s if s in ASS_COLOR else "All"

header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Section,DejaVu Sans,38,&H00AAAAAA,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,2,1,2,80,80,70,1
Style: Kaiya,DejaVu Sans,54,&H00E55D9B,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,1,2,80,80,70,1
Style: Lumen,DejaVu Sans,54,&H00C4CD4E,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,1,2,80,80,70,1
Style: Sola,DejaVu Sans,54,&H006DE6FF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,1,2,80,80,70,1
Style: Vexa,DejaVu Sans,54,&H006B6BFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,1,2,80,80,70,1
Style: All,DejaVu Sans,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,1,2,80,80,70,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def ass_time(t):
    t = max(t, 0)
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

# event end = next line start (or +3s for last)
events = []
n = len(lyric_lines)
for i, ll in enumerate(lyric_lines):
    start = ll["start"]
    if i + 1 < n:
        end = max(start + 0.5, lyric_lines[i + 1]["start"] - 0.05)
    else:
        end = start + 3.0
    style = "Section" if ll["type"] == "header" else speaker_style(ll["singer"])
    txt = ll["text"].replace("{", "(").replace("}", ")")
    events.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},{style},,0,0,0,,{txt}")

ass_path = os.path.join(REPO, "lyrics.ass")
open(ass_path, "w", encoding="utf-8").write(header + "\n".join(events) + "\n")
print("ass written", ass_path, len(events), "events")

# ---------- encode ----------
out = os.path.join(REPO, "demo.mp4")
dur = 215.0
cmd = [FFMPEG, "-y", "-f", "lavfi", "-i", f"color=c=0x0D0D1A:s=1920x1080:r=25:d={dur}",
       "-i", os.path.join(REPO, "music.mp3"),
       "-vf", f"subtitles={ass_path}", "-map", "0:v", "-map", "1:a",
       "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "128k", "-shortest", out]
r = subprocess.run(cmd, capture_output=True, text=True)
print("rc", r.returncode)
if r.returncode != 0:
    print(r.stderr[-1200:])
else:
    print("OK", os.path.getsize(out)/1e6, "MB")
