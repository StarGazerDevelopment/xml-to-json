"""XML <-> JSON conversion."""
from __future__ import annotations

import json as _json
import os
import sys
import xml.etree.ElementTree as ET


class X2JError(ValueError):
    pass


def _elem_to_obj(elem):
    result = {}
    # attributes
    for k, v in elem.attrib.items():
        result["@" + k] = v
    # text
    text = (elem.text or "").strip()
    if text:
        if len(elem) == 0 and not elem.attrib:
            return text
        result["#text"] = text
    # children
    for child in elem:
        child_obj = _elem_to_obj(child)
        tag = child.tag
        if tag in result:
            if not isinstance(result[tag], list):
                result[tag] = [result[tag]]
            result[tag].append(child_obj)
        else:
            result[tag] = child_obj
    # tail ignored
    if not result:
        return None
    if len(result) == 1 and "#text" in result and not elem.attrib and len(elem) == 0:
        return result["#text"]
    return result


def xml_to_json(xml_text):
    if not isinstance(xml_text, str):
        try:
            xml_text = xml_text.decode("utf-8")
        except (AttributeError, UnicodeDecodeError):
            raise X2JError("xml input must be str or bytes")
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise X2JError(f"invalid XML: {exc}")
    return {root.tag: _elem_to_obj(root)}


def _obj_to_elem(tag, obj, parent):
    if isinstance(obj, dict):
        elem = ET.SubElement(parent, tag) if parent is not None else ET.Element(tag)
        for k, v in obj.items():
            if k.startswith("@"):
                elem.set(k[1:], str(v) if v is not None else "")
            elif k == "#text":
                elem.text = str(v)
            else:
                if isinstance(v, list):
                    for item in v:
                        _obj_to_elem(k, item, elem)
                else:
                    _obj_to_elem(k, v, elem)
        return elem
    # leaf
    elem = ET.SubElement(parent, tag) if parent is not None else ET.Element(tag)
    if obj is None:
        elem.text = None
    else:
        elem.text = str(obj)
    return elem


def json_to_xml(data):
    if not isinstance(data, dict) or len(data) != 1:
        raise X2JError("JSON must be an object with a single root key")
    root_tag = next(iter(data))
    elem = _obj_to_elem(root_tag, data[root_tag], None)
    return ET.tostring(elem, encoding="unicode")


def build_parser():
    import argparse
    parser = argparse.ArgumentParser(prog="xml-to-json", description="XML <-> JSON converter.")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("convert", help="Convert XML to JSON")
    p.add_argument("input")
    p.add_argument("-o", "--output")
    p.add_argument("--pretty", action="store_true")
    p = sub.add_parser("to-xml", help="Convert JSON to XML")
    p.add_argument("input")
    p.add_argument("-o", "--output")
    return parser


def _read_input(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "convert":
            xml_text = _read_input(args.input)
            data = xml_to_json(xml_text)
            out = _json.dumps(data, ensure_ascii=False, indent=2 if args.pretty else None)
            if args.output:
                with open(args.output, "w", encoding="utf-8") as fh:
                    fh.write(out + "\n")
            else:
                print(out)
            return 0
        if args.command == "to-xml":
            raw = _read_input(args.input)
            data = _json.loads(raw)
            xml = json_to_xml(data)
            if args.output:
                with open(args.output, "w", encoding="utf-8") as fh:
                    fh.write(xml + "\n")
            else:
                print(xml)
            return 0
    except (X2JError, OSError, ValueError, _json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
