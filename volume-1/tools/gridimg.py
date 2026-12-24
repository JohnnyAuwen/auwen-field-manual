import sys
from PIL import Image, ImageDraw
for f in sys.argv[1:]:
    im = Image.open(f).convert('RGB'); im.thumbnail((700, 700)); w, h = im.size; d = ImageDraw.Draw(im)
    for i in range(1, 10):
        d.line([(w * i / 10, 0), (w * i / 10, h)], fill=(255, 0, 0) if i == 5 else (255, 150, 150), width=1)
        d.line([(0, h * i / 10), (w, h * i / 10)], fill=(255, 0, 0) if i == 5 else (150, 150, 255), width=1)
        d.text((w * i / 10 + 2, 2), str(i), fill='red'); d.text((2, h * i / 10 + 2), str(i), fill='blue')
    im.save('/tmp/grid-' + f.split('/')[-1])
