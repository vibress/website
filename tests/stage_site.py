"""Stage only the reviewed public files, not repository metadata or test code."""
import argparse
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_FILES = (
    "index.html", "ar/index.html", "404.html", "robots.txt", "sitemap.xml",
    "assets/site.css", "assets/LICENSE",
    "assets/open-press-duotone.svg", "assets/open-press-duotone-inverse.svg",
    "assets/open-press-adaptive.svg",
)


def stage_site(destination):
    destination = Path(destination).resolve()
    if destination == ROOT or ROOT.is_relative_to(destination):
        raise ValueError("Refusing to replace source or its ancestor")
    if destination.exists():
        raise FileExistsError(destination)
    sources = []
    for name in PUBLIC_FILES:
        source = ROOT / name
        if source.resolve() != source or not source.is_file():
            raise ValueError("Unsafe or missing public source: " + name)
        sources.append((name, source))
    destination.mkdir(parents=True, exist_ok=False)
    for name, source in sources:
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    (destination / ".nojekyll").touch(exist_ok=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    stage_site(parser.parse_args().destination)
