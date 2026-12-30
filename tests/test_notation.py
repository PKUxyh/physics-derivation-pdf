from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from notation import validate

DECL = r'\DeclareSymbol{time}{t}{elapsed time}{s}'
USE = r'$\sym{time}$'
END = r'\SymbolIndex'


class RegisterTests(unittest.TestCase):
    def check(self, body, part=''):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'main.tex'
            path.write_text(r'\begin{document}'+body+r'\end{document}', encoding='utf8')
            (path.parent/'part.tex').write_text(part,encoding='utf8')
            return validate(path)

    def test_example(self):
        self.assertEqual(validate(ROOT/'assets/main.tex'),11)

    def test_included_definition(self):
        self.assertEqual(self.check(r'\input{part}'+USE+END,DECL),1)

    def test_use_before_definition(self):
        with self.assertRaisesRegex(ValueError,'before definition'):
            self.check(USE+DECL+END)

    def test_key_conflict_across_files(self):
        with self.assertRaisesRegex(ValueError,'redeclared'):
            self.check(DECL+r'\input{part}'+END,DECL)

    def test_same_glyph(self):
        with self.assertRaisesRegex(ValueError,'already assigned'):
            self.check(DECL.replace('{t}','{t_0}')+r'\DeclareSymbol{other}{t_{0}}{other}{s}'+END)

    def test_missing_meaning_or_unit(self):
        for field in ['elapsed time','s']:
            with self.assertRaisesRegex(ValueError,'empty'):
                self.check(DECL.replace('{'+field+'}','{}')+USE+END)

    def test_after_index(self):
        with self.assertRaisesRegex(ValueError,'after index'):
            self.check(DECL+END+USE)

    def test_unused(self):
        with self.assertRaisesRegex(ValueError,'unused'):
            self.check(DECL+END)

    def test_no_index(self):
        with self.assertRaisesRegex(ValueError,'SymbolIndex'):
            self.check(DECL+USE)

    def test_recursion(self):
        with self.assertRaisesRegex(ValueError,'recursive'):
            self.check(r'\input{part}',r'\input{part}')

    def test_comment(self):
        self.assertEqual(self.check('%'+USE+'\n'+DECL+USE+END),1)

    def test_outside_directory(self):
        with self.assertRaisesRegex(ValueError,'invalid'):
            self.check(r'\input{../outside}')
