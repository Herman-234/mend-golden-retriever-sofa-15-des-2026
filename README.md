# mend-golden-retriever-sofa-15-des-2026

[![Deny Everything: The Golden Retriever Sofa Cushion Contest](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![Rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/Herman-234/mend-golden-retriever-sofa-15-des-2026/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![Reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/Herman-234/mend-golden-retriever-sofa-15-des-2026/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

Image entry for the make.fun competition "Deny Everything: The Golden
Retriever Sofa Cushion Contest" — one editorial cartoon of a golden retriever
sitting proudly in exploded sofa-cushion fluff, denying everything.

The dog sits bolt-upright on the wreckage like a throne, one front paw raised
as if swearing an oath, a crown of white fluff on its head, half-lidded eyes
sliding sideways. Caption: "I HAVE NEVER SEEN THIS SOFA BEFORE." The three
candidate gags considered and why this one won are in
[CANDIDATES.md](CANDIDATES.md).

## Run

```sh
python3 main.py
```

Pure Python standard library, no network. `main.py` draws the cartoon at 2x
with scanline primitives, downsamples to exactly 1024x1024, and writes
`entry.png` (well under 1 MiB) to `$MAKEFUN_OUTPUT_DIR` if set, else
`/output` if it exists and is writable, else `./output`.
