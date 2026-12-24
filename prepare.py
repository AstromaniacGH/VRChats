"""Gets the photos ready for the world. Every poster has its own folder in photos/; its number says which one it is.
Makes site/01-1.jpg (poster 1, photo 1) and so on, plus list.txt: update number | how many photos each poster has."""
import pathlib, re, shutil, sys, zipfile
from PIL import Image, ImageOps
import pillow_heif

pillow_heif.register_heif_opener()
EACH = 8                         # the world shows up to 8 photos on a poster
KINDS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".bmp"}
POSTERS = ["Lounge left", "Lounge right", "Galley left", "Galley right"]
photos, site = pathlib.Path("photos"), pathlib.Path("site")

start = sorted(pathlib.Path(".").glob("start-over*.zip"))   # a whole new set, folders and all: only when uploaded under this name
if start:
    shutil.rmtree(photos, ignore_errors=True)
for z in start:
    with zipfile.ZipFile(z) as f:
        for m in f.infolist():
            to = photos / pathlib.PurePosixPath(m.filename.replace("\\", "/"))
            if to.suffix.lower() in KINDS and ".." not in to.parts:
                to.parent.mkdir(parents=True, exist_ok=True)
                to.write_bytes(f.read(m))
    z.unlink()

folders = {}
for n, name in enumerate(POSTERS, 1):
    found = [p for p in photos.glob("*") if p.is_dir() and re.match(rf"0*{n}\b", p.name)]
    folders[n] = found[0] if found else photos / f"{n:02} {name}"
    folders[n].mkdir(parents=True, exist_ok=True)
    (folders[n] / ".keep").touch()                 # GitHub drops empty folders, this keeps them there

for z in sorted([*photos.rglob("*.zip"), *pathlib.Path(".").glob("*.zip")]):
    with zipfile.ZipFile(z) as f:
        for m in f.infolist():
            name = pathlib.PurePosixPath(m.filename.replace("\\", "/")).name
            if pathlib.Path(name).suffix.lower() in KINDS:
                (z.parent / name).write_bytes(f.read(m))
    z.unlink()

shutil.rmtree(site, ignore_errors=True)
site.mkdir()
counts = []
for n, folder in folders.items():
    k = 0
    for p in sorted((p for p in folder.iterdir() if p.suffix.lower() in KINDS), key=lambda p: p.name.lower()):
        if k == EACH:
            print(f"::warning::{folder.name} has more than {EACH} photos: {p.name} is left out")
            continue
        try:
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        except Exception as e:
            print(f"::warning::skipped {folder.name}/{p.name}: {e}")
            continue
        im.thumbnail((1080, 1920), Image.LANCZOS)  # never cropped; other shapes get a dark border on the poster
        k += 1
        im.save(site / f"{n:02}-{k}.jpg", quality=84, optimize=True)
    counts.append(k)
    print(folder.name, k)
for p in photos.iterdir():
    if p.is_file() and p.suffix.lower() in KINDS:
        print(f"::warning::{p.name} is not in a poster's folder, so it isn't shown")
(site / "list.txt").write_text(f"{sys.argv[1]}|{','.join(map(str, counts))}")
(site / "index.html").write_text("<!DOCTYPE html><title>Photos</title><p>Photos for the posters.</p>")