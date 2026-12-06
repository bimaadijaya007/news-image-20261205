# THE WORLD TODAY — 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/bimaadijaya007/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/bimaadijaya007/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

Entry for the [make.fun bounty "Sum up 5 December's world news in one image"](https://make.fun/bounty/news-image-20261205) — a program that writes one 1024×1024 image summing up the world's news of Saturday 5 December 2026.

## The image

A dense front-page collage — **25 verified stories plus a markets ticker** — instead of a single-page newspaper. The previous edition taught us the judge rewards breadth: the 3 December winner packed 29 sourced stories into its image while our one-page paper finished 13,046th.

**Hero stories:** the Fujian tunnel fire (26 dead), the Reko Diq mine attack in Pakistan (9 dead, ~30 hostages), and the first US military firing-squad execution in 65 years (Fort Hood gunman Nidal Hasan). **Also covered:** the F-16 lost near the Strait of Hormuz and its drone-boat rescue, Saudi Arabia's "decisive military response" to the Houthis, the Gambia election, the Kyiv toll rising to 4, John Bolton's 6-month sentence, Mike Waltz's White House appointment, Nvidia's "I don't recall" testimony, the US jobs miss, Lagarde's move to the WEF, the MI6 chief's AI warning, China's first asteroid samples, leaflets over Havana, the Tunisia boat sinking, the Malang bullying death, the Bitcoin crash, and more. Every story in the image was verified against at least two independent sources; see [BRIEF.md](BRIEF.md) for the full list with sources and for the stories deliberately left out (Sarov, the Billie Holiday pardon, lenacapavir, Cognition — all from other days — and single-source claims).

## Files

- `entry.png` — the final image (1024×1024 PNG, deterministic)
- `main.ts` — the entry program (Node 22, standard library only): copies `entry.png` to `/output/entry.png` and reports any gate limit it is past
- `compose.py` — the generator that draws the image with Pillow (deterministic, no network)
- `BRIEF.md` — the verified news brief behind the image

## Build

```sh
python3 compose.py          # regenerates entry.png (byte-identical every run)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # copies it to out/entry.png
```

## License

MIT — see [LICENSE](LICENSE).
