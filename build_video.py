#!/usr/bin/env python3
"""Astral Age — build the 60-second vertical pilot video.

Reads the 8 AI-generated stills in frames/ (original art made for this
entry), animates each with a slow Ken Burns move, crossfades between the
shots, lays an original synthesised pad score underneath, and writes
video.mp4 (1080x1920, H.264 + AAC, 60 s).

Story arc (the hooded traveller is met in shot 1 and returns in shot 8):
  1  opening   — traveller on the chrome ridge, twin moons, nebula
  2  valley    — walk through the glowing crystal valley
  3  touch     — hand wakes a crystal, the sigil ignites
  4  spell     — the staff casts a spiral galaxy
  5  whale     — a celestial star-whale crosses the sky
  6  ascent    — the chrome stairway to the floating temple
  7  revelation— the star map aligns into a crown
  8  return    — traveller crowned, same ridge as shot 1, title card

Run:  python3 build_video.py
Needs: ffmpeg + ffprobe on PATH. No network, no API keys.
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames")
OUT = os.path.join(HERE, "video.mp4")

W, H = 1080, 1920
FPS = 30
SHOT = 7.9375          # seconds per shot; 8 shots, 0.5 s xfades -> 60.0 s
XFADE = 0.5
N = 8
DURATION = N * SHOT - (N - 1) * XFADE   # exactly 60.0

# (file stem, motion) — motion alternates so no two neighbours move alike.
SHOTS = [
    ("shot1-opening-traveller", "in"),
    ("shot2-crystal-valley", "right"),
    ("shot3-crystal-touch", "out"),
    ("shot4-spell-cast", "left"),
    ("shot5-star-whale", "in"),
    ("shot6-chrome-stairway", "up"),
    ("shot7-star-map", "out"),
    ("shot8-crowned-return", "in"),
]

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def shot_filter(idx, stem, motion):
    """One still -> one SHOT-second clip with a slow Ken Burns move."""
    frames = int(SHOT * FPS)
    if motion == "in":
        zoom = f"min(zoom+0.00045,{1.12:.2f})"
        x = "iw/2-(iw/zoom/2)"
        y = "ih/2-(ih/zoom/2)"
    elif motion == "out":
        zoom = f"max(1.12-0.00045*on,1.0)"
        x = "iw/2-(iw/zoom/2)"
        y = "ih/2-(ih/zoom/2)"
    elif motion == "right":
        zoom = "1.08"
        x = f"(iw-iw/zoom)*on/{frames}"
        y = "ih/2-(ih/zoom/2)"
    elif motion == "left":
        zoom = "1.08"
        x = f"(iw-iw/zoom)*(1-on/{frames})"
        y = "ih/2-(ih/zoom/2)"
    else:  # up — slow vertical drift
        zoom = "1.08"
        x = "iw/2-(iw/zoom/2)"
        y = f"(ih-ih/zoom)*(1-on/{frames})"
    path = os.path.join(FRAMES, stem)
    return (
        f"[{idx}:v]scale={W}:{H},"
        f"zoompan=z='{zoom}':x='{x}':y='{y}':d={frames}:s={W}x{H}:fps={FPS},"
        f"format=yuv420p,settb=AVTB[v{idx}]"
    )


def audio_filter():
    """Original synth-pad score, 60 s, four 15 s chords (Am F C G).

    Three detuned sines per chord root stack + a slow shimmer sine on top
    and a soft filtered-noise bed, all faded in and out. Everything is
    synthesised here by ffmpeg — no samples, no borrowed music.
    """
    chords = [
        (110.00, 130.81, 164.81),   # A minor
        (87.31, 110.00, 130.81),    # F major
        (130.81, 164.81, 196.00),   # C major
        (98.00, 123.47, 146.83),    # G major
    ]
    parts = []
    for i, (a, b, c) in enumerate(chords):
        lo, hi = i * 15, (i + 1) * 15
        gate = f"between(t,{lo},{hi})"
        for f, amp in ((a, 0.16), (b, 0.13), (c, 0.11)):
            parts.append(
                f"{amp}*sin(2*PI*{f:.2f}*t)"
                f"*(0.75+0.25*sin(2*PI*0.11*t+{i}))"
                f"*{gate}"
            )
    # high shimmer, one octave-ish sparkle that breathes slowly
    parts.append("0.05*sin(2*PI*880*t)*(0.5+0.5*sin(2*PI*0.05*t))")
    expr = "+".join(parts)
    return (
        f"aevalsrc='{expr}':s=48000:d={DURATION}[pad];"
        f"anoisesrc=d={DURATION}:c=pink:r=48000:a=0.012,"
        f"lowpass=f=900[bed];[pad][bed]amix=inputs=2:normalize=0,"
        f"afade=t=in:st=0:d=2,afade=t=out:st={DURATION - 3}:d=3,"
        f"volume=0.9[aout]"
    )


def build():
    for stem, _ in SHOTS:
        cands = [f for f in os.listdir(FRAMES)
                 if stem in f and f.endswith(".webp")]
        assert len(cands) == 1, (stem, cands)

    cmd = ["ffmpeg", "-v", "error", "-y"]
    for stem, _ in SHOTS:
        src = [f for f in os.listdir(FRAMES)
               if stem in f and f.endswith(".webp")][0]
        # single still in; zoompan expands it to SHOT seconds of frames
        cmd += ["-i", os.path.join(FRAMES, src)]

    fc = []
    for i, (stem, motion) in enumerate(SHOTS):
        fc.append(shot_filter(i, stem, motion))
    # chain the 7 crossfades
    prev = "v0"
    for i in range(1, N):
        # transition i starts XFADE before the accumulated stream ends:
        # offset = i * (SHOT - XFADE), so the total stays 60.0 s
        off = i * (SHOT - XFADE)
        out = f"x{i}" if i < N - 1 else "vx"
        fc.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XFADE}:offset={off:.4f}[{out}]")
        prev = out
    # title card over the last 5 seconds of the final shot
    fc.append(
        "[vx]drawtext=fontfile=" + FONT + ":text='ASTRAL AGE':"
        "fontsize=96:fontcolor=white:borderw=3:bordercolor=black:"
        "x=(w-text_w)/2:y=h*0.78:enable='between(t,55,60)',"
        "drawtext=fontfile=" + FONT + ":text='A ONE-MINUTE PILOT':"
        "fontsize=34:fontcolor=0xffe9a8:borderw=2:bordercolor=black:"
        "x=(w-text_w)/2:y=h*0.78+120:enable='between(t,55,60)'[vout]"
    )
    fc.append(audio_filter())
    cmd += ["-filter_complex", ";".join(fc),
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart", "-t", str(DURATION), OUT]
    print("rendering video.mp4 ...")
    subprocess.run(cmd, check=True)
    print("wrote", OUT)


def verify():
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_type,codec_name,width,height",
         "-of", "default=noprint_wrappers=1", OUT],
        capture_output=True, text=True, check=True).stdout
    print(probe)
    dur = float([l.split("=")[1] for l in probe.splitlines()
                 if l.startswith("duration=")][0])
    size = int([l.split("=")[1] for l in probe.splitlines()
                if l.startswith("size=")][0])
    assert 30 <= dur <= 90, f"duration {dur} out of range"
    assert size <= 100 * 1024 * 1024, f"file too big: {size}"
    assert "codec_name=h264" in probe and "codec_name=aac" in probe
    assert "width=1080" in probe and "height=1920" in probe
    print(f"OK: {dur:.2f}s, {size/1e6:.1f} MB, 1080x1920, h264+aac")


if __name__ == "__main__":
    build()
    verify()
