"""Prepare ebook metadata. Only cover designers need ImageMagick."""
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

BOOKS = Path(__file__).resolve().parents[1] / "books"


def prepare(folder, refresh=False):
    if folder not in (BOOKS / "ape", BOOKS / "ile"):
        raise SystemExit("Run inside one of the two books.")
    (folder / "epub.css").write_bytes((BOOKS / "epub.css").read_bytes())
    config = (folder / "_quarto.yml").read_text(encoding="utf-8")
    labels = dict(re.findall(r'^ *(volume-label|subtitle): "([^"]+)"$', config, re.M))
    (folder / "catalog.xml").write_text(
        '<dc:title>Beyond the Bug — ' + escape(labels["subtitle"]) + '</dc:title>\n', encoding="utf-8"
    )

    # Use the same cover as the PDF. Keep the compressed JPEG in version control
    # so that the reading site, EPUB and repository previews always agree.
    source = (BOOKS / "layout.typ").read_text(encoding="utf-8").split("#pagebreak()", 1)[0]
    for key, value in labels.items():
        source = source.replace("$" + key + "$", value)
    art = (folder / "art.jpg").read_bytes()
    stamp = "Cover source " + sha256(source.encode("utf-8") + art).hexdigest()
    cover = folder / "cover.jpg"
    with TemporaryDirectory() as scratch:
        template = Path(scratch) / "cover.typ"
        template.write_text(source, encoding="utf-8")
        (template.parent / "art.jpg").write_bytes(art)
        compile_cover = ["quarto", "typst", "compile", str(template), "--ppi"]
        if refresh:
            proof = template.with_suffix(".png")
            subprocess.run([*compile_cover, "112", str(proof)], check=True)
            subprocess.run(["magick", str(proof), "-strip", "-sampling-factor", "4:2:0",
                            "-set", "comment", stamp, "-quality", "84", str(cover)], check=True)
        if not cover.is_file() or stamp.encode() not in cover.read_bytes():
            raise SystemExit("Refresh this cover with python3 ../../scripts/edition_styles.py --refresh-cover")
        # Keep previously shared PNG addresses working at thumbnail resolution.
        subprocess.run([*compile_cover, "40", str(folder / "cover.png")], check=True)


if __name__ == "__main__":
    prepare(Path.cwd(), "--refresh-cover" in sys.argv)
