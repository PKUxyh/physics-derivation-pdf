# Physics Derivation PDF 4.0

One standalone skill for developing a physics derivation, checking its assumptions and producing an editable LaTeX handout. Default output is English. Physical assumptions appear in bold red. Small purple notes sit beside the algebra. The main argument stays in black.

In teaching handouts, link reused equations to their exact numbered lines in both columns. Reserve chapter links for the reading guide. The bundled build checks the compiled hyperref targets of `\eqref` in the supplied template. Review the mathematical meaning separately.

## Use

Copy this directory as `physics-derivation-pdf` into your agent's skills directory, or open `SKILL.md` directly in an agent that can read files and run local tools. No parent project is needed. Choose a new working folder for each document.

> Use $physics-derivation-pdf to derive the temperature of a cooling object from energy balance. Show one operation per line, define every quantity before use and check equilibrium. Deliver the PDF and editable source.

> 用 $physics-derivation-pdf 对照两份推导，统一全篇符号，写出每步代入与消项，红色标明物理假设，右侧补充数学知识，生成英文 PDF。

Teaching and comparison modes show intermediate algebra. Supplement mode permits compression. Faithful mode preserves an existing source and reports issues separately. See [the full workflow](SKILL.md) and [review guide](references/checks.md).

## Try the example

Use Python 3.9+, pdfLaTeX with the standard AMS, geometry, graphics, xcolor, PSNFSS and hyperref packages, and Poppler (`pdftoppm`, `pdffonts`). The optional symbolic checks use SymPy. The included English template targets pdfLaTeX. The alternate XeLaTeX switch requires compatible custom source. Helvetica uses PDF standard fonts supplied by the reader. Math uses Computer Modern.

Run from the repository root on a reviewed copy. These commands work without an agent.

```sh
python -c "from pathlib import Path; import shutil; Path('demo').mkdir(); shutil.copyfile('assets/main.tex','demo/main.tex')"
python scripts/notation.py demo/main.tex
python scripts/teaching.py demo/main.tex demo/review
python scripts/build.py demo/main.tex
pdffonts demo/main.pdf
python -B -m unittest discover -s tests
```

The example derives Newton's cooling law. The build checks the notation register before compiling twice and rendering each page. Use `--replace` only to replace your own generated draft. `--faithful` skips the register check for unmodified source. Never compile untrusted TeX. Disabling shell escape is only a partial safeguard.

## What is checked

`\DeclareSymbol{time}{t}{Elapsed time}{s}` prints a local definition. Use `\sym{time}` in equations and finish with `\SymbolIndex`. Duplicate keys, common duplicate spellings of glyphs, use before declaration, missing fields and missing final indexes fail the standard build. The checker follows local, literal TeX includes. It does not understand arbitrary macro expansion, bare mathematical letters, image labels or the physical meaning of a declaration. Review those manually. The agent checks for skipped reasoning and physical validity. The script cannot prove them.

See [teaching protocol](references/teaching.md) for independent reading checks, symbol metadata and separate source records. The normal build rejects missing local targets, common handwritten citations and edition markers. The review command flags possible bare letters for inspection. Use a fresh review directory.
After compilation run `python scripts/pdf_links.py demo/main.pdf` with pypdf installed to check actual PDF destinations. This verifies the existence of each link target. A human or independent reviewer checks that the destination explains the correct step.
