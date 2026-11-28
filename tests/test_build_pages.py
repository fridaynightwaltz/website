import tempfile
import unittest
from pathlib import Path
from scripts.build_pages import build, expand


class BuildTests(unittest.TestCase):
    def test_nested_includes_and_static_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'source'
            root.mkdir()
            (root / 'include').mkdir()
            (root / 'index.shtml').write_text('<!--#include file="include/nav.htm" -->')
            (root / 'include/nav.htm').write_text('<!--#include virtual="/link.htm" -->')
            (root / 'link.htm').write_text('<a href="index.shtml?q=1#top">Home</a>')
            (root / 'photo.png').write_bytes(b'asset')
            (root / '.htaccess').write_text('Options +Includes')
            output = Path(tmp) / 'output'
            build(root, output)
            self.assertEqual((output / 'index.html').read_text(), '<a href="index.shtml?q=1#top">Home</a>')
            self.assertEqual((output / 'photo.png').read_bytes(), b'asset')
            self.assertFalse((output / '.htaccess').exists())
            self.assertEqual((output / 'index.shtml').read_bytes(),
                             (output / 'index.html').read_bytes())
            with self.assertRaises(ValueError):
                build(root, output)

    def test_bad_includes_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            page = root / 'index.shtml'
            for directive in ('<!--#include file="index.shtml" -->',
                              '<!--#include file="../outside.htm" -->',
                              '<!--#exec cmd="date" -->'):
                page.write_text(directive)
                with self.subTest(directive=directive), self.assertRaises(ValueError):
                    expand(page, root)
            page.write_text('<!--#include file="missing.htm" -->')
            with self.assertRaises(FileNotFoundError):
                expand(page, root)

    def test_existing_html_home_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'source'
            root.mkdir()
            (root / 'index.html').write_text('HTML home')
            (root / 'index.shtml').write_text('SSI home')
            output = Path(tmp) / 'output'
            build(root, output)
            self.assertEqual((output / 'index.html').read_text(), 'HTML home')
            self.assertEqual((output / 'index.shtml').read_text(), 'SSI home')


if __name__ == '__main__':
    unittest.main()
