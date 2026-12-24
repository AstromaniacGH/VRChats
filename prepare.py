"""Gets every picture in photos/ ready for the world: right size, numbered in name order, plus list.txt (how many | update number)."""
import pathlib, shutil, sys, zipfile
from PIL import Image, ImageOps
import pillow_heif

pillow_heif.register_heif_opener()
MOST = 200                       # the world knows 200 links
KINDS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".bmp"}
photos, site = pathlib.Path("photos"), pathlib.Path("site")
photos.mkdir(exist_ok=True)

for z in sorted([*photos.glob("*.zip"), *pathlib.Path(".").glob("*.zip")]):
    with zipfile.ZipFile(z) as f:
        for m in f.infolist():
            name = pathlib.PurePosixPath(m.filename.replace("\\", "/")).name
            if pathlib.Path(name).suffix.lower() in KINDS:
                (photos / name).write_bytes(f.read(m))
    z.unlink()

shutil.rmtree(site, ignore_errors=True)
site.mkdir()
n = 0
for p in sorted((p for p in photos.rglob("*") if p.suffix.lower() in KINDS), key=lambda p: str(p).lower()):
    if n == MOST:
        print("more than", MOST, "photos: the rest are left out")
        break
    try:
        im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    except Exception as e:
        print("skipped", p.name, "-", e)
        continue
    im.thumbnail((1080, 1920), Image.LANCZOS)      # never cropped; other shapes get a dark border in the frame
    n += 1
    im.save(site / f"{n:03}.jpg", quality=84, optimize=True)
if n == 0:
    sys.exit("no photos found, so the old ones stay up")
(site / "list.txt").write_text(f"{n}|{sys.argv[1]}")
(site / "index.html").write_text("<!DOCTYPE html><title>Photos</title><p>Photos for the picture frames.</p>")
print(n, "photos ready")