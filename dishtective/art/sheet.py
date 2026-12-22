"""Contact sheet for checking renders: python sheet.py DIR OUT COLS SIZE [names...]"""
import pathlib, sys
from PIL import Image, ImageDraw
d, out, cols, size = pathlib.Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
fs = [d / f'{n}.png' for n in sys.argv[5:]] or sorted(d.glob('*.png'))
h = max(1, round(size * Image.open(fs[0]).height / Image.open(fs[0]).width))
S = Image.new('RGB', (cols * size, -(-len(fs) // cols) * h), '#dbe7f1')
for k, f in enumerate(fs):
    im = Image.open(f).convert('RGBA').resize((size, h))
    S.paste(im, (k % cols * size, k // cols * h), im)
    ImageDraw.Draw(S).text((k % cols * size + 6, k // cols * h + 4), f.stem, fill='#1c3fae')
S.save(out)
