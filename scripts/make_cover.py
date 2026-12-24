#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成「手牌上移」创意工坊封面（1024x1024）。

封面卡牌直接用游戏本体 desktop-1.0.jar 里的原版卡框与卡图合成，
不依赖其它模组，突出这是一个通用的手牌位置工具。
"""
import io
import math
import os
import re
import zipfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME_JAR = os.environ.get("GAME_JAR", "D:/STEAM/steamapps/common/SlayTheSpire/desktop-1.0.jar")
OUT_PNG = os.path.join(ROOT, "publish", "cover.png")
OUT_JPG = os.path.join(ROOT, "workshop-ws", "image.jpg")

FONT_CN = "C:/Windows/Fonts/msyhbd.ttc"
FONT_EN = "C:/Windows/Fonts/segoeuib.ttf"
FONT_REG = "C:/Windows/Fonts/msyh.ttc"
W = 1024


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def parse_atlas(text):
    entries = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if (line and not line.startswith(" ")
                and not line.endswith(".png")
                and not any(line.startswith(p) for p in ("size:", "format:", "filter:", "repeat:"))):
            name = line
            props = {}
            i += 1
            while i < len(lines) and lines[i].startswith("  "):
                k, v = lines[i].strip().split(":", 1)
                props[k.strip()] = v.strip()
                i += 1
            entries[name] = props
        else:
            i += 1
    return entries


class VanillaAssets:
    def __init__(self, jar_path):
        self.z = zipfile.ZipFile(jar_path)
        self.cardui = parse_atlas(self.z.read("cardui/cardui.atlas").decode("utf-8", errors="ignore"))
        self.cards = parse_atlas(self.z.read("cards/cards.atlas").decode("utf-8", errors="ignore"))
        self._cache = {}

    def _png(self, path):
        if path not in self._cache:
            self._cache[path] = Image.open(io.BytesIO(self.z.read(path))).convert("RGBA")
        return self._cache[path]

    def region(self, atlas, atlas_png, name):
        entries = self.cardui if atlas == "cardui" else self.cards
        e = entries[name]
        sheet = self._png(atlas_png)
        x, y = map(int, e["xy"].split(","))
        w, h = map(int, e["size"].split(","))
        reg = sheet.crop((x, y, x + w, y + h))
        orig_w, orig_h = map(int, e["orig"].split(","))
        off_x, off_y = map(int, e["offset"].split(","))
        canvas = Image.new("RGBA", (orig_w, orig_h), (0, 0, 0, 0))
        canvas.alpha_composite(reg, (off_x, orig_h - off_y - h))
        return canvas

    def ui(self, name):
        return self.region("cardui", "cardui/cardui.png", name)

    def art(self, name):
        return self.region("cards", "cards/cards.png", name)


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return m


def make_vanilla_card(assets, frame, bg, art, title, cost, card_type, desc_lines):
    """按原版 512 卡面坐标合成一张原版铁甲战士卡牌。"""
    card = assets.ui(bg).copy()
    card.alpha_composite(assets.art(art), (131, 89))
    for layer in (frame, "512/banner_common",
                  "512/common_left", "512/common_center", "512/common_right",
                  "512/card_red_orb"):
        card.alpha_composite(assets.ui(layer))

    d = ImageDraw.Draw(card)
    # 能量费用
    d.text((125, 65), str(cost), font=font(FONT_CN, 40),
           fill=(255, 245, 220, 255), anchor="mm", stroke_width=4, stroke_fill=(70, 35, 20, 255))
    # 卡牌名
    d.text((256, 96), title, font=font(FONT_CN, 34),
           fill=(255, 244, 220, 255), anchor="mm", stroke_width=4, stroke_fill=(45, 30, 20, 255))
    # 类型
    d.text((256, 278), card_type, font=font(FONT_CN, 22),
           fill=(255, 247, 232, 255), anchor="mm", stroke_width=3, stroke_fill=(60, 40, 25, 255))
    # 描述
    fd = font(FONT_CN, 24)
    for i, line in enumerate(desc_lines):
        d.text((256, 332 + i * 34), line, font=fd, fill=(28, 22, 16, 255), anchor="mm")

    # 裁到卡牌有效区域，保留完整底边；这是封面展示的基础
    bbox = card.getbbox()
    if bbox:
        card = card.crop(bbox)
    return card


def gradient_bg():
    img = Image.new("RGB", (W, W), (7, 12, 19))
    px = img.load()
    for y in range(W):
        t = y / (W - 1)
        top = (18, 31, 45)
        bot = (4, 8, 13)
        for x in range(W):
            px[x, y] = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((170, 30, 854, 610), fill=(238, 200, 118, 30))
    glow = glow.filter(ImageFilter.GaussianBlur(110))
    return Image.alpha_composite(img.convert("RGBA"), glow)


def paste_card(canvas, card, center, angle, scale=1.0):
    if scale != 1.0:
        card = card.resize((int(card.width * scale), int(card.height * scale)), Image.LANCZOS)
    rotated = card.rotate(angle, expand=True, resample=Image.BICUBIC)
    x = int(center[0] - rotated.width / 2)
    y = int(center[1] - rotated.height / 2)
    shadow = Image.new("RGBA", rotated.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 135), (0, 0), rotated.getchannel("A"))
    shadow = shadow.filter(ImageFilter.GaussianBlur(16))
    canvas.alpha_composite(shadow, (x + 8, y + 18))
    canvas.alpha_composite(rotated, (x, y))


def draw_arrow(draw, cx, cy, size, color=(242, 202, 116, 255)):
    w = size * 0.62
    h = size
    pts = [
        (cx, cy - h * 0.5),
        (cx + w * 0.72, cy - h * 0.02),
        (cx + w * 0.22, cy - h * 0.02),
        (cx + w * 0.22, cy + h * 0.5),
        (cx - w * 0.22, cy + h * 0.5),
        (cx - w * 0.22, cy - h * 0.02),
        (cx - w * 0.72, cy - h * 0.02),
    ]
    draw.polygon(pts, fill=color)


def main():
    assets = VanillaAssets(GAME_JAR)
    canvas = gradient_bg()
    draw = ImageDraw.Draw(canvas)

    for i in range(70):
        x = (i * 149 + 73) % W
        y = (i * 83 + 41) % 610
        r = 1 + (i % 3)
        a = 24 + (i * 17) % 44
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(238, 204, 134, a))

    # 原版铁甲战士三张牌：防御 / 打击 / 重击
    defend = make_vanilla_card(assets, "512/frame_skill_common", "512/bg_skill_red",
                               "red/skill/defend", "防御", 1, "技能", ["获得 5 点格挡。"])
    strike = make_vanilla_card(assets, "512/frame_attack_common", "512/bg_attack_red",
                               "red/attack/strike", "打击", 1, "攻击", ["造成 6 点伤害。"])
    bash = make_vanilla_card(assets, "512/frame_attack_common", "512/bg_attack_red",
                             "red/attack/bash", "重击", 2, "攻击", ["造成 8 点伤害。", "给予 2 层易伤。"])

    # 扇形三张手牌，牌底全部位于展示区内
    paste_card(canvas, strike, (512, 300), 0, 1.05)
    paste_card(canvas, defend, (352, 340), 11, 0.98)
    paste_card(canvas, bash, (672, 340), -11, 0.98)
    draw = ImageDraw.Draw(canvas)

    draw_arrow(draw, 512, 548, 66)
    draw.line((392, 548, 454, 548), fill=(242, 202, 116, 190), width=4)
    draw.line((570, 548, 632, 548), fill=(242, 202, 116, 190), width=4)

    draw.text((512, 640), "手牌上移", font=font(FONT_CN, 104),
              fill=(247, 214, 144), anchor="mm", stroke_width=2, stroke_fill=(60, 42, 22))
    draw.text((512, 722), "Hand Lift", font=font(FONT_EN, 42),
              fill=(198, 206, 214), anchor="mm")

    line_font = font(FONT_REG, 31)
    draw.text((512, 790), "战斗内抬高全部手牌 · 卡牌底部与说明完整露出", font=line_font,
              fill=(230, 235, 240), anchor="mm")
    draw.text((512, 836), "原版与模组卡牌通用 · 保留扇形布局与悬停操作", font=line_font,
              fill=(230, 235, 240), anchor="mm")
    draw.text((512, 916), "适配 12-18-2022 · 需要 BaseMod", font=font(FONT_REG, 25),
              fill=(142, 152, 164), anchor="mm")

    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
    os.makedirs(os.path.dirname(OUT_JPG), exist_ok=True)
    canvas.convert("RGB").save(OUT_PNG, optimize=True)
    canvas.convert("RGB").save(OUT_JPG, quality=92, subsampling=0)
    print("saved", OUT_PNG, OUT_JPG)


if __name__ == "__main__":
    main()
