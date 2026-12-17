# World's Worst Alarm Clock: Wake the Cat

[![Make.fun bounty](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![Rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/Unicatsolana/worst-alarm-clock-9ad66ac3-e1/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![Reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/Unicatsolana/worst-alarm-clock-9ad66ac3-e1/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

Entry for the Make.fun bounty
`u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3`.

`main.py` draws one caption-free cartoon PNG: a frantic red alarm clock
ringing both bells, clashing a cymbal and shouting through a megaphone,
while a huge orange cat in fluffy earmuffs sleeps through all of it and
shoves the clock away with one paw.

Pure Python standard library (no imaging packages). The scene is rendered
at twice size into a pixel buffer, box-downsampled for anti-aliasing, and
encoded as PNG with `zlib`.

Run it:

```sh
python3 main.py            # writes /output/entry.png
python3 main.py <dir>      # writes <dir>/entry.png
```

Output: 1024x1024 PNG, well under 1 MiB, deterministic.
