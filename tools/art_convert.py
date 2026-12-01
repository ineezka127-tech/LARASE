#!/usr/bin/env python3
"""🎨 챗지피티 등으로 그린 그림을 앱에 맞는 도트 그림으로 바꿔요.

  art/raw/<종류>/<그림 id>.png   (원본: 아무 크기, 흰 배경이어도 돼요)
      ↓  python3 tools/art_convert.py
  art/<종류>/<그림 id>.png       (배경 지우기 → 자르기 → 작은 도트로 줄이기 → 색 정리 → 테두리)
  art/manifest.json             (앱이 쓸 수 있는 그림 목록)

종류별 크기는 SIZES 에서 정해요. 새 종류를 넣으면 앱 코드에서 artUrl('<그림 id>')로 쓸 수 있어요.
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / 'art' / 'raw'
OUT = ROOT / 'art'
INK = (43, 32, 51, 255)   # 아바타와 같은 테두리 색
# 종류 → (그림 id 앞글자 → 칸 수). 보스는 더 크게.
SIZES = {'monsters': {'b_': 48, '': 32}, 'pets': {'': 16}, 'items': {'': 24}}
COLORS = 24               # 그림 하나에 쓰는 색 수 (적을수록 옛날 게임 느낌)


def size_for(kind, gid):
    table = SIZES.get(kind, {'': 32})
    for prefix, n in sorted(table.items(), key=lambda kv: -len(kv[0])):
        if gid.startswith(prefix):
            return n
    return 32


def remove_background(im):
    """투명 배경이면 그대로, 아니면 가장자리와 이어진 배경색을 지워요."""
    im = im.convert('RGBA')
    px = im.load()
    w, h = im.size
    if any(px[x, y][3] < 10 for x, y in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]):
        return im
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    bg = tuple(sum(c[i] for c in corners) // 4 for i in range(3))
    near = lambda c: sum((c[i] - bg[i]) ** 2 for i in range(3)) < 40 ** 2
    seen = bytearray(w * h)
    stack = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while stack:
        x, y = stack.pop()
        i = y * w + x
        if seen[i]:
            continue
        seen[i] = 1
        if not near(px[x, y]):
            continue
        px[x, y] = (0, 0, 0, 0)
        if x > 0: stack.append((x - 1, y))
        if x < w - 1: stack.append((x + 1, y))
        if y > 0: stack.append((x, y - 1))
        if y < h - 1: stack.append((x, y + 1))
    return im


def to_pixel(im, n):
    bbox = im.getchannel('A').point(lambda a: 255 if a > 40 else 0).getbbox()
    if not bbox:
        raise ValueError('그림이 비어 있어요')
    im = im.crop(bbox)
    inner = n - 2   # 테두리 자리
    scale = inner / max(im.size)
    small = im.resize((max(1, round(im.size[0] * scale)), max(1, round(im.size[1] * scale))), Image.BOX)
    # 색 정리 (투명은 따로)
    alpha = small.getchannel('A').point(lambda a: 255 if a >= 128 else 0)
    rgb = small.convert('RGB').quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT).convert('RGBA')
    rgb.putalpha(alpha)
    canvas = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    canvas.paste(rgb, ((n - rgb.size[0]) // 2, n - 1 - rgb.size[1]))   # 바닥에 맞춰 세워요
    # 둘레에 진한 테두리
    px = canvas.load()
    solid = [[px[x, y][3] > 0 for x in range(n)] for y in range(n)]
    for y in range(n):
        for x in range(n):
            if not solid[y][x] and any(0 <= x + dx < n and 0 <= y + dy < n and solid[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = INK
    return canvas


def main():
    manifest_path = OUT / 'manifest.json'
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    done, failed = [], []
    for f in sorted(RAW.glob('*/*')):
        if f.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp'):
            continue
        kind, gid = f.parent.name, f.stem.lower().replace('-', '_').replace(' ', '_')
        try:
            n = size_for(kind, gid)
            pic = to_pixel(remove_background(Image.open(f)), n)
            (OUT / kind).mkdir(exist_ok=True)
            pic.save(OUT / kind / f'{gid}.png')
            manifest[gid] = f'{kind}/{gid}.png'
            done.append(f'{kind}/{gid} ({n}×{n})')
        except Exception as e:   # 한 장이 망가져도 나머지는 계속
            failed.append(f'{f.relative_to(RAW)}: {e}')
    manifest_path.write_text(json.dumps(dict(sorted(manifest.items())), ensure_ascii=False, indent=1) + '\n')
    print('바꾼 그림:', *done, sep='\n  ') if done else print('바꿀 그림이 없어요 (art/raw/<종류>/ 에 넣어 주세요)')
    if failed:
        print('실패:', *failed, sep='\n  ')
        sys.exit(1)


if __name__ == '__main__':
    main()
