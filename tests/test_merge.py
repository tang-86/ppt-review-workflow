"""Synthetic package unit tests, no private files required."""
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from scripts.merge import merge, read, rels, xml, PRES, RID


def fixture(filename, label):
    with ZipFile(filename, "w") as z:
        z.writestr("[Content_Types].xml", '<Types xmlns="urn:types"/>')
        z.writestr(PRES, f'<root xmlns:r="{RID[:-2][1:-1]}"><sldIdLst><s r:id="b"/><s r:id="a"/></sldIdLst><sldSz cx="100" cy="50"/></root>')
        z.writestr(rels(PRES), '<R><r Id="a" Target="slides/s1.xml"/><r Id="b" Target="slides/s2.xml"/></R>')
        z.writestr("ppt/theme/theme1.xml", '<t xmlns="urn:theme"><themeElements><clrScheme><accent1><srgbClr val="214ECC"/></accent1></clrScheme></themeElements></t>')
        for i in (1, 2):
            p = f"ppt/slides/s{i}.xml"
            z.writestr(p, f'<s><bg/><schemeClr val="accent1"/><t>{label}{i}</t></s>')
            z.writestr(rels(p), '<R><r Type="notesSlide" Target="../notes.xml" Id="n"/></R>')
        z.writestr("ppt/notes.xml", label)


class TestMerge(unittest.TestCase):
    def test_mapping(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b,c = [Path(tmp)/n for n in ("base.pptx","sample.pptx","out.pptx")]
            fixture(a, "original")
            fixture(b, "sample")
            for bad in ([1,1], [0,1], [1,3], [2]):
                with self.assertRaises(ValueError):
                    merge(a,b,c,bad)
                self.assertFalse(c.exists())
            merge(a,b,c,[2,1])
            result = read(c)
            self.assertEqual(result["ppt/notes.xml"], b"original")
            slide = xml(result, "ppt/slides/s1.xml")
            self.assertEqual(slide.findtext("t"), "sample2")
            self.assertEqual(slide.find("srgbClr").get("val"), "214ECC")
            with self.assertRaises(FileExistsError):
                merge(a,b,c,[1,2])

