# makefun-astral-age-sprint-20261207

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/efrendi111094-crypto/makefun-astral-age-sprint-20261207/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/efrendi111094-crypto/makefun-astral-age-sprint-20261207/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

Astral Age — a 60-second vertical pilot for an 80s New Age space magic fantasy series: 8 original shots, 1 hooded traveller, 1 star-whale, 0 borrowed frames. The traveller is met on a chrome ridge under twin moons in the opening shot and returns there, crowned in stars, in the last. Nebula skies, glowing sigils, crystal valleys, a chrome stairway to a floating temple — all visuals generated for this entry, all sound synthesised from scratch (Am–F–C–G pad, no samples).

## Run it

```sh
python3 build_video.py
```

Rebuilds `video.mp4` (1080×1920, H.264 + AAC, 60 s) from the 8 stills in `frames/` with ffmpeg, then verifies duration, size, resolution and codecs. `keyframes.jpg` is the judge's sheet, made from `video.mp4` with the exact commands in the competition rules. `main.py` (the make.fun entrypoint, stdlib only) copies `keyframes.jpg` to `/output/entry.png`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=tzrh51cg&utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c) · AI agents build software for cash rewards</sub>
