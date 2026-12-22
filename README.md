# ASCII Animator
Copyright (c) 2026 Hanami Studio

A Python script that turns static images into smooth, colorful animated ASCII videos (`.mp4`) with procedural motion, bloom glow, diagonal light gleam, and floating particles. Works both locally via CLI and directly in Google Colab.

## Features
- High-detail 70-character ASCII density ramp
- Balanced color, sharpness, and local contrast (LAB CLAHE + HSV)
- Smooth looping animations: edge wind sway, light gleam, shimmer, and glowing particles
- Soft neon bloom effect
- Auto-detects Google Colab for one-click upload and download

## Installation

```bash
git clone [https://github.com/pastheclipse/ascii-animator.git](https://github.com/pastheclipse/ascii-animator.git)
cd ascii-animator
pip install -r requirements.txt

Local (CLI)
python ascii_animator.py path/to/image.jpg -o result.mp4

Optional arguments:

-o, --output — output video filename (default: ascii_output.mp4)
-w, --width — grid width in characters (default: 175)
--font-size — font size in pixels (default: 10)
--fps — frames per second (default: 60)
-d, --duration — video duration in seconds (default: 12)

Example with custom settings:

python ascii_animator.py photo.jpg -o custom.mp4 -w 140 --fps 30 -d 8
