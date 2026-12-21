"""Prepare the shared reader styles, EPUB metadata and cover before each render."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

root = Path(__file__).resolve().parents[1] / "books"
folder = Path.cwd()
if folder not in (root / "ape", root / "ile"):
    raise SystemExit("Run inside one of the two books.")
for name in ("reader.css", "epub.css"):
    Path(name).write_bytes((root / name).read_bytes())

# A library that shows only the main title should still distinguish the two volumes.
config = Path("_quarto.yml").read_text(encoding="utf-8")
cover = (root / "layout.typ").read_text(encoding="utf-8").split("#pagebreak()", 1)[0]
labels = dict(re.findall(r'^ *(volume-label|subtitle): "([^"]+)"$', config, re.M))
for key, value in labels.items():
    cover = cover.replace("$" + key + "$", value)
Path("catalog.xml").write_text(
    '<dc:title>Beyond the Bug — ' + escape(labels['subtitle']) + '</dc:title>\n', encoding="utf-8"
)
# The PDF cover and the ebook cover come from the same typeset source.
with TemporaryDirectory() as scratch:
    source = Path(scratch) / "cover.typ"
    source.write_text(cover, encoding="utf-8")
    subprocess.run(["quarto", "typst", "compile", "--ppi", "90", str(source),
                    str(folder / "cover.png")], check=True)
