#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从宠物精灵图生成发布用的图片素材（图标 / README 动图 / 横幅）。

用法（项目根目录下）:

    python tools/make_assets.py                # 默认处理 pets/dandu
    python tools/make_assets.py --pet my_pet   # 换成别的宠物

产物:

    assets/icon.ico           exe 与窗口图标（16~256 多尺寸）
    assets/icon.png           512px 透明 PNG（做头像/图标用）
    docs/images/pet.png       透明立绘（README 用）
    docs/images/demo.gif      idle + walk 循环动图（README 用）
    docs/images/banner.png    1280x420 仓库横幅 / GitHub social preview

依赖：Pillow（`python -m pip install pillow`）。只读精灵图，不修改任何素材。
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, 'assets')
IMAGES_DIR = os.path.join(ROOT, 'docs', 'images')

GIF_BG = (246, 239, 230)          # 暖白，动图背景
GIF_SCALE = 2                     # 动图放大倍数
BANNER_SIZE = (1280, 420)
BANNER_TOP = (255, 246, 236)
BANNER_BOTTOM = (255, 224, 198)
TEXT_DARK = (58, 42, 30)
TEXT_SOFT = (138, 106, 82)

FONT_CANDIDATES = [
    r'C:\Windows\Fonts\msyhbd.ttc',
    r'C:\Windows\Fonts\msyh.ttc',
    r'C:\Windows\Fonts\seguiemj.ttf',
    r'C:\Windows\Fonts\segoeuib.ttf',
]


def load_font(size, bold=False):
    cands = FONT_CANDIDATES if bold else FONT_CANDIDATES[1:]
    for path in cands:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def load_pet(pet_id):
    pet_dir = os.path.join(ROOT, 'pets', pet_id)
    manifest = os.path.join(pet_dir, 'pet.json')
    if not os.path.isfile(manifest):
        sys.exit('找不到 %s' % manifest)
    with open(manifest, 'r', encoding='utf-8') as f:
        cfg = json.load(f)
    sheet_path = os.path.join(pet_dir, cfg.get('spritesheetPath', 'spritesheet.webp'))
    sheet = Image.open(sheet_path).convert('RGBA')
    return cfg, sheet


def frame_box(cfg, row, col):
    frame = cfg.get('frame', {})
    w, h = frame.get('width', 192), frame.get('height', 208)
    return (col * w, row * h, col * w + w, row * h + h)


def animation_frames(cfg, sheet, name):
    anim = (cfg.get('animations') or {}).get(name)
    if not anim:
        return []
    out = []
    for i in range(anim.get('count', 0)):
        col = anim.get('startCol', 0) + i
        try:
            out.append(sheet.crop(frame_box(cfg, anim.get('row', 0), col)))
        except Exception:
            continue
    return out


def trim_alpha(img, margin_ratio=0.04):
    """裁掉透明边，留一点呼吸空间，再补成正方形。"""
    box = img.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
    if not box:
        return img
    img = img.crop(box)
    w, h = img.size
    side = int(max(w, h) * (1 + margin_ratio * 2))
    canvas = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    canvas.paste(img, ((side - w) // 2, (side - h) // 2), img)
    return canvas


def make_icon(hero):
    os.makedirs(ASSETS_DIR, exist_ok=True)
    square = trim_alpha(hero)
    png = square.resize((512, 512), Image.LANCZOS)
    png.save(os.path.join(ASSETS_DIR, 'icon.png'))
    ico_sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    square.resize((256, 256), Image.LANCZOS).save(
        os.path.join(ASSETS_DIR, 'icon.ico'), format='ICO', sizes=ico_sizes)
    print('icon  -> assets/icon.ico, assets/icon.png')


def make_pet_png(hero):
    os.makedirs(IMAGES_DIR, exist_ok=True)
    w, h = hero.size
    out = hero.resize((w * 3, h * 3), Image.LANCZOS)
    out.save(os.path.join(IMAGES_DIR, 'pet.png'))
    print('pet   -> docs/images/pet.png (%dx%d)' % out.size)


def make_demo_gif(cfg, sheet):
    os.makedirs(IMAGES_DIR, exist_ok=True)
    seq = []
    for name, hold in (('idle', 1), ('walk', 1)):
        frames = animation_frames(cfg, sheet, name)
        fps = (cfg['animations'][name].get('fps', 8))
        ms = int(1000 / max(1, fps))
        for f in frames:
            seq.append((f.resize((f.width * GIF_SCALE, f.height * GIF_SCALE), Image.LANCZOS), ms))
    if not seq:
        print('warning: 没有可用动画帧，跳过 demo.gif')
        return
    w = max(f.width for f, _ in seq)
    h = max(f.height for f, _ in seq)
    frames, durations = [], []
    for f, ms in seq:
        card = Image.new('RGBA', (w, h), GIF_BG + (255,))
        card.paste(f, ((w - f.width) // 2, h - f.height), f)
        frames.append(card.convert('RGB').quantize(colors=128, method=Image.MEDIANCUT, dither=Image.NONE))
        durations.append(ms)
    out = os.path.join(IMAGES_DIR, 'demo.gif')
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=durations,
                   loop=0, optimize=True, disposal=2)
    print('demo  -> docs/images/demo.gif (%d 帧, %.0f KB)' % (len(frames), os.path.getsize(out) / 1024))


def make_banner(cfg, sheet):
    os.makedirs(IMAGES_DIR, exist_ok=True)
    W, H = BANNER_SIZE
    bg = Image.new('RGB', (W, H), BANNER_BOTTOM)
    draw = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / (H - 1)
        draw.line([(0, y), (W, y)], fill=tuple(
            int(BANNER_TOP[i] + (BANNER_BOTTOM[i] - BANNER_TOP[i]) * t) for i in range(3)))
    # 右下角一枚很淡的大圆，做出层次（高斯模糊防止出现硬边）
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W - 520, H - 460, W + 60, H + 120], fill=(255, 190, 130, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    bg = Image.alpha_composite(bg.convert('RGBA'), glow)
    del draw

    hero = animation_frames(cfg, sheet, 'idle')[:1]
    hero = trim_alpha(hero[0]) if hero else trim_alpha(sheet.crop(frame_box(cfg, 0, 0)))
    target_h = int(H * 0.80)
    hero = hero.resize((int(hero.width * target_h / hero.height), target_h), Image.LANCZOS)
    hero_x = W - hero.width - 70
    hero_y = H - hero.height - 30

    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse(
        [hero_x + 60, hero_y + hero.height - 40, hero_x + hero.width - 60, hero_y + hero.height + 6],
        fill=(150, 100, 60, 70))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    bg = Image.alpha_composite(bg, shadow)
    bg.alpha_composite(hero, (hero_x, hero_y))

    d = ImageDraw.Draw(bg)
    name = cfg.get('displayName', 'Dandu')
    title_font = load_font(96, bold=True)
    sub_font = load_font(34)
    tag_font = load_font(26)
    d.text((78, 108), name, font=title_font, fill=TEXT_DARK + (255,))
    tag = 'Windows 桌面宠物  ·  单文件 exe  ·  开源'
    d.text((84, 232), tag, font=sub_font, fill=TEXT_SOFT + (255,))
    d.text((84, 300), '放一只在桌面，陪你研究、创作、解决难题。', font=tag_font, fill=TEXT_SOFT + (255,))
    out = os.path.join(IMAGES_DIR, 'banner.png')
    bg.convert('RGB').save(out, optimize=True)
    print('banner-> docs/images/banner.png (%dx%d)' % (W, H))


def main():
    ap = argparse.ArgumentParser(description='从精灵图生成图标 / 动图 / 横幅')
    ap.add_argument('--pet', default='dandu', help='宠物 id（pets/<id> 目录名），默认 dandu')
    ap.add_argument('--no-banner', action='store_true', help='跳过横幅（不需要中文字体时）')
    args = ap.parse_args()

    cfg, sheet = load_pet(args.pet)
    hero_frames = animation_frames(cfg, sheet, 'idle')
    hero = hero_frames[0] if hero_frames else sheet.crop(frame_box(cfg, 0, 0))
    make_icon(hero)
    make_pet_png(hero)
    make_demo_gif(cfg, sheet)
    if not args.no_banner:
        make_banner(cfg, sheet)


if __name__ == '__main__':
    main()
