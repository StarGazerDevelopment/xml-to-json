# xml-to-json

Zero-dependency **XML to JSON converter** (Python 3.8+ stdlib only, using
`xml.etree.ElementTree`): convert XML documents to JSON with attributes,
text, children, and namespaces handled sensibly. Supports the reverse
(JSON → XML) direction too, plus a CLI.

## Usage

```bash
python -m xml_to_json convert input.xml -o out.json
python -m xml_to_json convert input.xml --pretty
python -m xml_to_json to-xml input.json -o out.xml
```

```python
from xml_to_json import xml_to_json, json_to_xml

data = xml_to_json("<root a='1'><child>text</child></root>")
# {'root': {'@a': '1', 'child': 'text'}}
xml = json_to_xml(data)
```

## Conversion rules

- Element with no attributes and no children → its text (stripped), or None.
- Element with attributes and/or children → dict: attributes as `@name`,
  text as `#text` (only if non-empty), children as keys (repeated children
  become lists).
- Root element becomes the top-level key.
- JSON → XML reverses this: top-level key is root element name; dict keys
  starting with `@` become attributes; `#text` becomes text.

## Honest scope

- Namespaces are kept as full tag names (e.g. `{http://...}root`); no
  prefix mapping.
- Mixed content (text + elements) is lossy: only the first text node is kept.
- Comments and processing instructions are dropped.
- No schema validation, no XPath.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests cover attributes, repeated children, text, round-trip, namespaces,
nested structures, and the CLI.

## License

MIT
