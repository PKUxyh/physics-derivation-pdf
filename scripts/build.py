from pathlib import Path
import argparse, re, shutil, subprocess, tempfile

def build(src, replace=False, engine='pdflatex', faithful=False):
    src = src.resolve(strict=True)
    if src.suffix != '.tex' or src.name.startswith('-'):
        raise ValueError('Expected a .tex file')
    target = src.with_suffix('.pdf')
    if target.exists() and not replace:
        raise SystemExit('Existing PDF protected. Use a new directory or --replace for your generated draft.')
    if not faithful:
        from notation import validate
        from teaching import check
        try:
            check(src)
            print('Registered symbols checked:', validate(src))
        except (ValueError, OSError) as exc:
            raise SystemExit(str(exc))
    for tool in (engine, 'pdftoppm'):
        if not shutil.which(tool):
            raise SystemExit('Missing tool: ' + tool)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        for _ in range(2):
            proc = subprocess.run([engine, '-no-shell-escape', '-halt-on-error',
                '-interaction=nonstopmode', '-file-line-error', '-output-directory='+tmp, src.name],
                cwd=src.parent, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if proc.returncode:
                raise SystemExit(proc.stdout.decode('utf8','replace')[-2200:])
        log = (out/src.with_suffix('.log').name).read_text('utf8',errors='replace')
        issues = [s for s in log.splitlines() if re.search(r'Overfull \\[hv]box|Missing character:|undefined references|multiply defined|Rerun to get|Citation .* undefined|Reference .* undefined|destination with the same identifier',s,re.I)]
        if issues:
            raise SystemExit('\n'.join(issues))
        if not faithful:
            from teaching import check_equation_targets, body
            aux='\n'.join(f.read_text('utf8',errors='replace') for f in out.rglob('*.aux'))
            check_equation_targets(body(src),aux)
        pdf = out/src.with_suffix('.pdf').name
        subprocess.run(['pdftoppm','-png','-r','115',str(pdf),str(out/'page')],check=True)
        pages = sorted(out.glob('page-*.png'))
        if not pages:
            raise SystemExit('No pages rendered')
        previews = Path(tempfile.mkdtemp(prefix=src.stem+'-preview-',dir=src.parent))
        for page in pages:
            shutil.copyfile(page,previews/page.name)
        staged = previews/'draft.pdf'
        shutil.copyfile(pdf, staged)
        if replace:
            staged.replace(target)
        else:
            import os
            os.link(staged, target)
            staged.unlink()
        print(f'{len(pages)} pages. Inspect: {previews}')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Build reviewed LaTeX sources and render every page.')
    parser.add_argument('source',type=Path)
    parser.add_argument('--replace',action='store_true')
    parser.add_argument('--engine',choices=['pdflatex','xelatex'],default='pdflatex')
    parser.add_argument('--faithful',action='store_true',help='Unmodified original source without the teaching register')
    args = parser.parse_args()
    build(args.source, args.replace, args.engine, args.faithful)


