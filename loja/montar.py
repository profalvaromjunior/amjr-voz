"""Gera o AppxManifest.xml a partir do modelo e de identidade.json (usado no GitHub Actions)."""
import json, sys
from xml.sax.saxutils import escape
ident = json.load(open("loja/identidade.json", encoding="utf-8"))
xml = open("loja/AppxManifest.template.xml", encoding="utf-8").read()
for k in ("name", "publisher", "publisher_display_name", "version"):
    xml = xml.replace("{" + k.upper() + "}", escape(ident[k], {'"': "&quot;"}))
open(sys.argv[1], "w", encoding="utf-8").write(xml)
print("Identidade:", ident["name"], ident["publisher"], ident["version"])
