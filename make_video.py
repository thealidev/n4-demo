#!/usr/bin/env python3
"""Generate a color-coded lyrics video (demo.mp4) for NEXIS-4 Zero-Day Resonance."""
import subprocess, os, re

COLORS = {
    "Vexa": "0xFF6B6B",    # coral red  (BGR: none, use ASS hex)
    "Lumen": "0x4ECDC4",   # teal
    "Sola": "0xFFE66D",    # yellow
    "Kaiya": "0x9B5DE5",   # purple
    "All": "0xFFFFFF",     # white
    "Section": "0xCCCCCC", # light gray
}

REPO = "/home/admin/.openclaw/workspace/n4-demo"
FFMPEG = "/home/admin/.local/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2"

with open(os.path.join(REPO, "lyrics.txt"), encoding="utf-8") as f:
    lyrics_text = f.read()

lines = [l.strip() for l in lyrics_text.strip().split("\n") if l.strip()]
print(f"Parsed {len(lines)} lines")

total_duration = 215.0
base_time = total_duration / len(lines)

# ---- speaker tracking ----
# Walk through lines; section headers like [Verse 1: Kaiya] set the current singer.
current_speaker = "All"

def parse_header(line):
    """Return (is_header, speaker or None)."""
    if line.startswith("[") and "]" in line:
        inner = line[1:line.index("]")].strip()
        if ":" in inner:
            singer = inner.split(":")[-1].strip()
            # normalize: "Vexa, Lumen" -> first name; "All" -> All
            first = singer.split(",")[0].strip()
            return True, first
        return True, current_speaker  # header w/o singer info, keep current
    return False, None

def speaker_for(line):
    global current_speaker
    is_header, spk = parse_header(line)
    if is_header:
        current_speaker = spk if spk else "All"
        return "Section", True
    return current_speaker, False

# ---- build ASS subtitle file (proper color-coded karaoke style) ----
def rgb_to_ass_bgr(hex_color):
    # ffmpeg ASS color format: &HAABBGGRR (alpha last pair ignored here)
    hex_color = hex_color.lstrip("#") if hex_color.startswith("#") else hex_color.lstrip("0x")
    r = hex_color[0:2]; g = hex_color[2:4]; b = hex_color[4:6]
    return f"&H00{b}{g}{r}".upper()

def hex_to_ass(hex_str):
    # input like "0xFF6B6B" or "#FF6B6B"
    h = hex_str.lstrip("0x").lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H00{b}{g}{r}".upper()

ASS_COLORS = {k: hex_to_ass(v) for k, v in COLORS.items()}

ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Section,DejaVu Sans,46,&H00CCCCCC,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,2,1,2,80,80,60,1
Style: Kaiya,DejaVu Sans,52,&H00E55D9B,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,2,1,2,80,80,60,1
Style: Lumen,DejaVu Sans,52,&H00C4CD4E,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,2,1,2,80,80,60,1
Style: Sola,DejaVu Sans,52,&H006DE6FF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,2,1,2,80,80,60,1
Style: Vexa,DejaVu Sans,52,&H006B6BFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,2,1,2,80,80,60,1
Style: All,DejaVu Sans,52,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,2,1,2,80,80,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def sec_to_ass(t):
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

events = []
for i, line in enumerate(lines):
    speaker, is_header = speaker_for(line)
    style = "Section" if is_header else (speaker if speaker in ("Kaiya","Lumen","Sola","Vexa","All") else "All")
    start = i * base_time
    end = start + base_time - 0.15  # small gap between lines
    text = line.replace("\n", "\\N")
    events.append(f"Dialogue: 0,{sec_to_ass(start)},{sec_to_ass(end)},{style},,0,0,0,,{text}")

ass_path = "/tmp/lyrics.ass"
with open(ass_path, "w", encoding="utf-8") as f:
    f.write(ass_header + "\n".join(events) + "\n")
print(f"ASS file: {ass_path} ({len(events)} events)")

# ---- generate video ----
output = os.path.join(REPO, "demo.mp4")
cmd = [
    FFMPEG, "-y",
    "-f", "lavfi", "-i", f"color=c=0x0D0D1A:s=1920x1080:r=25:d={total_duration}",
    "-i", os.path.join(REPO, "music.mp3"),
    "-vf", f"subtitles={ass_path}",
    "-map", "0:v", "-map", "1:a",
    "-c:v", "libx264", "-preset", "fast", "-crf", "23",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "128k",
    "-shortest",
    output,
]
print("Encoding 1080p video...")
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode != 0:
    print("FFMPEG FAILED:")
    print(r.stderr[-1500:])
else:
    print(f"OK: {output} ({os.path.getsize(output)/1e6:.1f} MB)")
