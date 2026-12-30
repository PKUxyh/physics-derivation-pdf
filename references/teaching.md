# Teaching and comparison protocol

## 1. Define the reader and observable
Assume elementary algebra, calculus and basic complex arithmetic. State the starting law, boundary data and observable. Introduce every other tool locally. For a theorem state its content, assumptions, substitution and failure case.

## 2. Prepare notation
Classify symbols as physical, mathematical, local or temporary. Inline a one-use expression when clearer. Give meaning, units, range and scope. A name alone does not define an abbreviation. Give the defining relation before substitution. State function arguments, fixed variables, normalization, branch and index ranges. Mark dummy variables. Avoid font-only distinctions. Spell out derivatives when variables change. Demonstrate the factorial at second order for Taylor coefficients.

## 3. Plan the physics
Record each module's inputs, outputs and next use. Separate laws, boundary choices, approximations, numerical truncations and identities. Print retained and dropped terms, control parameter, regime and observable sensitivity. Compute ratios when possible or state what is missing. Test one change at a time. Do not infer separate causes from a joint correction.

## 4. Write the main argument
Start a difficult step with a concrete case, generalize and return to the observable. Show branch signs separately before unifying them. Display both boundaries before eliminating a coefficient vector. Derive a mixed coefficient when two expansions interact. For convergence show why the remainder is bounded and how division changes the error. Give a counterexample. Keep initial values, fixed quantities, definitions, recurrences, assumptions and case exclusions in the main text. Use purple notes only for optional identities, intuition, checks and pitfalls.

## 5. Check calculations
Verify dimensions, denominators, signs, limits and numerical substitutions. Check sensitive identities independently. A symbolic simplification cannot establish teaching continuity.

## 6. Build a self-contained document
When a step uses an earlier result, attach `\label` to the numbered row that supplies it and cite it with `\eqref` at the point of use. Specify the terms, limit or substitution. Cite individual inputs separately if a calculation combines them. Replace vague phrases such as “the result above” when the premise is not adjacent or several candidates are visible. Apply this to headings and notes too. Link unnumbered data and definitions directly to their own anchors. Use module names for navigation only. The checker reserves `mod:` links for guide entries of the form `\dotfill \hyperref[mod:A1]{A1, p. \pageref{mod:A1}}` and detects simple bare module identifiers in prose. It cannot judge whether an equation is the right premise. Trace each link by reading the target and the operation together.

Use local labels and \eqref, \ref or \hyperref. Put one number on a multiline statement using split or aligned, or suppress numbers on continuation lines. Check each target in the rendered PDF. Never reproduce source equation numbers, edition labels, previous-PDF comparisons, process descriptions, assessment results or reviewer commentary in a new handout. Include scientific comparisons requested by the reader. Put source pages, URLs, theorem citations, aliases and provenance in SOURCES.md. Keep quality results in REVIEW.md. Faithful transcription preserves the supplied text.

Run python scripts/teaching.py path/to/main.tex fresh-review-folder before building. It writes a body fragment without notes, a notes fragment, a symbol worksheet and candidate raw math expressions. Use a new directory each time. Inspect the worksheet against the definitions. The script checks explicit references, common literal numbers and some metadata in the documented TeX subset. It cannot parse arbitrary macros, infer dimensions or judge definitions or comprehension.

## 7. Review the final reading order
Request an independent beginner-level reviewer with only reading.tex and the premise, without solution code, notes or prior editions. Have them reproduce the first nontrivial result in each difficult module and report where a definition, operation or assumption is missing. Separately request independent physics and mathematical rederivation of sensitive results. Record locations, severity, corrections and limits outside the PDF. Repair blockers, regenerate the reading copy and repeat affected checks. If independent review is unavailable, perform a reverse walk and disclose pending review. Never equate register counts with completeness.
After compilation run python scripts/pdf_links.py path/to/main.pdf with pypdf installed. It rejects unresolved or external PDF links. Inspect the text for remaining unlinked numbers and compare every referenced quantity with its destination.
