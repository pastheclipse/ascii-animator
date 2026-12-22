import argparse
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ASCII_CHARS = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
IN_COLAB = "google.colab" in sys.modules


def preprocess_image(image: np.ndarray) -> np.ndarray:
    """Мягкая резкость, сбалансированный контраст и цветность."""
    sharp = cv2.addWeighted(image, 1.25, cv2.GaussianBlur(image, (0, 0), 1.5), -0.25, 0)
    l_ch, a_ch, b_ch = cv2.split(cv2.cvtColor(sharp, cv2.COLOR_BGR2LAB))
    l_ch = cv2.createCLAHE(clipLimit=1.4, tileGridSize=(8, 8)).apply(l_ch)
    balanced = cv2.cvtColor(cv2.merge((l_ch, a_ch, b_ch)), cv2.COLOR_LAB2BGR)

    hsv = cv2.cvtColor(balanced, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.45, 0, 255)
    hsv[..., 2] = np.clip(hsv[..., 2] * 1.08, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)


def build_glyph_atlas(chars: str, font_size: int) -> tuple[np.ndarray, int, int]:
    """Заранее рендерит маски всех символов."""
    try:
        font = ImageFont.load_default(size=font_size)
    except TypeError:
        font = ImageFont.load_default()

    cw, ch = max(5, int(font_size * 0.6)), font_size
    atlas = np.zeros((len(chars), ch, cw), dtype=np.float32)
    for i, c in enumerate(chars):
        img = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(img).text((0, 0), c, fill=255, font=font)
        atlas[i] = np.array(img, dtype=np.float32) / 255.0
    return atlas, cw, ch


def generate_ascii_video(
    input_path: Path,
    output_path: Path = Path("ascii_output.mp4"),
    width_chars: int = 175,
    font_size: int = 10,
    fps: int = 60,
    duration: int = 12,
    particles: int = 80,
) -> None:
    orig = cv2.imread(str(input_path))
    if orig is None:
        raise FileNotFoundError(f"Не удалось открыть: {input_path}")

    processed = preprocess_image(orig)
    glyphs, cw, ch = build_glyph_atlas(ASCII_CHARS, font_size)

    h_chars = int(width_chars * (processed.shape[0] / processed.shape[1]) * (cw / ch))
    ow, oh = width_chars * cw, h_chars * ch
    small = cv2.resize(processed, (width_chars, h_chars), interpolation=cv2.INTER_AREA)

    gy, gx = np.mgrid[0:h_chars, 0:width_chars].astype(np.float32)
    dist = np.hypot((gx - width_chars / 2) / (width_chars / 2), (gy - h_chars / 2) / (h_chars / 2))
    wind = np.clip(dist * 0.55, 0.0, 1.0)
    diag = (gx / width_chars) + (gy / h_chars)

    rng = np.random.default_rng(77)
    px, py = rng.uniform(0, width_chars, particles), rng.uniform(0, h_chars, particles)
    vx, vy = rng.uniform(-2.5, 2.5, particles), rng.uniform(-6.0, -1.5, particles)
    phase, accent = rng.uniform(0, 2 * np.pi, particles), rng.random(particles) > 0.35

    total = fps * duration
    writer = cv2.VideoWriter(str(output_path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (ow, oh))

    try:
        for f in range(total):
            t, lp = f / fps, (f / total) * 2 * np.pi
            mx = gx + np.sin(gy * 0.10 + lp * 2) * wind
            my = gy + np.cos(gx * 0.08 + lp * 2) * (wind * 0.35)
            warped = cv2.remap(small, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

            gleam = np.exp(-((diag - ((f / total) * 2.6 - 0.3)) / 0.16) ** 2) * 0.32
            shimmer = np.sin(gx * 1.8 + gy * 2.2 + lp * 6) * 0.05
            lit = np.clip(warped.astype(np.float32) * (1.0 + gleam + shimmer)[..., None], 0, 255)
            gray = cv2.cvtColor(lit.astype(np.uint8), cv2.COLOR_BGR2GRAY)

            idx = (gray / 255.0 * (len(ASCII_CHARS) - 1)).astype(np.int32)
            idx[gray < 8] = 0

            for i in range(particles):
                cx, cy = int((px[i] + vx[i] * t) % width_chars), int((py[i] + vy[i] * t) % h_chars)
                p = 0.5 + 0.5 * np.sin(lp * 4 + phase[i])
                if p > 0.35:
                    idx[cy, cx] = len(ASCII_CHARS) - 3 if p > 0.7 else 12
                    col = np.array([50, 50, 240] if accent[i] else [235, 245, 255], np.float32)
                    lit[cy, cx] = np.clip(col * p, 0, 255)

            canvas = (glyphs[idx][..., None] * lit[:, :, None, None, :]).transpose(0, 2, 1, 3, 4).reshape(oh, ow, 3)
            canvas = np.clip(canvas, 0, 255).astype(np.uint8)
            glow = cv2.GaussianBlur(canvas, (0, 0), sigmaX=3.0)
            writer.write(cv2.addWeighted(canvas, 1.0, glow, 0.65, 0))

            if (f + 1) % fps == 0:
                print(f"Прогресс: {f + 1}/{total} кадров")
    finally:
        writer.release()

    print(f"Готово! Сохранено в {output_path}")


def main() -> None:
    if IN_COLAB:
        from google.colab import files

        img_name = list(files.upload().keys())[0]
        out_name = Path("ascii_output.mp4")
        generate_ascii_video(Path(img_name), out_name)
        files.download(str(out_name))
    else:
        parser = argparse.ArgumentParser(description="Генератор цветной ASCII-анимации из фото.")
        parser.add_argument("input", type=Path, help="Путь к изображению")
        parser.add_argument("-o", "--output", type=Path, default=Path("ascii_output.mp4"))
        parser.add_argument("-w", "--width", type=int, default=175)
        parser.add_argument("--font-size", type=int, default=10)
        parser.add_argument("--fps", type=int, default=60)
        parser.add_argument("-d", "--duration", type=int, default=12)
        args = parser.parse_args()
        generate_ascii_video(args.input, args.output, args.width, args.font_size, args.fps, args.duration)


if __name__ == "__main__":
    main()
