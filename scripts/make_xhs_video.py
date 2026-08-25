#!/usr/bin/env python3
"""Create a vertical Xiaohongshu MP4 from Koe's verified animation GIFs."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageSequence


WIDTH = 1080
HEIGHT = 1440
FPS = 15
CREAM = "#F7F5EF"
INK = "#172033"
MUTED = "#667085"
ACCENT = "#00A870"
MINT = "#DDF8EC"
WHITE = "#FFFFFF"
WINDOW = "#111827"
ROW_DURATIONS = {
    "idle": [280, 110, 110, 140, 140, 320],
    "running-right": [120, 120, 120, 120, 120, 120, 120, 220],
    "running-left": [120, 120, 120, 120, 120, 120, 120, 220],
    "waving": [140, 140, 140, 280],
    "jumping": [140, 140, 140, 140, 280],
    "failed": [140, 140, 140, 140, 140, 140, 140, 240],
    "waiting": [150, 150, 150, 150, 150, 260],
    "running": [120, 120, 120, 120, 120, 220],
    "review": [150, 150, 150, 150, 150, 280],
}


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


def load_gif(path: Path) -> list[Image.Image]:
    image = Image.open(path)
    return [frame.convert("RGBA") for frame in ImageSequence.Iterator(image)]


def rebuild_demo_gifs(atlas_path: Path, output_dir: Path) -> None:
    """Extract every standard animation from the final despilled atlas."""
    atlas = Image.open(atlas_path).convert("RGBA")
    if atlas.size != (1536, 2288):
        raise ValueError(f"unexpected atlas size: {atlas.size}")
    output_dir.mkdir(parents=True, exist_ok=True)
    for row, (state, durations) in enumerate(ROW_DURATIONS.items()):
        frames = [
            atlas.crop((column * 192, row * 208, (column + 1) * 192, (row + 1) * 208))
            for column in range(len(durations))
        ]
        frames[0].save(
            output_dir / f"{state}.gif",
            save_all=True,
            append_images=frames[1:],
            duration=durations,
            loop=0,
            disposal=2,
            optimize=False,
        )


def fit(image: Image.Image, width: int, height: int) -> Image.Image:
    scale = min(width / image.width, height / image.height)
    size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    return image.resize(size, Image.Resampling.LANCZOS)


def paste_center(
    canvas: Image.Image,
    sprite: Image.Image,
    box: tuple[int, int, int, int],
    shadow: bool = True,
) -> None:
    left, top, right, bottom = box
    fitted = fit(sprite, right - left, bottom - top)
    x = left + (right - left - fitted.width) // 2
    y = bottom - fitted.height
    if shadow:
        alpha = fitted.getchannel("A")
        mask = Image.new("L", canvas.size, 0)
        mask.paste(alpha, (x + 12, y + 18))
        mask = mask.filter(ImageFilter.GaussianBlur(18))
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        layer.paste((0, 0, 0, 90), (0, 0, WIDTH, HEIGHT), mask)
        canvas.alpha_composite(layer)
    canvas.alpha_composite(fitted, (x, y))


def make_look_gif(atlas_path: Path, output: Path) -> list[Image.Image]:
    atlas = Image.open(atlas_path).convert("RGBA")
    if atlas.size != (1536, 2288):
        raise ValueError(f"unexpected atlas size: {atlas.size}")
    directions = []
    for index in range(16):
        row = 9 + index // 8
        column = index % 8
        directions.append(
            atlas.crop(
                (
                    column * 192,
                    row * 208,
                    (column + 1) * 192,
                    (row + 1) * 208,
                )
            )
        )
    output.parent.mkdir(parents=True, exist_ok=True)
    directions[0].save(
        output,
        save_all=True,
        append_images=directions[1:],
        duration=110,
        loop=0,
        disposal=2,
        optimize=False,
    )
    return directions


def title_block(canvas: Image.Image, title: str, description: str, index: int, total: int) -> None:
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((60, 56, 330, 108), 26, fill=MINT)
    draw.text((84, 67), "CODEX DESKTOP PET", fill=ACCENT, font=font(22, bold=True))
    draw.text((60, 150), title, fill=INK, font=font(74, bold=True))
    draw.text((62, 248), description, fill=MUTED, font=font(31))
    start_x = (WIDTH - (total * 44 + (total - 1) * 14)) // 2
    for dot in range(total):
        fill_color = ACCENT if dot == index else "#D8DEE8"
        left = start_x + dot * 58
        draw.rounded_rectangle((left, 1342, left + 44, 1354), 6, fill=fill_color)


def codex_window(canvas: Image.Image) -> tuple[int, int, int, int]:
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((60, 330, 1020, 1285), 40, fill="#CBD5E1")
    draw.rounded_rectangle((60, 316, 1020, 1271), 40, fill=WINDOW)
    draw.rounded_rectangle((60, 316, 1020, 390), 40, fill="#1F2937")
    draw.rectangle((60, 358, 1020, 390), fill="#1F2937")
    for index, color in enumerate(("#FF6B6B", "#FFD166", "#64D98B")):
        x = 100 + index * 38
        draw.ellipse((x, 340, x + 18, 358), fill=color)
    draw.text((812, 334), "Codex", fill="#D9E2EE", font=font(20, bold=True))
    draw.rounded_rectangle((108, 425, 972, 1195), 30, fill="#0B1220", outline="#2D3B50", width=2)
    draw.rounded_rectangle((135, 455, 390, 505), 25, fill="#1E2A3D")
    draw.text((160, 465), "Koe is here", fill="#9DE8C8", font=font(21, bold=True))
    return (205, 535, 875, 1135)


def render_action_scene(
    sprite: Image.Image,
    title: str,
    description: str,
    scene_index: int,
    total_scenes: int,
) -> Image.Image:
    canvas = Image.new("RGBA", (WIDTH, HEIGHT), CREAM)
    title_block(canvas, title, description, scene_index, total_scenes)
    sprite_box = codex_window(canvas)
    paste_center(canvas, sprite, sprite_box, shadow=True)
    return canvas.convert("RGB")


def render_cover_frame(cover: Image.Image) -> Image.Image:
    return cover.convert("RGB").resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)


def render_final_frame(cover: Image.Image) -> Image.Image:
    canvas = cover.convert("RGBA").resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rounded_rectangle((70, 1130, 1010, 1372), 38, fill=(12, 23, 39, 232))
    draw.text((110, 1170), "制作方法 + 中文 Skill ZIP", fill=WHITE, font=font(45, bold=True))
    draw.text((110, 1242), "已经开源，可以换成你家的宠物", fill="#79E4B6", font=font(32))
    return canvas.convert("RGB")


def save_frames(
    cover_path: Path,
    demo_dir: Path,
    atlas_path: Path,
    frames_dir: Path,
) -> int:
    frames_dir.mkdir(parents=True, exist_ok=True)
    if any(frames_dir.glob("frame-*.png")):
        raise FileExistsError(f"frames directory already contains output: {frames_dir}")

    cover = Image.open(cover_path).convert("RGBA")
    rebuild_demo_gifs(atlas_path, demo_dir)
    look_frames = make_look_gif(atlas_path, demo_dir / "look-directions.gif")
    scenes = [
        ("点击 Koe", "抬起前爪回应", load_gif(demo_dir / "waving.gif"), 1.8),
        ("拖动 Koe", "向右小跑到新位置", load_gif(demo_dir / "running-right.gif"), 1.8),
        ("空闲一会儿", "眨眼，然后闭眼打盹", load_gif(demo_dir / "idle.gif"), 2.0),
        ("鼠标走到哪", "Koe 就看向哪个方向", look_frames, 2.5),
        ("Codex 等我回复", "它会抬爪提醒", load_gif(demo_dir / "waiting.gif"), 1.8),
        ("任务完成", "Koe 开心提醒我回来查看", load_gif(demo_dir / "review.gif"), 2.1),
    ]
    frame_number = 0

    for _ in range(round(2.0 * FPS)):
        render_cover_frame(cover).save(frames_dir / f"frame-{frame_number:04d}.png")
        frame_number += 1

    for scene_index, (title, description, animation, duration) in enumerate(scenes):
        scene_frames = round(duration * FPS)
        for local_index in range(scene_frames):
            sprite = animation[local_index % len(animation)]
            frame = render_action_scene(
                sprite,
                title,
                description,
                scene_index,
                len(scenes),
            )
            frame.save(frames_dir / f"frame-{frame_number:04d}.png")
            frame_number += 1

    final = render_final_frame(cover)
    for _ in range(round(2.2 * FPS)):
        final.save(frames_dir / f"frame-{frame_number:04d}.png")
        frame_number += 1
    return frame_number


def encode(ffmpeg: Path, frames_dir: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    command = [
        str(ffmpeg),
        "-y",
        "-framerate",
        str(FPS),
        "-i",
        str(frames_dir / "frame-%04d.png"),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "-an",
        str(output),
    ]
    subprocess.run(command, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cover", required=True, type=Path)
    parser.add_argument("--demo-dir", required=True, type=Path)
    parser.add_argument("--atlas", required=True, type=Path)
    parser.add_argument("--frames-dir", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--ffmpeg", required=True, type=Path)
    args = parser.parse_args()

    count = save_frames(args.cover, args.demo_dir, args.atlas, args.frames_dir)
    encode(args.ffmpeg, args.frames_dir, args.output)
    print(f"Created {args.output.resolve()} with {count} frames at {FPS} fps")


if __name__ == "__main__":
    main()
