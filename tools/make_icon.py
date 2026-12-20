import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 1024
FONT = "C:/Windows/Fonts/seguibl.ttf"
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

ACCENT = (47, 200, 150)
ACCENT_HI = (92, 230, 180)


def base_square():
    g = Image.new("RGB", (1, S))
    top, bottom = (22, 26, 30), (9, 11, 13)
    for y in range(S):
        t = y / (S - 1)
        g.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    return g.resize((S, S)).convert("RGBA")


def glow(color, xy, radius, alpha, blur):
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(
        (xy[0] - radius, xy[1] - radius, xy[0] + radius, xy[1] + radius),
        fill=color + (alpha,)
    )
    return layer.filter(ImageFilter.GaussianBlur(blur))


def chart(detailed):
    points = [
        (0.20, 0.70), (0.34, 0.60), (0.46, 0.66),
        (0.58, 0.44), (0.70, 0.50), (0.82, 0.26),
    ]
    pts = [(x * S, y * S) for x, y in points]

    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    area = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    adraw = ImageDraw.Draw(area)
    poly = pts + [(pts[-1][0], 0.82 * S), (pts[0][0], 0.82 * S)]
    adraw.polygon(poly, fill=ACCENT + (60,))
    area = area.filter(ImageFilter.GaussianBlur(2))
    layer = Image.alpha_composite(layer, area)
    draw = ImageDraw.Draw(layer)

    w = int(S * 0.028)
    draw.line(pts, fill=ACCENT_HI + (255,), width=w, joint="curve")
    for p in pts:
        draw.ellipse((p[0] - w, p[1] - w, p[0] + w, p[1] + w), fill=ACCENT_HI + (255,))

    tip = pts[-1]
    r = int(S * 0.055)
    draw.ellipse((tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r),
                 fill=(14, 16, 18, 255), outline=ACCENT_HI + (255,), width=w)

    if detailed:
        g = layer.filter(ImageFilter.GaussianBlur(16))
        layer = Image.alpha_composite(g, layer)

    f = ImageFont.truetype(FONT, 150)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    box = tmp.textbbox((0, 0), "45s", font=f)
    tw = box[2] - box[0]
    tx = S / 2 - tw / 2 - box[0]
    ty = S * 0.80
    draw.text((tx, ty), "45s", font=f, fill=(236, 237, 238, 230))
    return layer


def finish(content, rim):
    pad, radius = 40, 232
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (pad, pad, S - pad, S - pad), radius=radius, fill=255)
    rimlayer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(rimlayer).rounded_rectangle(
        (pad + 5, pad + 5, S - pad - 5, S - pad - 5),
        radius=radius - 5, outline=rim, width=8)
    content = Image.alpha_composite(content, rimlayer)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(content, (0, 0), mask)
    return out


def make(detailed):
    bg = base_square()
    bg = Image.alpha_composite(bg, glow(ACCENT, (S * 0.78, S * 0.28), S * 0.34, 120, 90))
    bg = Image.alpha_composite(bg, glow((70, 90, 120), (S * 0.2, S * 0.2), S * 0.3, 60, 90))
    out = Image.alpha_composite(bg, chart(detailed))
    return finish(out, ACCENT + (70,))


def main():
    big = make(True)
    small = make(False)
    sizes = [16, 24, 32, 48, 64, 128, 256]
    images = {s: (big if s >= 48 else small).resize((s, s), Image.LANCZOS) for s in sizes}
    os.makedirs(ASSETS, exist_ok=True)
    images[256].save(
        os.path.join(ASSETS, "icon.ico"),
        sizes=[(s, s) for s in sizes],
        append_images=[images[s] for s in sizes if s != 256]
    )
    big.resize((256, 256), Image.LANCZOS).save(os.path.join(ASSETS, "icon.png"))
    big.resize((512, 512), Image.LANCZOS).save(os.path.join(ASSETS, "logo.png"))
    print("assets/icon.ico, assets/icon.png e assets/logo.png gerados")


if __name__ == "__main__":
    main()
