"""Drukuje pokrycie linii i gałęzi z raportów Kover XML (do GitHub Step Summary)."""
import sys
import xml.etree.ElementTree as ET

for path in sys.argv[1:]:
    root = ET.parse(path).getroot()
    for c in root.findall("counter"):
        if c.get("type") in ("LINE", "BRANCH"):
            missed, covered = int(c.get("missed")), int(c.get("covered"))
            print(f"- {path.split('/')[0]} {c.get('type')}: {100 * covered / max(missed + covered, 1):.1f}%")
