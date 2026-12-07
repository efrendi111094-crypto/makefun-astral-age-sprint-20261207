"""Astral Age Sprint — make.fun entry program.

The video (video.mp4, made by build_video.py in this repository) is the
entry's real artifact; the judge only ever sees its 8-still sheet. This
program hands that sheet in: it copies keyframes.jpg (built from video.mp4
with the exact ffmpeg commands in the competition rules) to the output
directory as entry.png and prints its path.

Standard library only. No network, no API keys, deterministic.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "keyframes.jpg")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, out)
    print(out)


if __name__ == "__main__":
    main()
