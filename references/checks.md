# Notation and review

## Authoring contract

Use plain ASCII keys starting with a letter. Declare each key once, outside math. `\DeclareSymbol{time}{t}{Elapsed time, nonnegative}{s}` prints the definition immediately. Use `$\sym{time}$` in the text and equations. A declaration may appear inside a row. Use `\SymbolIndex` after the last use outside all rows. Declarations use simple text for meaning and units. The glyph field is math without dollar signs. Use literal glyphs there, not other registered macros. Keep units in upright type in formulas. Attach an explicit definition to a derivative, prime, bar, hat, subscript or superscript if it changes meaning. Treat a subscripted symbol as its own entry when it denotes a specific quantity. Declare a free index separately with its range. Record external references in SOURCES.md only. For new work follow [the teaching protocol](teaching.md).

The checker reads the body from `\begin{document}` to `\end{document}` including relative literal `\input` and `\include` files in order. Use an ordinary top-level main file and reviewed UTF-8 source files below its directory. No computed paths or generated definitions. Keep comments on their own lines. It checks the explicit register, repeated keys or whitespace-normalized glyphs, use order, missing fields and index placement. It cannot expand arbitrary TeX, identify every alias, infer the meaning of raw symbols or inspect images. Read every displayed and inline expression including subscripts, figure labels, notes, abstract and captions against the register. Walk the rendered document in reading order too. Keep assumptions out of hidden metadata.

## Teaching checks

- For a quotient, first state the divisor and whether it can be zero. Divide both sides, cancel matching factors, then present the isolated result on a separate line. If a parameter can be zero, solve that case before dividing.
- When changing from a dimensional to a scaled coordinate, define both plus the scale. Differentiate the map, apply the chain rule once per derivative, transform the measure and endpoints, and explain what stays fixed. A varying scale introduces extra terms.
- For a complex wave, state the time convention. Multiply the field and its conjugate before reducing exponentials. Check forward decay and the lossless limit. Distinguish amplitude from power.
- For a shifted series, show the lower index before and after shifting. Write out boundary terms separately. Verify the first two coefficients directly.
- For a new physical assumption, record the reason, controlling ratio, failure regime, affected conclusion and available test. If two models disagree, compare them under matched inputs before proposing corrections.
- For symbolic checks, record positivity, reality, nonzero domains and discarded branches. A zero residual only verifies the asserted identity on that domain. Failure to simplify is inconclusive.

## Release check

Read in both directions, from premises to prediction and back. For each transition identify source equation, operation, domain and output. If a student would need an unprinted substitution, add it. Do not call a derivation complete when unresolved assumptions or gaps change the conclusion. Report which checks ran and which remain open.
