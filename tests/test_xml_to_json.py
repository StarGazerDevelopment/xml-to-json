import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from xml_to_json import X2JError, json_to_xml, xml_to_json
from xml_to_json.xml_to_json import main


class TestConvert(unittest.TestCase):
    def test_simple(self):
        d = xml_to_json("<root>hello</root>")
        self.assertEqual(d, {"root": "hello"})

    def test_attrs_and_children(self):
        d = xml_to_json("<root a='1'><child>text</child></root>")
        self.assertEqual(d, {"root": {"@a": "1", "child": "text"}})

    def test_repeated(self):
        d = xml_to_json("<root><child>x</child><child>y</child></root>")
        self.assertEqual(d, {"root": {"child": ["x", "y"]}})

    def test_empty_element(self):
        d = xml_to_json("<root><child/></root>")
        self.assertEqual(d, {"root": {"child": None}})

    def test_text_and_attrs(self):
        d = xml_to_json("<root a='1'>text</root>")
        self.assertEqual(d, {"root": {"@a": "1", "#text": "text"}})

    def test_roundtrip(self):
        x = "<root a='1'><child>text</child><child>text2</child></root>"
        d = xml_to_json(x)
        xml = json_to_xml(d)
        self.assertEqual(xml_to_json(xml), d)

    def test_namespaces(self):
        x = "<ns:root xmlns:ns='http://example.com'>hi</ns:root>"
        d = xml_to_json(x)
        self.assertTrue(any("root" in k for k in d))

    def test_errors(self):
        with self.assertRaises(X2JError):
            xml_to_json("<root>")
        with self.assertRaises(X2JError):
            json_to_xml({"a": 1, "b": 2})
        with self.assertRaises(X2JError):
            json_to_xml([1, 2])

    def test_cli(self):
        tmp = tempfile.TemporaryDirectory()
        d = tmp.name
        path = os.path.join(d, "in.xml")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("<root><a>1</a><b>2</b></root>")
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = main(["convert", path, "--pretty"])
        self.assertEqual(rc, 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data, {"root": {"a": "1", "b": "2"}})
        # to-xml
        json_path = os.path.join(d, "in.json")
        with open(json_path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"root": {"a": "1"}}))
        out2 = os.path.join(d, "out.xml")
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = main(["to-xml", json_path, "-o", out2])
        self.assertEqual(rc, 0)
        self.assertTrue(os.path.isfile(out2))
        # errors
        with redirect_stderr(io.StringIO()):
            self.assertEqual(main(["convert", os.path.join(d, "missing.xml")]), 2)
        tmp.cleanup()


if __name__ == "__main__":
    unittest.main()
