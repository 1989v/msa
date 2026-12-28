#!/usr/bin/env python3
"""생성 원본 → 배경 제거(선택) → 알파 crop → padding → 정사각 리사이즈 → PNG.

  한 장:  python3 process_asset.py --in assets/generated/raw/x.png --out assets/generated/processed/x.png [--size 512] [--pad 0.06] [--no-rembg]
  클립:   python3 process_asset.py --clip assets/generated/raw/robot_idle --out assets/characters/robot/idle [--anchor foot|canvas]

움직이는 그림은 반드시 --clip 으로 한 번에 넣는다. 한 장씩 처리하면 프레임마다 자르는 범위가 달라 몸 크기와 발 위치가 흔들린다.

의존성: Pillow (필수), rembg (선택 — 없으면 알파가 이미 있는 이미지만 처리한다).
골격 — 실연동 미검증(2026-09-15).
"""
import argparse, sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit('Pillow 가 없다: pip install pillow')


def remove_background(img: 'Image.Image') -> 'Image.Image':
    try:
        from rembg import remove  # type: ignore
    except ImportError:
        sys.exit('알파 채널이 없고 rembg 도 없다: pip install rembg (로컬 실행, 유료 API 아님) 또는 --no-rembg 로 알파 있는 원본을 넣는다')
    return remove(img).convert('RGBA')


def has_alpha(img: 'Image.Image') -> bool:
    if img.mode != 'RGBA':
        return False
    lo, hi = img.getchannel('A').getextrema()
    return lo < 250


def load(path: Path, no_rembg: bool) -> 'Image.Image':
    img = Image.open(path).convert('RGBA')
    if not has_alpha(img):
        if no_rembg:
            sys.exit(f'{path}: 알파가 없는데 --no-rembg 다. 배경 제거를 먼저 하라')
        img = remove_background(img)
    return img


def opaque_box(img: 'Image.Image', name) -> tuple:
    box = img.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    if not box:
        sys.exit(f'{name}: 알파가 전부 투명 — 빈 그림')
    return box


def foot_point(img: 'Image.Image', box: tuple) -> tuple:
    """맨 아래 8% 띠에서 그림이 있는 범위의 가운데 = 발 기준점."""
    l, t, r, b = box
    top = b - max(1, round((b - t) * 0.08))
    band = img.crop((l, top, r, b)).getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    return l + (band[0] + band[2]) / 2, b


def process_clip(src: Path, dst: Path, size: int, pad: float, anchor: str, no_rembg: bool):
    files = sorted(p for p in src.iterdir() if p.suffix.lower() == '.png')
    if not files:
        sys.exit(f'{src} 에 PNG 가 없다')
    frames = [load(f, no_rembg) for f in files]
    if len({f.size for f in frames}) > 1:
        sys.exit('원본 프레임의 크기가 제각각이다 — 같은 해상도로 다시 생성한다')
    boxes = [opaque_box(img, f) for img, f in zip(frames, files)]
    if anchor == 'foot':
        feet = [foot_point(img, box) for img, box in zip(frames, boxes)]
    else:
        feet = [(frames[0].width / 2, max(b[3] for b in boxes))] * len(frames)

    half = max(max(x - l, r - x) for (l, _, r, _), (x, _) in zip(boxes, feet))
    up = max(y - t for (_, t, _, _), (_, y) in zip(boxes, feet))
    side = round(max(half * 2, up) * (1 + pad * 2))   # 배율은 클립 전체에 하나
    dst.mkdir(parents=True, exist_ok=True)
    for f, img, box, (x, y) in zip(files, frames, boxes, feet):
        canvas = Image.new('RGBA', (side, side), (0, 0, 0, 0))
        canvas.paste(img.crop(box), (round(side / 2 - (x - box[0])), round(side * (1 - pad) - (y - box[1]))))
        canvas.resize((size, size), Image.LANCZOS).save(dst / f.name, 'PNG', optimize=True)
        print(f'{dst / f.name}  그림 높이 {round((box[3] - box[1]) * size / side)}px')
    print(f'{len(files)} 프레임 · 발 기준점 ({size // 2}, {round(size * (1 - pad))})')


def main():
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument('--in', dest='src')
    src.add_argument('--clip', help='한 동작의 프레임 폴더. --out 도 폴더')
    ap.add_argument('--out', dest='dst', required=True)
    ap.add_argument('--anchor', choices=('foot', 'canvas'), default='foot',
                    help='foot: 프레임마다 발을 찾아 맞춘다 / canvas: 원본 배치를 그대로 둔다(걷기·점프처럼 발이 움직이는 클립)')
    ap.add_argument('--size', type=int, default=512)
    ap.add_argument('--pad', type=float, default=0.06, help='한 변 대비 여백 비율')
    ap.add_argument('--no-rembg', action='store_true')
    a = ap.parse_args()

    if a.clip:
        return process_clip(Path(a.clip), Path(a.dst), a.size, a.pad, a.anchor, a.no_rembg)

    img = load(Path(a.src), a.no_rembg)
    img = img.crop(opaque_box(img, a.src))

    side = int(max(img.size) * (1 + a.pad * 2))
    canvas = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    canvas.paste(img, ((side - img.width) // 2, side - img.height - int(side * a.pad)))  # 발을 아래 여백선에 맞춘다
    canvas = canvas.resize((a.size, a.size), Image.LANCZOS)

    Path(a.dst).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(a.dst, 'PNG', optimize=True)
    print(a.dst)


if __name__ == '__main__':
    main()
