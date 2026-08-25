#!/usr/bin/env python3
"""Normalize two generated 8-pose look strips into a Codex Pet v2 atlas."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image


CELL_WIDTH = 192
CELL_HEIGHT = 208
COLUMNS = 8
STANDARD_ROWS = 9
V2_ROWS = 11
DIRECTIONS = [
    "000",
    "022.5",
    "045",
    "067.5",
    "090",
    "112.5",
    "135",
    "157.5",
    "180",
    "202.5",
    "225",
    "247.5",
    "270",
    "292.5",
    "315",
    "337.5",
]


def parse_color(value: str) -> tuple[int, int, int]:
    value = value.strip().lstrip("#")
    if len(value) != 6:
        raise argparse.ArgumentTypeError("color must be #RRGGBB")
    return tuple(int(value[index : index + 2], 16) for index in (0, 2, 4))


def visible_bbox(image: Image.Image, threshold: int = 16) -> tuple[int, int, int, int] | None:
    alpha = image.getchannel("A").point(lambda value: 255 if value > threshold else 0)
    return alpha.getbbox()


def key_chroma(image: Image.Image, key: tuple[int, int, int], threshold: int) -> Image.Image:
    rgba = image.convert("RGBA")
    pixels = []
    threshold_squared = threshold * threshold
    for red, green, blue, alpha in rgba.getdata():
        distance = (
            (red - key[0]) * (red - key[0])
            + (green - key[1]) * (green - key[1])
            + (blue - key[2]) * (blue - key[2])
        )
        if distance <= threshold_squared:
            pixels.append((0, 0, 0, 0))
        else:
            pixels.append((red, green, blue, alpha))
    rgba.putdata(pixels)
    return rgba


def extract_cells(strip: Image.Image, key: tuple[int, int, int], threshold: int) -> list[Image.Image]:
    cells: list[Image.Image] = []
    for index in range(COLUMNS):
        left = round(index * strip.width / COLUMNS)
        right = round((index + 1) * strip.width / COLUMNS)
        slot = key_chroma(strip.crop((left, 0, right, strip.height)), key, threshold)
        bbox = visible_bbox(slot)
        if bbox is None:
            raise ValueError(f"slot {index} is empty after chroma extraction")
        cells.append(slot.crop(bbox))
    return cells


def normalize_cell(
    source: Image.Image,
    target_height: int,
    target_bottom: int,
    horizontal_padding: int,
) -> tuple[Image.Image, dict[str, int | float]]:
    max_width = CELL_WIDTH - horizontal_padding * 2
    scale = min(target_height / source.height, max_width / source.width)
    width = max(1, round(source.width * scale))
    height = max(1, round(source.height * scale))
    resized = source.resize((width, height), Image.Resampling.LANCZOS)
    cell = Image.new("RGBA", (CELL_WIDTH, CELL_HEIGHT), (0, 0, 0, 0))
    left = (CELL_WIDTH - width) // 2
    top = target_bottom - height
    if top < 0:
        raise ValueError("normalized sprite exceeds cell height")
    cell.alpha_composite(resized, (left, top))
    return cell, {
        "source_width": source.width,
        "source_height": source.height,
        "scale": round(scale, 6),
        "final_width": width,
        "final_height": height,
        "left": left,
        "top": top,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-atlas", required=True)
    parser.add_argument("--row-9", required=True)
    parser.add_argument("--row-10", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--json-out", required=True)
    parser.add_argument("--chroma-key", type=parse_color, default=parse_color("#00FF00"))
    parser.add_argument("--chroma-threshold", type=int, default=128)
    parser.add_argument("--horizontal-padding", type=int, default=8)
    args = parser.parse_args()

    base = Image.open(args.base_atlas).convert("RGBA")
    expected_base_size = (CELL_WIDTH * COLUMNS, CELL_HEIGHT * STANDARD_ROWS)
    if base.size != expected_base_size:
        raise SystemExit(f"base atlas must be {expected_base_size[0]}x{expected_base_size[1]}")

    neutral = base.crop((0, 0, CELL_WIDTH, CELL_HEIGHT))
    neutral_bbox = visible_bbox(neutral)
    if neutral_bbox is None:
        raise SystemExit("base atlas neutral cell is empty")
    target_height = neutral_bbox[3] - neutral_bbox[1]
    target_bottom = neutral_bbox[3]

    strips = [Image.open(args.row_9).convert("RGBA"), Image.open(args.row_10).convert("RGBA")]
    sources = [
        source
        for strip in strips
        for source in extract_cells(strip, args.chroma_key, args.chroma_threshold)
    ]
    if len(sources) != 16:
        raise SystemExit(f"expected 16 look cells, found {len(sources)}")

    atlas = Image.new("RGBA", (CELL_WIDTH * COLUMNS, CELL_HEIGHT * V2_ROWS), (0, 0, 0, 0))
    atlas.alpha_composite(base, (0, 0))
    # Pet v2 reserves row 0, column 6 as the neutral look frame.
    atlas.alpha_composite(neutral, (6 * CELL_WIDTH, 0))
    records = []
    for index, (direction, source) in enumerate(zip(DIRECTIONS, sources)):
        cell, record = normalize_cell(
            source,
            target_height=target_height,
            target_bottom=target_bottom,
            horizontal_padding=args.horizontal_padding,
        )
        row = STANDARD_ROWS + index // COLUMNS
        column = index % COLUMNS
        atlas.alpha_composite(cell, (column * CELL_WIDTH, row * CELL_HEIGHT))
        records.append({"direction": direction, "row": row, "column": column, **record})

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(output)
    report = {
        "ok": True,
        "output": str(output.resolve()),
        "width": atlas.width,
        "height": atlas.height,
        "target_height": target_height,
        "target_bottom": target_bottom,
        "cells": records,
    }
    json_path = Path(args.json_out)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
