# DigiCom — lecture notes and lab sessions

Lecture notes and hands-on lab sessions for the EURECOM *Digital Communications*
course. The labs build parts of a 5G NR physical layer in Python (NumPy), at the
61.44 Ms/s sampling rate of a 40–60 MHz cell.

```
digicom/
├── lectures/
│   ├── 03_prach.md               random access: PRACH format 0, Zadoff–Chu sequences, detection, timing advance
│   └── 04_pucch_f3.md            uplink control: PUCCH format 3, Reed–Muller code, π/2-BPSK, DFT-s-OFDM, ML receiver
├── lab/
│   ├── dclab.py                  shared helpers: OFDM, TDL-A channel, noise, Gold sequence, 3GPP tables
│   ├── lab3_prach.ipynb          Lab 3: PRACH transmitter and receiver (Questions 1–13)
│   └── lab4_pucch_f3.ipynb       Lab 4: PUCCH format 3 transmitter and receivers (Questions 1–10)
├── data/
│   ├── prach_rx.npy              Lab 3, Part C: an unknown received PRACH occasion
│   └── pucch_rx.npy              Lab 4, Part C: 8 received PUCCH slots carrying a message
└── figures/
    ├── make_figures.py           generates every figure of the notes (matplotlib)
    └── *.svg
```

Labs 1–2 (PSS/SSS) and the OFDM primer are still in the previous repository
(`digicom-books`).

## Reading the lectures

The lectures are Markdown files. GitHub renders them directly. To get slides, use
[Marp](https://marp.app/) (the *Marp for VS Code* extension, or its command line
through `npx`, which needs Node.js). Write the HTML next to the Markdown so that
the figures (`../figures/*.svg`) are found:

```bash
cd lectures
# to present: one slide at a time, in a web browser
npx @marp-team/marp-cli 03_prach.md --html -o 03.html
# to read or scroll through (also works inside JupyterLab)
npx @marp-team/marp-cli 03_prach.md --html --template bare -o 03_scroll.html
```

The default (presentation) HTML is driven by JavaScript: in a browser, use the arrow
keys or click, `f` for full screen, `p` for the presenter view. **JupyterLab's HTML
viewer blocks scripts**, so that version stays stuck on the first slide there; use the
`--template bare` version (slides stacked vertically, no script), or click
*Trust HTML* in the viewer's toolbar.

To regenerate the figures after editing `figures/make_figures.py` (needs SciPy):
`cd figures && python3 make_figures.py`.

## Setting up for the labs

You need Python ≥ 3.10 with NumPy, Matplotlib and Jupyter.

**On EURECOM's JupyterHub** these are already installed: open a terminal
(*File → New → Terminal*) and clone the repository:

```bash
git clone https://github.com/RaymondKnopp/digicom.git
```

**On your own computer:**

```bash
git clone https://github.com/RaymondKnopp/digicom.git
cd digicom
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install numpy matplotlib jupyterlab
jupyter lab lab/
```

Each notebook starts with a setup cell that imports `dclab.py` from the `lab/`
directory. Open `dclab.py` and read it: it contains the channel model, the noise
generator and the OFDM modulator of the OFDM primer, nothing hidden.

## Handing in your work

Answer the questions directly in the notebook (code cells and the *Your answer* cells)
and hand it in through a **private** repository.

**Don't use GitHub's *Fork* button:** a fork of a public repository is always
public, so your answers would be visible to everyone. Make a private copy instead:

1. On GitHub, create a new **private** repository, e.g. `digicom-<yourname>`,
   without a README.
2. Point your clone of this repository at it:
   ```bash
   cd digicom
   git remote rename origin course
   git remote add origin https://github.com/<you>/digicom-<yourname>.git
   git push -u origin main
   ```
3. Work, commit and push to `origin` as usual. To get later updates of the course
   material: `git pull course main`.
4. In your repository, go to *Settings → Collaborators* and add the instructor's
   GitHub account (given in class) before the deadline.

## Instructors

The solutions are generated together with the student notebook by
`lab/solutions/build_lab3.py` and `build_lab4.py`, and the unknown signals by
`lab/solutions/make_lab3_data.py` and `make_lab4_data.py` (their ground truth is the
answer to Question 10 of each lab).
That directory is listed in `.gitignore` and must never be committed. Edit the
questions there, then run it to regenerate both notebooks.

## Licence

[CC0 1.0 Universal](LICENSE): public domain, reuse freely.
