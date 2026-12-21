"""Zero-dependency XML <-> JSON converter (stdlib only)."""
from .xml_to_json import (  # noqa: F401
    X2JError,
    json_to_xml,
    xml_to_json,
)

__version__ = "1.0.0"
