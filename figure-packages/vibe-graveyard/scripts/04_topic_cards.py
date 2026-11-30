"""Draws the 3 x 3 figure: one elliptical word cloud per topic, its title, story count and a QR code to a story."""
from pathlib import Path

import numpy as np
import pandas as pd
import segno
from PIL import Image, ImageDraw, ImageFont
from wordcloud import WordCloud

ROOT = Path(__file__).resolve().parents[1]
words = pd.read_csv(ROOT / "data" / "topic_words.csv")
topics = pd.read_csv(ROOT / "data" / "topics.csv")
font = lambda name, size: ImageFont.truetype(str(ROOT / "fonts" / name), size)

PAGE, INK, GREY = "#ffffff", "#000000", "#555555"            # white page, black titles, grey count and QR (so the title is read first)
W, MARGIN, GAP, PAD, MODULE = 3000, 90, 36, 26, 4          # page width, outer margin, space between cells, inner padding, px per QR module
CELL_W = (W - 2 * MARGIN - 2 * GAP) // 3
ELL_W, ELL_H = CELL_W - 2 * PAD, (CELL_W - 2 * PAD) // 2     # the ellipse each cloud is drawn in
CELL_H = ELL_H + 2 * 130                                      # 130 px of space above and below the ellipse

# Largest title size (at most 60 px) at which every title fits on one line
title_px = next(px for px in range(60, 20, -1) if all(font("IBMPlexSans-SemiBold.ttf", px).getlength(t) <= ELL_W for t in topics.short))
title_font = count_font = font("IBMPlexSans-SemiBold.ttf", title_px)   # the count label uses the title's font and size


def cloud(topic, colour):
    """Word cloud for one topic inside an ellipse; word size follows NMF weight. Drawn at 2x and shrunk for smooth edges."""
    mask = Image.new("L", (ELL_W * 2, ELL_H * 2), 255)
    ImageDraw.Draw(mask).ellipse((0, 0, ELL_W * 2 - 1, ELL_H * 2 - 1), fill=0)
    rows = words[words.topic == topic]
    wc = WordCloud(width=ELL_W * 2, height=ELL_H * 2, mask=np.array(mask), font_path=str(ROOT / "fonts" / "IBMPlexMono-Medium.ttf"),
                   mode="RGBA", background_color=None, prefer_horizontal=1.0, max_words=60, margin=6, relative_scaling=0.5,
                   random_state=42, color_func=lambda *a, **k: colour).generate_from_frequencies(dict(zip(rows.word, rows.weight)))
    return wc.to_image().resize((ELL_W, ELL_H), Image.LANCZOS)


def qr(url, colour):
    """QR code (version 6, error level M) with a one-module white border."""
    grid = segno.make(url, error="m", version=6, micro=False).matrix
    size = (len(grid) + 2) * MODULE
    image = Image.new("RGB", (size, size), "white")
    draw = ImageDraw.Draw(image)
    for r, row in enumerate(grid):
        for c, dark in enumerate(row):
            if dark:
                draw.rectangle(((c + 1) * MODULE, (r + 1) * MODULE, (c + 2) * MODULE - 1, (r + 2) * MODULE - 1), fill=colour)
    return image


def text_at(draw, x, y, text, f, fill, anchor, stroke=0):
    """Draws text with the middle of its capital letters on height y."""
    cap = -f.getbbox("H", anchor="ls")[1]
    draw.text((x, y + cap / 2), text, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=fill)


image = Image.new("RGB", (W, 2 * MARGIN + 3 * CELL_H + 2 * GAP), PAGE)
draw = ImageDraw.Draw(image)
for k, t in topics.iterrows():
    x, y = MARGIN + (k % 3) * (CELL_W + GAP), MARGIN + (k // 3) * (CELL_H + GAP)
    words_image = cloud(t.topic, t.colour)
    image.paste(words_image, (x + PAD, y + 130), words_image)
    text_at(draw, x + CELL_W / 2, y + 65, t.short, title_font, INK, "ms", stroke=1)                       # title halfway between cell top and cloud top
    text_at(draw, x + PAD, y + (130 + ELL_H + CELL_H) / 2, f"{t.n} Stories", count_font, GREY, "ls", stroke=1)   # count halfway between cloud bottom and cell bottom
    code = qr(t.url, GREY)
    image.paste(code, (x + CELL_W - code.width, y + CELL_H - code.height))                                # QR flush in the bottom-right corner

(ROOT / "figures").mkdir(exist_ok=True)
image.save(ROOT / "figures" / "topics_k9.png")
