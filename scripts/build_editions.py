"""Build the standalone books and assemble the GitHub Pages site."""
import os
from pathlib import Path
import shutil
import subprocess

from check_editions import main as check_site
from reader import finish

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_book"


def render(name):
    folder = ROOT / "books" / name
    # Let Quarto discover the child book's own paths and output settings.
    env = {k: v for k, v in os.environ.items() if not k.startswith("QUARTO_PROJECT_")}
    subprocess.run(["quarto", "render"], cwd=folder, env=env, check=True)
    output = SITE / name
    if output.is_symlink():
        raise SystemExit(f"Unexpected link at {output}")
    if output.exists():
        shutil.rmtree(output)
    shutil.copytree(folder / "_book", output)
    shutil.copyfile(folder / "cover.png", output / "cover.png")


if __name__ == "__main__":
    if not (SITE / "index.html").is_file():
        raise SystemExit("Run quarto render at the repository root first.")
    for path in [SITE / "index.html", *(SITE / "chapters").glob("*.html")]:
        finish(path)
    for volume in ("ape", "ile"):
        render(volume)
    check_site()
