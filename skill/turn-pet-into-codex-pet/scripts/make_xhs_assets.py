#!/usr/bin/env python3
"""Turn Koe green-screen strips into exact-pose Xiaohongshu vertical assets.

The script removes only the green background, keeps the supplied dog pixels,
and lays every frame out on 1080x1440 canvases. It does not synthesize or
redraw Koe.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


CANVAS = (1080, 1440)
INK = "#172033"
MUTED = "#667085"
ACCENT = "#00A870"
MINT = "#DDF8EC"
CREAM = "#F7F5EF"
WHITE = "#FFFFFF"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        Path("C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf" if bold else "C:/Windows/Fonts/simsun.ttc"),
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default(size=size)


def chroma_key(image: Image.Image) -> Image.Image:
    """Remove vivid green while retaining and de-spilling fine white fur."""
    rgba = image.convert("RGBA")
    keyed: list[tuple[int, int, int, int]] = []
    for red, green, blue, alpha in rgba.getdata():
        dominance = green - max(red, blue)
        if green >= 105 and dominance >= 42:
            keyed.append((0, 0, 0, 0))
            continue
        if green >= 95 and dominance > 10:
            edge_alpha = round(alpha * (42 - dominance) / 32)
            edge_green = min(green, max(red, blue) + 8)
            keyed.append((red, edge_green, blue, max(0, min(255, edge_alpha))))
            continue
        if dominance > 5:
            green = min(green, max(red, blue) + 8)
        keyed.append((red, green, blue, alpha))
    rgba.putdata(keyed)
    return rgba


def visible_bbox(image: Image.Image, threshold: int = 10) -> tuple[int, int, int, int] | None:
    mask = image.getchannel("A").point(lambda value: 255 if value > threshold else 0)
    return mask.getbbox()


def crop_visible(image: Image.Image, padding: int = 8) -> Image.Image:
    bbox = visible_bbox(image)
    if bbox is None:
        raise ValueError("green-screen extraction produced an empty frame")
    left = max(0, bbox[0] - padding)
    top = max(0, bbox[1] - padding)
    right = min(image.width, bbox[2] + padding)
    bottom = min(image.height, bbox[3] + padding)
    return image.crop((left, top, right, bottom))


def extract_strip(path: Path, count: int) -> list[Image.Image]:
    strip = Image.open(path).convert("RGBA")
    frames: list[Image.Image] = []
    for index in range(count):
        left = round(index * strip.width / count)
        right = round((index + 1) * strip.width / count)
        frames.append(crop_visible(chroma_key(strip.crop((left, 0, right, strip.height)))))
    return frames


def extract_single(path: Path) -> Image.Image:
    return crop_visible(chroma_key(Image.open(path).convert("RGBA")))


def fit_sprite(sprite: Image.Image, width: int, height: int) -> Image.Image:
    scale = min(width / sprite.width, height / sprite.height)
    size = (max(1, round(sprite.width * scale)), max(1, round(sprite.height * scale)))
    return sprite.resize(size, Image.Resampling.LANCZOS)


def paste_sprite(
    canvas: Image.Image,
    sprite: Image.Image,
    box: tuple[int, int, int, int],
    shadow: bool = True,
) -> None:
    left, top, right, bottom = box
    fitted = fit_sprite(sprite, right - left, bottom - top)
    x = left + (right - left - fitted.width) // 2
    y = bottom - fitted.height
    if shadow:
        alpha = fitted.getchannel("A")
        shadow_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        shadow_mask = Image.new("L", canvas.size, 0)
        shadow_mask.paste(alpha, (x + 8, y + 14))
        shadow_mask = shadow_mask.filter(ImageFilter.GaussianBlur(12))
        shadow_layer.paste((13, 28, 48, 70), (0, 0, canvas.width, canvas.height), shadow_mask)
        canvas.alpha_composite(shadow_layer)
    canvas.alpha_composite(fitted, (x, y))


def rounded_card(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    fill: str = WHITE,
    outline: str = "#E6EAF0",
    radius: int = 32,
) -> None:
    draw = ImageDraw.Draw(canvas)
    left, top, right, bottom = box
    draw.rounded_rectangle((left + 4, top + 10, right + 4, bottom + 10), radius, fill="#D9E2EA")
    draw.rounded_rectangle(box, radius, fill=fill, outline=outline, width=2)


def header(canvas: Image.Image, title: str, subtitle: str, sequence: str) -> None:
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((60, 54, 250, 104), 25, fill=MINT)
    draw.text((84, 64), sequence, fill=ACCENT, font=font(25, bold=True))
    draw.text((60, 132), title, fill=INK, font=font(62, bold=True))
    draw.text((62, 211), subtitle, fill=MUTED, font=font(27))


def footer(canvas: Image.Image, text: str = "Koe · Codex 桌面宠物") -> None:
    draw = ImageDraw.Draw(canvas)
    width = draw.textbbox((0, 0), text, font=font(24))[2]
    draw.text(((CANVAS[0] - width) // 2, 1385), text, fill="#98A2B3", font=font(24))


def make_grid(
    frames: list[Image.Image],
    output: Path,
    title: str,
    subtitle: str,
    sequence: str,
) -> None:
    canvas = Image.new("RGBA", CANVAS, CREAM)
    if len(frames) == 6:
        columns, rows = 2, 3
        x_positions = [60, 558]
        y_positions = [290, 640, 990]
        card_width, card_height = 462, 310
    elif len(frames) == 4:
        columns, rows = 2, 2
        x_positions = [60, 558]
        y_positions = [300, 800]
        card_width, card_height = 462, 450
    else:
        raise ValueError("grid supports four or six frames")

    header(canvas, title, subtitle, sequence)
    draw = ImageDraw.Draw(canvas)
    for index, sprite in enumerate(frames):
        row, column = divmod(index, columns)
        if row >= rows:
            break
        box = (
            x_positions[column],
            y_positions[row],
            x_positions[column] + card_width,
            y_positions[row] + card_height,
        )
        fill = WHITE if index % 2 == 0 else "#EEF8F4"
        rounded_card(canvas, box, fill=fill)
        draw.rounded_rectangle((box[0] + 18, box[1] + 16, box[0] + 72, box[1] + 52), 18, fill=INK)
        draw.text((box[0] + 30, box[1] + 19), f"{index + 1:02d}", fill=WHITE, font=font(18, bold=True))
        paste_sprite(canvas, sprite, (box[0] + 34, box[1] + 34, box[2] - 34, box[3] - 20))

    footer(canvas)
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output, quality=96)


def make_cover(
    canonical: Image.Image,
    groups: list[list[Image.Image]],
    output: Path,
) -> None:
    canvas = Image.new("RGBA", CANVAS, "#111827")
    draw = ImageDraw.Draw(canvas)
    draw.ellipse((710, -120, 1210, 380), fill="#0E7C63")
    draw.ellipse((-190, 930, 390, 1510), fill="#1F6F8B")
    draw.rounded_rectangle((60, 58, 410, 112), 27, fill="#C9F7E7")
    draw.text((84, 69), "CODEX DESKTOP PET", fill="#087A59", font=font(23, bold=True))
    draw.text((58, 156), "我把我的狗", fill=WHITE, font=font(88, bold=True))
    draw.text((58, 258), "做成了 Codex 宠物", fill="#71E6B5", font=font(76, bold=True))
    draw.text((62, 358), "Koe 会点击互动、跟随鼠标，也会提醒我收任务", fill="#CFD8E5", font=font(28))

    draw.rounded_rectangle((70, 456, 1010, 1132), 54, fill="#F7F5EF")
    draw.rounded_rectangle((90, 480, 990, 1112), 44, outline="#BDEFD9", width=3)
    paste_sprite(canvas, canonical, (225, 470, 850, 1090), shadow=True)

    mini = [groups[0][0], groups[1][2], groups[2][4], groups[3][1]]
    centers = [(108, 1112), (342, 1172), (706, 1172), (940, 1112)]
    for index, (sprite, (center_x, center_y)) in enumerate(zip(mini, centers)):
        draw.ellipse((center_x - 98, center_y - 98, center_x + 98, center_y + 98), fill=WHITE)
        draw.ellipse(
            (center_x - 98, center_y - 98, center_x + 98, center_y + 98),
            outline="#71E6B5" if index % 2 == 0 else "#8FC9F0",
            width=5,
        )
        paste_sprite(canvas, sprite, (center_x - 78, center_y - 78, center_x + 78, center_y + 75), shadow=False)

    tags = ["点击", "拖动", "睡觉", "跟随鼠标", "任务提醒"]
    x = 78
    for tag in tags:
        tag_font = font(24, bold=True)
        width = draw.textbbox((0, 0), tag, font=tag_font)[2] + 42
        draw.rounded_rectangle((x, 1320, x + width, 1370), 25, fill="#263348")
        draw.text((x + 21, 1329), tag, fill=WHITE, font=tag_font)
        x += width + 14

    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output, quality=96)


def make_design_board(
    canonical: Image.Image,
    groups: list[list[Image.Image]],
    output: Path,
) -> None:
    canvas = Image.new("RGBA", CANVAS, CREAM)
    header(canvas, "Koe 的形象设计", "先锁定真实特征，再展开动作", "DESIGN")
    draw = ImageDraw.Draw(canvas)

    rounded_card(canvas, (60, 295, 1020, 895), fill="#ECF8F3", radius=42)
    draw.rounded_rectangle((92, 330, 552, 854), 34, fill="#152238")
    paste_sprite(canvas, canonical, (120, 350, 525, 825), shadow=True)
    draw.rounded_rectangle((125, 785, 315, 830), 22, fill="#71E6B5")
    draw.text((151, 793), "主人确认形象", fill="#0C5A43", font=font(21, bold=True))

    features = [
        ("01", "白色蓬松比熊", "保留真实毛感"),
        ("02", "圆脸和小黑眼", "脸部比例固定"),
        ("03", "紧凑小体型", "腿和卷尾一致"),
        ("04", "无项圈、无衣服", "全程作为禁项"),
    ]
    y = 338
    for number, title, detail in features:
        draw.rounded_rectangle((590, y, 982, y + 108), 24, fill=WHITE)
        draw.rounded_rectangle((608, y + 26, 660, y + 78), 19, fill=INK)
        draw.text((619, y + 37), number, fill=WHITE, font=font(17, bold=True))
        draw.text((680, y + 20), title, fill=INK, font=font(28, bold=True))
        draw.text((680, y + 61), detail, fill=MUTED, font=font(21))
        y += 124

    draw.text((60, 940), "同一个 Koe，延展出不同状态", fill=INK, font=font(38, bold=True))
    mini = [groups[0][0], groups[1][2], groups[2][4], groups[3][1]]
    for index, sprite in enumerate(mini):
        left = 60 + index * 246
        box = (left, 1005, left + 216, 1288)
        rounded_card(canvas, box, fill=WHITE, radius=26)
        paste_sprite(canvas, sprite, (left + 20, 1028, left + 196, 1264), shadow=False)
    footer(canvas, "确认后锁定脸、体型、尾巴与禁项")
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output, quality=96)


def make_process_board(
    groups: list[list[Image.Image]],
    output: Path,
) -> None:
    canvas = Image.new("RGBA", CANVAS, CREAM)
    header(canvas, "从照片到 Codex 宠物", "这套流程也能换成你家的猫狗", "PROCESS")
    draw = ImageDraw.Draw(canvas)
    steps = [
        ("01", "整理照片和短视频", "正脸、全身、背面、趴睡；没有侧面照也能用转头视频补。"),
        ("02", "做一张全身基准图", "先只解决身份、比例与禁项，不急着做动画。"),
        ("03", "对照全部材料找偏差", "可让另一个 Agent 独立挑错，主人保留最终决定权。"),
        ("04", "主人确认后锁定", "后续每组动作都引用同一张基准图，不再重设计。"),
        ("05", "生成动作与 16 个方向", "点击、拖动、睡觉、任务状态和鼠标跟随逐项制作。"),
        ("06", "组装、验证并安装", "输出 8×11 透明图集、pet.json、GIF 与开源 Skill。"),
    ]
    y = 292
    sprites = [groups[0][0], groups[1][1], groups[2][2], groups[3][1], groups[1][4], groups[2][5]]
    for index, ((number, title, detail), sprite) in enumerate(zip(steps, sprites)):
        fill = WHITE if index % 2 == 0 else "#EAF8F2"
        draw.rounded_rectangle((60, y, 1020, y + 156), 30, fill=fill, outline="#DDE5EC", width=2)
        draw.rounded_rectangle((84, y + 34, 150, y + 100), 24, fill=INK)
        draw.text((99, y + 48), number, fill=WHITE, font=font(22, bold=True))
        draw.text((178, y + 24), title, fill=INK, font=font(30, bold=True))
        draw.text((178, y + 72), detail, fill=MUTED, font=font(20))
        paste_sprite(canvas, sprite, (866, y + 14, 996, y + 142), shadow=False)
        if index < len(steps) - 1:
            draw.line((112, y + 156, 112, y + 176), fill="#71E6B5", width=6)
        y += 174
    footer(canvas, "公开仓库不包含原始宠物照片和视频")
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output, quality=96)


def make_interaction_board(
    groups: list[list[Image.Image]],
    output: Path,
) -> None:
    canvas = Image.new("RGBA", CANVAS, CREAM)
    header(canvas, "Koe 在 Codex 里会做什么", "动作会跟随鼠标、操作和任务状态切换", "INTERACTIONS")
    draw = ImageDraw.Draw(canvas)
    cards = [
        ("点击", "抬起前爪回应", groups[1][4]),
        ("拖动", "向左或向右小跑", groups[0][5]),
        ("空闲", "眨眼、闭眼打盹", groups[1][1]),
        ("跟随鼠标", "转头看向 16 个方向", groups[3][1]),
        ("Codex 工作中", "保持专注的小动作", groups[2][2]),
        ("任务完成", "开心提醒我回来查看", groups[2][5]),
    ]
    x_positions = [60, 558]
    y_positions = [300, 650, 1000]
    for index, (title, detail, sprite) in enumerate(cards):
        row, column = divmod(index, 2)
        left, top = x_positions[column], y_positions[row]
        box = (left, top, left + 462, top + 310)
        fill = WHITE if index % 2 == 0 else "#EAF8F2"
        rounded_card(canvas, box, fill=fill)
        draw.text((left + 24, top + 20), title, fill=INK, font=font(29, bold=True))
        draw.text((left + 24, top + 63), detail, fill=MUTED, font=font(19))
        paste_sprite(canvas, sprite, (left + 80, top + 86, left + 382, top + 292), shadow=False)
    footer(canvas)
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output, quality=96)


def checkerboard(size: tuple[int, int], tile: int = 18) -> Image.Image:
    board = Image.new("RGBA", size, "#F3F4F6")
    draw = ImageDraw.Draw(board)
    for y in range(0, size[1], tile):
        for x in range(0, size[0], tile):
            if (x // tile + y // tile) % 2:
                draw.rectangle((x, y, x + tile - 1, y + tile - 1), fill="#DCE1E7")
    return board


def make_atlas_board(atlas_path: Path, output: Path) -> None:
    atlas = Image.open(atlas_path).convert("RGBA")
    canvas = Image.new("RGBA", CANVAS, CREAM)
    header(canvas, "Codex Pet v2 图集", "88 个格子里装下动作和视线方向", "SPRITESHEET")
    draw = ImageDraw.Draw(canvas)
    rounded_card(canvas, (48, 290, 1032, 1325), fill=WHITE, radius=36)

    scaled = fit_sprite(atlas, 620, 930)
    board = checkerboard(scaled.size)
    board.alpha_composite(scaled)
    canvas.alpha_composite(board, (82, 340))
    draw.rectangle((82, 340, 82 + scaled.width, 340 + scaled.height), outline="#AEB8C5", width=3)
    for column in range(1, 8):
        x = 82 + round(column * scaled.width / 8)
        draw.line((x, 340, x, 340 + scaled.height), fill="#FFFFFF80", width=1)
    for row in range(1, 11):
        y = 340 + round(row * scaled.height / 11)
        draw.line((82, y, 82 + scaled.width, y), fill="#FFFFFF80", width=1)

    draw.text((750, 355), "8 列 × 11 行", fill=INK, font=font(31, bold=True))
    draw.text((750, 405), "每格 192 × 208", fill=MUTED, font=font(22))
    labels = [
        ("0–8 行", "点击、拖动、空闲\n任务状态等动作"),
        ("9–10 行", "16 个鼠标\n跟随方向"),
        ("最终文件", "1536 × 2288\n透明 WebP"),
        ("技术检查", "尺寸、透明度、\n帧数、绿边"),
    ]
    y = 500
    for title, detail in labels:
        draw.rounded_rectangle((736, y, 996, y + 150), 24, fill="#EAF8F2")
        draw.text((758, y + 18), title, fill=ACCENT, font=font(25, bold=True))
        draw.multiline_text((758, y + 58), detail, fill=INK, font=font(20), spacing=8)
        y += 174
    footer(canvas, "spriteVersionNumber: 2")
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output, quality=96)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--atlas", type=Path)
    args = parser.parse_args()

    group_specs = [
        ("strip-01.png", 6, "Koe 动作组 01", "六个连续动作，竖版完整保留", "ACTION SET 01"),
        ("strip-02.png", 6, "Koe 动作组 02", "表情和抬爪动作一页看全", "ACTION SET 02"),
        ("strip-03.png", 6, "Koe 动作组 03", "适合展示动画帧与身份一致性", "ACTION SET 03"),
        ("strip-04.png", 4, "Koe 四向观察", "抬头、侧看、低头与回望", "LOOK DIRECTIONS"),
    ]
    groups: list[list[Image.Image]] = []
    for index, (name, count, title, subtitle, sequence) in enumerate(group_specs, start=1):
        frames = extract_strip(args.input_dir / name, count)
        groups.append(frames)
        make_grid(
            frames,
            args.output_dir / f"{index + 1:02d}-vertical-action-set-{index:02d}.png",
            title,
            subtitle,
            sequence,
        )

    canonical = extract_single(args.input_dir / "koe-approved-canonical.png")
    make_cover(canonical, groups, args.output_dir / "01-cover.png")
    make_design_board(canonical, groups, args.output_dir / "06-design-board.png")
    make_process_board(groups, args.output_dir / "07-process-board.png")
    make_interaction_board(groups, args.output_dir / "08-interactions.png")
    if args.atlas:
        make_atlas_board(args.atlas, args.output_dir / "09-atlas-structure.png")
    count = 9 if args.atlas else 8
    print(f"Created {count} Xiaohongshu assets in {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
