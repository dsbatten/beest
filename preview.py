"""Draws the 1200x630 image shown when a table page is shared on social media (og:image).
Called by build_breaches.py each day, so the image carries the same figures as the page. Needs Pillow; without it
the build carries on and keeps the previous image."""
BG, INK, TITLE, MUTED, LINK = "#092142", "#EEEEEE", "#CCCCCC", "#B8C0CC", "#6CB2EA"
W, H = 1200, 630


def draw(out, title, big, biglabel, stats, bg=BG):
    """title: the page heading. big: the headline figure. biglabel: words after it ("" for none).
    stats: [(figure, label), ...] for the line under it. bg: background colour."""
    from PIL import Image, ImageDraw, ImageFont
    f = lambda name, size: ImageFont.truetype(f"fonts/{name}.ttf", size)
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    width = lambda s, font: d.textlength(s, font=font)
    # heading: Open Sans Light, as wide as the margins allow, never above 64px
    size = 64
    while width(title, f("OpenSans-Light", size)) > W - 140: size -= 2
    d.text((W / 2, 92), title, font=f("OpenSans-Light", size), fill=TITLE, anchor="mm")
    # headline figure, centred, with its label straight after it on the same baseline
    lf = f("OpenSansStatic-Regular", 50)
    gap = 26 if biglabel else 0
    size = 250
    while True:  # shrink the figure until it and its label leave a clear margin each side
        bf = f("OpenSansStatic-Bold", size)
        total = width(str(big), bf) + gap + (width(biglabel, lf) if biglabel else 0)
        if total <= W - 200: break
        size -= 4
    x, base = (W - total) / 2, 392
    d.text((x, base), str(big), font=bf, fill=INK, anchor="ls")
    if biglabel:
        d.text((x + width(str(big), bf) + gap, base), biglabel, font=lf, fill=MUTED, anchor="ls")
    # the other figures: each figure in bold with its label after it, separated by a bar
    size = 40
    while True:
        nf, tf = f("OpenSansStatic-Bold", size + 4), f("OpenSansStatic-Regular", size)
        parts = []
        for i, (a, b) in enumerate(stats):
            if i: parts.append(("   |   ", tf, MUTED))
            parts += [(str(a), nf, INK), (" " + b, tf, MUTED)]
        if sum(width(s, font) for s, font, _ in parts) <= W - 200: break
        size -= 2
    x = (W - sum(width(s, font) for s, font, _ in parts)) / 2
    for s, font, col in parts:
        d.text((x, 492), s, font=font, fill=col, anchor="ls"); x += width(s, font)
    # attribution, handle in the link blue
    af = f("OpenSansStatic-Regular", 30)
    a, b = "@dsbatten", "  |  Batcoinz.com  |  Updated daily"
    x = (W - width(a + b, af)) / 2
    d.text((x, 582), a, font=af, fill=LINK, anchor="ls"); d.text((x + width(a, af), 582), b, font=af, fill=MUTED, anchor="ls")
    im.save(out, quality=92, subsampling=0)
