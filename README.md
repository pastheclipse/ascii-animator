# ASCII Animator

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
