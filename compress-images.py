"""Batch compress all images in dulizhan using Pillow."""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(ROOT, 'images')

MAX_WIDTH = 1600
JPEG_QUALITY = 85
MIN_KB_TO_COMPRESS = 60  # skip already-small files

SKIP_NAMES = {'logo.png', 'logo-icon.png', 'favicon.ico'}

total_before = 0
total_after = 0
compressed = 0
skipped = 0


def format_kb(b):
    return f'{b / 1024:.0f}KB'


def compress_file(path):
    global total_before, total_after, compressed, skipped

    name = os.path.basename(path)
    size_before = os.path.getsize(path)

    if size_before < MIN_KB_TO_COMPRESS * 1024:
        skipped += 1
        print(f'  SKIP (small)  {format_kb(size_before):>8}  {name}')
        return

    if name.lower() in SKIP_NAMES:
        skipped += 1
        print(f'  SKIP (logo)  {format_kb(size_before):>8}  {name}')
        return

    total_before += size_before

    try:
        img = Image.open(path)
        fmt = img.format or 'JPEG'
        w, h = img.size

        # Resize if too wide
        if w > MAX_WIDTH:
            h = round(h * MAX_WIDTH / w)
            w = MAX_WIDTH
            img = img.resize((w, h), Image.LANCZOS)

        # PNG photos → JPEG for massive savings
        if fmt == 'PNG' and img.mode in ('RGB', 'RGBA'):
            if size_before > 200 * 1024:
                if img.mode == 'RGBA':
                    # Flatten to white background
                    bg = Image.new('RGB', img.size, (255, 255, 255))
                    bg.paste(img, mask=img.split()[3])
                    img = bg
                else:
                    img = img.convert('RGB')
                new_name = name.rsplit('.', 1)[0] + '.jpg'
                new_path = os.path.join(os.path.dirname(path), new_name)
                img.save(new_path, 'JPEG', quality=JPEG_QUALITY, optimize=True)
                if new_path != path:
                    os.remove(path)
                path = new_path
            else:
                img.save(path, 'PNG', optimize=True)
        elif fmt == 'JPEG':
            # Convert to RGB (strip alpha if any) and save
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
            img.save(path, 'JPEG', quality=JPEG_QUALITY, optimize=True)
        elif fmt == 'PNG':
            img.save(path, 'PNG', optimize=True)
        else:
            img.save(path, fmt, quality=JPEG_QUALITY, optimize=True)

        size_after = os.path.getsize(path)
        total_after += size_after
        pct = round((1 - size_after / size_before) * 100)
        compressed += 1
        print(f'  OK  {pct:>3}%  {format_kb(size_before):>8} → {format_kb(size_after):>8}  {os.path.basename(path)}')

    except Exception as e:
        print(f'  ERR  {format_kb(size_before):>8}  {name}  ({e})')


print('Batch compressing images...\n')

for root, dirs, files in os.walk(IMG_DIR):
    for f in sorted(files):
        if f.lower().endswith(('.jpg', '.jpeg', '.png')):
            compress_file(os.path.join(root, f))

print(f'\nDone: {compressed} compressed, {skipped} skipped')
if total_before:
    overall = round((1 - total_after / total_before) * 100)
    print(f'   Total: {format_kb(total_before)} → {format_kb(total_after)} (saved {overall}%)')
