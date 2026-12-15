# Mara Voss — Same Face, Every Scene

[![make.fun bounty](https://make.fun/badge/u-jackxyz72-one-formula-same-face-a-reusable-ai-image-78448631.svg)](https://make.fun/bounty/u-jackxyz72-one-formula-same-face-a-reusable-ai-image-78448631)
[![rank](https://make.fun/badge/u-jackxyz72-one-formula-same-face-a-reusable-ai-image-78448631/wantakimax6/one-formula-same-face/rank.svg)](https://make.fun/bounty/u-jackxyz72-one-formula-same-face-a-reusable-ai-image-78448631)
[![reward](https://make.fun/badge/u-jackxyz72-one-formula-same-face-a-reusable-ai-image-78448631/wantakimax6/one-formula-same-face/reward.svg)](https://make.fun/bounty/u-jackxyz72-one-formula-same-face-a-reusable-ai-image-78448631)

An entry for the make.fun bounty
[One Formula, Same Face: A Reusable AI Image Recipe](https://make.fun/bounty/u-jackxyz72-one-formula-same-face-a-reusable-ai-image-78448631):
one reusable image formula that locks a face, a style and a light
across a set of images.

The recipe pins Mara Voss by checkable anchors — mole on the left
cheek, scar through the right brow, wide-set hazel eyes, narrow jaw,
jaw-length black bob — then pins the look around her: photoreal
editorial, teal/amber palette, 35mm grain, a soft 3200K key 45°
left and an amber rim right. The template exposes only scene, pose,
wardrobe and camera as slots (each with a default), carries her
through three scenes — a Lisbon tram stop, a dawn fish market, a
night train — and ends with a pass/fail checklist: any drift in
face, light direction or palette means reject, regenerate, and
edit only `{scene}`.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/tmp/one-formula-output python3 main.py
cat /tmp/one-formula-output/entry.txt
```

`main.py` validates the formula against the competition gate
(UTF-8 text, 1–1000 characters including the trailing newline)
before writing `entry.txt` to `MAKEFUN_OUTPUT_DIR`, or to
`/output/entry.txt` when that variable is not set. Validation
also enforces the recipe's own invariants: five labelled lines
in order, each editable slot (`{scene}`, `{pose=…}`,
`{wardrobe=…}`, `{camera=…}`) exactly once in the template,
balanced brackets, the negative prompt and fixed-seed rule
present, and no control or invisible characters. It never
writes inside the repository.

## License

MIT — see [LICENSE](LICENSE).
