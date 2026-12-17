"""Build labelled contact sheets from a folder of thumbnails so they can be reviewed visually."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

src = Path(sys.argv[1])
out = Path(sys.argv[2])
cols, rows = 10, 5
tw, th = 240, 180
files = sorted(src.glob("*.jpg"), key=lambda p: int(p.stem))
per = cols * rows
for page in range((len(files) + per - 1) // per):
    sheet = Image.new("RGB", (cols * tw, rows * (th + 22)), "white")
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(files[page * per:(page + 1) * per]):
        try:
            im = Image.open(f).convert("RGB").resize((tw, th))
        except Exception:
            continue
        x, y = (i % cols) * tw, (i // cols) * (th + 22)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + th + 4), f.stem, fill="black")
    sheet.save(out / f"sheet{page}.jpg", quality=80)
    print(out / f"sheet{page}.jpg")
