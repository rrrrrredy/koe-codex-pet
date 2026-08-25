#!/usr/bin/env python3
"""Validate the small public contract of a Codex Pet v2 package."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image


EXPECTED_SIZE = (1536, 2288)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("pet_dir", type=Path)
    args = parser.parse_args()

    pet_dir = args.pet_dir.resolve()
    config_path = pet_dir / "pet.json"
    sprite_path = pet_dir / "spritesheet.webp"

    if not config_path.is_file():
        raise SystemExit(f"missing: {config_path}")
    if not sprite_path.is_file():
        raise SystemExit(f"missing: {sprite_path}")

    config = json.loads(config_path.read_text(encoding="utf-8"))
    if config.get("spriteVersionNumber") != 2:
        raise SystemExit("pet.json must contain spriteVersionNumber: 2")

    with Image.open(sprite_path) as image:
        if image.size != EXPECTED_SIZE:
            raise SystemExit(
                f"spritesheet size is {image.size}; expected {EXPECTED_SIZE}"
            )
        if image.format != "WEBP":
            raise SystemExit(f"spritesheet format is {image.format}; expected WEBP")
        if "A" not in image.getbands():
            raise SystemExit("spritesheet.webp must contain an alpha channel")

    print(f"PASS: {pet_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
