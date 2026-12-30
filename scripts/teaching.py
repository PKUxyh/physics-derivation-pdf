"""Check the supported handout dialect and extract a margin-free reading copy."""
from pathlib import Path
import re
import argparse
from notation import group, validate

def body(src):
    src=Path(src).resolve()
    validate(src)  # validate include paths and reject cycles before following
    def expand(p):
        s=re.sub(r'(?<!\\)%[^\n]*','',p.read_text(encoding='utf-8-sig'))
        if p==src:
            s=s.split(r'\begin{document}',1)[1].split(r'\end{document}',1)[0]
        def child(m):
            name=(src.parent/m[1].strip()).resolve()
            return expand(name if name.suffix else name.with_suffix('.tex'))
        return re.sub(r'\\(?:input|include)\s*\{([^{}]+)\}',child,s)
    return expand(src)

def split_rows(s):
    main=[]; notes=[]; pos=0
    for m in re.finditer(r'\\row\b',s):
        main.append(s[pos:m.start()])
        left,i=group(s,m.end())
        right,pos=group(s,i)
        main.append(left)
        notes.append(right)
    return '\n'.join(main+[s[pos:]]),'\n'.join(notes)

def check_module_pointers(s):
    # In the handout dialect mod: anchors are reserved for the reading guide.
    modules=set(re.findall(r'\\module\s*\{([A-Za-z]+\d+[a-z]?)\}',s))
    prose=re.sub(r'\\dotfill\s*\\hyperref\[mod:[^\]]+\]\{[^{}]*\\pageref\{mod:[^{}]+\}\}', '',s)
    if re.search(r'\\(?:hyperref\[mod:|(?:eqref|ref|pageref)\s*\{mod:)',prose):
        raise ValueError(r'Module-only pointer outside guide. Cite the exact line with \eqref or link the specific table, figure or definition.')
    if modules:
        prose=re.sub(r'\\module\s*\{[^{}]+\}|\\(?:label|eqref|ref|pageref|sym)\s*\{[^{}]+\}|\\hyperref\[[^\]]+\]|\$[^$]*\$|\\begin\{(align|equation)\*?\}.*?\\end\{\1\*?\}', ' ',prose,flags=re.S)
        hit=re.search(r'(?<![\w:])(?:'+'|'.join(map(re.escape,sorted(modules)))+r')(?!\w)',prose)
        if hit: raise ValueError('Bare module ID in prose or heading: '+hit[0]+r'. Use a descriptive name or \eqref.')

def check(src):
    s=body(src)
    check_module_pointers(s)
    main,notes=split_rows(s)
    if re.search(r'\\(?:DeclareSymbol|audit|label|SymbolIndex)\b',notes):
        raise ValueError('Keep declarations, assumptions and targets in the main column')
    rules=[
      (r'(?i)\b(?:eqs?\.|equations?|source|dlmf|section|fig\.|page)\s*[~(]*\s*[A-Z]?\d|(?:式|公式)\s*[(（]?\s*[A-Za-z]?\d','literal reference'),
      (r'(?i)\b(?:pdf|skill|edition|version|revision)\s*v?\d|\b(?:previous|earlier|older|prior)\s+(?:pdf|edition|version|draft)|旧版|上一版','edition metadata'),
      (r'\\(?:href|url|cite|dl)\b','external citation belongs in the source map'),
      (r'(?<![\w:{])\b[A-Z]\d+[a-z]?\.\d+\b','manual equation number')]
    for pattern,msg in rules:
        hit=re.search(pattern,s)
        if hit: raise ValueError(msg+' near '+s[max(0,hit.start()-14):hit.end()+25])
    labels=re.findall(r'\\label\s*\{([^}]+)\}',main)
    refs=re.findall(r'\\(?:eqref|ref|pageref)\s*\{([^}]+)\}|\\hyperref\[([^\]]+)\]',s)
    if len(set(labels))!=len(labels): raise ValueError('duplicate label')
    missing={a or b for a,b in refs}-set(labels)
    if missing: raise ValueError('unknown local reference '+str(sorted(missing)))
    known=set()
    for token in re.finditer(r'\\(DeclareSymbol|sym)\s*\{([^}]+)\}',main):
        if token[1]=='DeclareSymbol':known.add(token[2])
        elif token[2] not in known:raise ValueError('missing main definition '+token[2])
    return main,notes,len(refs)

def check_equation_targets(text,aux):
    # hyperref records the actual destination type in the fourth field.
    expected=set(re.findall(r'\\eqref\s*\{([^{}]+)\}',text))
    if not expected: return
    seen=set()
    for m in re.finditer(r'\\newlabel\{([^{}]+)\}\s*\{',aux):
        if m[1] not in expected: continue
        i=m.end()
        number,i=group(aux,i)
        _,i=group(aux,i)
        _,i=group(aux,i)
        target,i=group(aux,i)
        if not number.strip() or not target.startswith(('equation.', 'AMS.')):
            raise ValueError('Expected a numbered equation for '+m[1]+', found '+target)
        seen.add(m[1])
    if expected-seen: raise ValueError('No compiled equation for '+str(sorted(expected-seen)))

def report(src,dest):
    main,notes,count=check(src)
    dest=Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    (dest/'reading.tex').write_text(main,encoding='utf8')
    (dest/'notes.tex').write_text(notes,encoding='utf8')
    import csv
    with (dest/'symbols.csv').open('w',encoding='utf-8-sig',newline='') as file:
        w=csv.writer(file)
        w.writerow(['key','glyph','meaning','unit','class','definition and domain','arguments and fixed quantities','indices and scope','review'])
        for m in re.finditer(r'\\DeclareSymbol\b',main):
            fields=[]; i=m.end()
            for _ in range(4):
                f,i=group(main,i);fields.append(f)
            w.writerow(fields+['']*5)
    # Candidates only. A language model or reader must inspect units, labels and operators.
    math=re.findall(r'(?s)(?<!\\)\$(.*?)(?<!\\)\$|\\begin\{(?:align|equation)\*?\}(.*?)\\end\{(?:align|equation)\*?\}',main+'\n'+notes)
    raw=[]
    for a,b in math:
        expr=re.sub(r'\\(?:sym|label|text|mathrm|begin|end)\{[^{}]*\}|\\[A-Za-z]+',' ',a+b)
        if re.search('[A-Za-z]',expr):raw.append(a+b)
    (dest/'candidates.txt').write_text('\n\n'.join(raw),encoding='utf8')
    print(count,'local references;',len(raw),'expressions for manual inspection')

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('source',type=Path)
    cli.add_argument('review_directory',type=Path)
    args=cli.parse_args()
    report(args.source,args.review_directory)
