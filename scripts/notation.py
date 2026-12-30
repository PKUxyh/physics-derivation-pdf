"""Check explicit symbol declarations in a small, documented subset of LaTeX."""
from pathlib import Path
import re
import sys

TOKEN = re.compile(r'\\(DeclareSymbol|sym|input|include|SymbolIndex)\b')
KEY = re.compile(r'[a-zA-Z][a-zA-Z0-9_-]*')


def group(text, start):
    while start < len(text) and text[start].isspace():
        start += 1
    if text[start:start+1] != '{':
        raise ValueError('expected a braced argument')
    level = 1
    i = start + 1
    while i < len(text):
        if text[i] == '\\':
            i += 2
            continue
        level += (text[i] == '{') - (text[i] == '}')
        if not level:
            return text[start+1:i].strip(), i+1
        i += 1
    raise ValueError('unclosed argument')


def validate(source):
    source = Path(source).resolve()
    root = source.parent
    declared, glyphs, used, active = {}, {}, set(), set()
    indexed = False

    def scan(path):
        nonlocal indexed
        if path in active or not path.is_relative_to(root) or path.suffix != '.tex':
            raise ValueError('invalid or recursive TeX include: ' + str(path))
        active.add(path)
        text = re.sub(r'(?<!\\)%[^\n]*', '', path.read_text(encoding='utf-8-sig'))
        pos = 0
        if path == source:
            pos = text.index(r'\begin{document}') + len(r'\begin{document}')
            text = text[:text.index(r'\end{document}',pos)]
        while True:
            token = TOKEN.search(text,pos)
            if token is None:
                break
            name = token[1]
            pos = token.end()
            where = f'{path.name}:{text.count(chr(10),0,pos)+1}: '
            if name in ('input','include'):
                rel,pos = group(text,pos)
                child = (root / rel).resolve()
                if not child.suffix:
                    child = child.with_suffix('.tex')
                scan(child.resolve())
                continue
            if indexed:
                raise ValueError(where+'symbol command after index')
            if name == 'SymbolIndex':
                indexed = True
                continue
            key,pos = group(text,pos)
            if not KEY.fullmatch(key):
                raise ValueError(where+'invalid key '+key)
            if name == 'sym':
                if key not in declared:
                    raise ValueError(where+'use before definition: '+key)
                used.add(key)
                continue
            if key in declared:
                raise ValueError(where+'redeclared key '+key+' originally at '+declared[key])
            fields = []
            for label in ('glyph','meaning','unit'):
                field,pos = group(text,pos)
                if not field or TOKEN.search(field):
                    raise ValueError(where+'empty or nested '+label+' for '+key)
                fields.append(field)
            glyph = re.sub(r'\s+','',fields[0])
            glyph = re.sub(r'([_^])\{([a-zA-Z0-9])\}', r'\1\2', glyph)
            if glyph in glyphs:
                raise ValueError(where+'glyph already assigned to '+glyphs[glyph])
            glyphs[glyph] = key
            declared[key] = where
        active.remove(path)

    scan(source)
    if not indexed or not declared:
        raise ValueError('expected declarations and a final SymbolIndex')
    if declared.keys() - used:
        raise ValueError('unused declarations: '+', '.join(sorted(declared.keys()-used)))
    return len(used)


if __name__ == '__main__':
    try:
        print('Registered symbols checked:', validate(sys.argv[1]))
    except (ValueError,OSError) as error:
        raise SystemExit(str(error))
