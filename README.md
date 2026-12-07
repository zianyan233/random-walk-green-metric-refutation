# Refutation of the Simple Random Walk Green's Function Metric Conjecture on ℤⁿ

**Yuanhongde Wang** · [ORCID 0009-0002-0915-1481](https://orcid.org/0009-0002-0915-1481) · math.PR / math.CO

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24931567.svg)](https://doi.org/10.5281/zenodo.24931567)

The proposed distance fails the triangle inequality on a single coordinate axis. In dimension three, the points have first coordinates 0, 1 and 2. In dimension four, they have first coordinates 4, 2 and 0. The note also proves that every fixed dimension at least three admits violations at all sufficiently large axial scales. [Research note (PDF)](paper/main.pdf) · [MathOverflow question 456293](https://mathoverflow.net/questions/456293)

| Result | Verification |
| --- | --- |
| Transience and strict positivity in every dimension $n\ge3$ | Superharmonic potential proof in Lean 4. [OMA PR #219586](https://github.com/lefttosolve2/open-math-agents/pull/219586) |
| $G_4(2e_1)-4G_4(4e_1)\ge0.003199739$ | Lean kernel verification of rational barriers and global comparison. [OMA PR #219636](https://github.com/lefttosolve2/open-math-agents/pull/219636) |
| $G_3(e_1)-2G_3(2e_1)>0.00062247$ | Exact walk counts through time 1024 and the Fourier remainder estimate in Section 4. [Certificate output](scripts/results.txt) |
| Higher dimensions | Section 5 gives an analytic proof for sufficiently large integer increments, with a threshold depending on the dimension. The finite certificates cover dimensions three and four. |

## Reproduce the results

Run the Python verifier from the repository root. It uses the Python 3 standard library and reads the same [barrier table](paper/barriers4.txt) printed in the appendix. It checks all 330 sorted representatives of the four-dimensional cube, including sites adjacent to the table boundary. The comparison below uses Bash.

```bash
set -o pipefail
python3 scripts/verify.py | diff -u scripts/results.txt -
```

For Lean, use the prepared OMA formal-conjectures environment with the compiled imports `OMAStatements.S_mo_456293` and `OMAReductions.R_mo_456293_R1`. The wrapper defaults to `$HOME/open-math-agents/.oma/formal-conjectures`. Set `FORMAL_CONJECTURES_DIR` to select another such checkout. It reads the pinned toolchain, copies each proof to a temporary directory, appends its axiom query and invokes `lake --dir "$project" env lean` with warnings treated as errors. [Proof and toolchain fingerprints](lean/verification.log)

```bash
set -o pipefail
bash lean/verify.sh | diff -u lean/verification.log -
```

A stock [formal-conjectures checkout at the verified revision](https://github.com/google-deepmind/formal-conjectures/tree/9097e2f90e66d2f6244209cb1c07f7120d17ec53) can replay both proofs using just its built Mathlib dependency. Set `FORMAL_CONJECTURES_DIR` to that checkout and run `bash lean/verify.sh --standalone`. This mode imports [the standalone definitions](lean/Standalone.lean) and redirects the proof files’ references to the two target propositions. The default OMA run checks by reflexivity that the standalone propositions are definitionally equal to the originals.

The upstream modules are the [OMA statement](https://github.com/lefttosolve2/open-math-agents/blob/f76e4fe8f8aa99a2f01159189fbf0989e311eeea/statements/mo-456293.lean) and [R1 reduction](https://github.com/lefttosolve2/open-math-agents/blob/f76e4fe8f8aa99a2f01159189fbf0989e311eeea/reductions/mo-456293.R1.lean).

The two Lean sources are byte-identical to the files submitted in the linked pull requests. The disproof targets the *type* of the original OMA conjecture. Its audited dependencies are `propext`, `Classical.choice` and `Quot.sound`. The H2 declaration has the same axiom list. The three-dimensional walk-count and Fourier certificate follows the [author's original script](https://github.com/zianyan233/mo-open-problems-notes/blob/e5e0baedb0acf8b67ea8a486488e39776c297ef3/mo-456293/certify_three.py).

Build the manuscript with pdfLaTeX and BibTeX. The source, bibliography and barrier table are all in `paper/`. The checked-in reference map (`main.aux`) and formatted bibliography (`main.bbl`) resolve labels and citations on the first pass of a fresh checkout. [Build status](BUILD_STATUS.txt)

```bash
cd paper && pdflatex -halt-on-error main.tex && bibtex main && pdflatex -halt-on-error main.tex && pdflatex -halt-on-error main.tex
```

## Citation and licenses

Use the preferred citation for the research note (Zenodo DOI: [`10.5281/zenodo.24931567`](https://doi.org/10.5281/zenodo.24931567)). [Citation metadata](CITATION.cff)

The paper, including its source, PDF and appendix, is © 2026 Yuanhongde Wang under [CC BY 4.0](paper/LICENSE). The Lean proofs and verification code use the [Apache License 2.0](LICENSE). The Lean submissions originate in Open Math Agents (Left to Solve), copyright 2026 Guillaume Baud and the Left to Solve contributors. The linked OMA statement credits the formalization of the question to @MBMMurad.
