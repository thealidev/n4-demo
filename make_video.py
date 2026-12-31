#!/usr/bin/env python3
"""Color-coded lyrics video (demo.mp4) for NEXIS-4 Zero-Day Resonance.

Reads lyrics.txt (escaped brackets, merged phrase blocks), splits into lyric
lines, assigns a colour per idol from the [Section: Singer] headers, and
renders 1080p ASS subtitles over the ACE-Step track.
"""
import subprocess, os, re

REPO = "/home/admin/.openclaw/workspace/n4-demo"
FFMPEG = "/home/admin/.local/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2"
TOTAL = 215.0

# ---- 1. read + normalise text -------------------------------------------
raw = open(os.path.join(REPO, "lyrics.txt"), encoding="utf-8").read()
raw = raw.replace("\\[", "[").replace("\\]", "]")
raw = raw.replace("\u2019", "'").replace("\u2018", "'")

blocks = [b.strip() for b in raw.split("\n") if b.strip()]

# ---- 2. expand merged phrases into lyric lines --------------------------
# Split before a capitalised word that follows a lowercase letter / comma /
# question mark (e.g. "the night No silver" -> "the night" + "No silver").
SPLIT_RE = re.compile(r"(?<=[a-z,?!])\s+(?=[A-Z])")

def split_phrase(text):
    parts = SPLIT_RE.split(text)
    return [p.strip() for p in parts if p.strip()]

lines = []   # (kind, speaker, text)  kind: header | lyric
cur = "All"
hdr_re = re.compile(r"^\[(.*?)\]$")

for block in blocks:
    m = hdr_re.match(block)
    if m:
        inner = m.group(1)
        if ":" in inner:
            cur = inner.split(":")[-1].split(",")[0].strip() or cur
        speaker = cur
        lines.append(("header", speaker, block))
    else:
        for part in split_phrase(block):
            lines.append(("lyric", cur, part))

print(f"{len(lines)} display lines:")
for k, s, t in lines[:10]:
    print(f"  [{k}/{s}] {t}")

# ---- 3. ASS file --------------------------------------------------------
ASS_COLOR = {
    "Vexa":  "&H006B6BFF",  # coral red
    "Lumen": "&H00C4CD4E",  # teal
    "Sola":  "&H006DE6FF",  # yellow
    "Kaiya": "&H00E55D9B",  # purple
    "All":   "&H00FFFFFF",  # white
}

header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Section,DejaVu Sans,40,&H00AAAAAA,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,2,1,2,80,80,70,1
Style: Kaiya,DejaVu Sans,54,&H00E55D9B,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,1,2,80,80,70,1
Style: Lumen,DejaVu Sans,54,&H00C4CD4E,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,1,2,80,80,70,1
Style: Sola,DejaVu Sans,54,&H006DE6FF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,1,2,80,80,70,1
Style: Vexa,DejaVu Sans,54,&H006B6BFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,1,2,80,80,70,1
Style: All,DejaVu Sans,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,1,2,80,80,70,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def ass_time(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

step = TOTAL / len(lines)
events = []
for i, (kind, speaker, text) in enumerate(lines):
    start = i * step
    end = (i + 1) * step - 0.10
    style = "Section" if kind == "header" else (
        speaker if speaker in ("Kaiya", "Lumen", "Sola", "Vexa") else "All"
    )
    safe = text.replace("{", "(").replace("}", ")")
    events.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},{style},,0,0,0,,{safe}")

ass_path = os.path.join(REPO, "lyrics.ass")
with open(ass_path, "w", encoding="utf-8") as f:
    f.write(header + "\n".join(events) + "\n")
print(f"wrote {ass_path} ({len(events)} events)")

# ---- 4. encode ----------------------------------------------------------
output = os.path.join(REPO, "demo.mp4")
cmd = [
    FFMPEG, "-y",
    "-f", "lavfi", "-i", f"color=c=0x0D0D1A:s=1920x1080:r=25:d={TOTAL}",
    "-i", os.path.join(REPO, "music.mp3"),
    "-vf", f"subtitles={ass_path}",
    "-map", "0:v", "-map", "1:a",
    "-c:v", "libx264", "-preset", "fast", "-crf", "23",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "128k",
    "-shortest",
    output,
]
print("encoding 1080p...")
r = subprocess.run(cmd, capture_output=True, text=True)
print("rc:", r.returncode)
if r.returncode != 0:
    print(r.stderr[-1200:])
else:
    print(f"OK: {output} ({os.path.getsize(output)/1e6:.1f} MB)")
