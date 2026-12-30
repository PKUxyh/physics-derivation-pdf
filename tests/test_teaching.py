import sys, unittest, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from teaching import check, report

class Teaching(unittest.TestCase):
    def trial(self,note,main=''):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        f=Path(tmp.name)/'book.tex'
        f.write_text(r'\begin{document}\input{part}\SymbolIndex\end{document}')
        (f.parent/'part.tex').write_text(r'\DeclareSymbol{a}{a}{width}{m}\row{$\sym{a}$'+main+'}{'+note+'}')
        return f

    def test_block(self):
        for note in ['Source Eq. (43)','DLMF 9.7','(B2.7)','previous PDF',r'\eqref{missing}',r'\audit{hidden}']:
            with self.subTest(note=note),self.assertRaises(ValueError): check(self.trial(note))

    def test_local(self):
        main,notes,n=check(self.trial(r'\eqref{ok}',r'\label{ok}'))
        self.assertEqual(n,1)
        self.assertNotIn('eqref',main)

    def test_module_only(self):
        intro=r'\module{A4}{Model}{MODEL}\label{mod:A4}'
        for pointer in [r'Insert into \hyperref[mod:A4]{A4}',r'\head{Use A4}',r'\ref{mod:A4}',r'\eqref{mod:A4}']:
            with self.subTest(pointer=pointer),self.assertRaises(ValueError):
                check(self.trial(pointer,intro))
        check(self.trial('',intro+r'\dotfill \hyperref[mod:A4]{A4, p. \pageref{mod:A4}}'))

    def test_compiled_target(self):
        from teaching import check_equation_targets
        text=r'\eqref{start}'
        check_equation_targets(text,r'\newlabel{start}{{A4.3}{5}{}{equation.A4.3}{}}')
        for aux in ['',r'\newlabel{start}{{4}{5}{Title}{section.4}{}}']:
            with self.assertRaises(ValueError): check_equation_targets(text,aux)

    def test_raw(self):
        f=self.trial('$w$')
        report(f,f.parent)
        self.assertIn('w',(f.parent/'candidates.txt').read_text())

    def test_template(self):
        check(Path(__file__).resolve().parents[1]/'assets/main.tex')
