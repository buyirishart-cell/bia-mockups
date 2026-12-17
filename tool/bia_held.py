#!/usr/bin/env python3
"""Buy Irish Art scale shot: the print held up in an oak frame, so buyers can see its size.

Scene: templates/held.png (approved by Barra, 17 Dec 2026), a person from collarbone to
waist holding an oak frame with a blank grey panel, hands under the bottom corners.

No AI touches the painting or the frame. For each painting the tool:
  - keeps the photographed bottom of the frame, the hands and thumbs exactly as shot,
  - stretches or shortens only the plain side bars (grain runs along them, so it is
    invisible) and moves the photographed top bar, so the window is the painting's
    exact shape at the frame's photographed width,
  - places the real artwork file untouched, with the panel's own window light over it,
  - where a wide painting makes the frame shorter, shows the shirt from
    templates/held-plate.png (the same scene with the frame painted out) above it.

Paintings narrower than about 0.69 (taller than 2:3) do not fit the scene and are
skipped with a message rather than shrunk or cropped.

Usage:
  python3 bia_held.py ARTWORK --out OUTDIR --name HANDLE [--size 2048]
"""
import argparse, os
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
T_FILE = os.path.join(HERE, "templates", "held.png")
P_FILE = os.path.join(HERE, "templates", "held-plate.png")

# measured on the 1024 px template
OUTER_X0, OUTER_X1 = 226, 794      # outer edges of the side bars
OUTER_TOP = 143                    # outer edge of the top bar
SPLIT = 620                        # rows below this (bottom bar, hands) are never changed
TOP_GAP = 40                       # the new frame top must stay this far below the image top (1024 px)


def srgb_to_lin(x):
    x = x / 255.0
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.clip(np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055) * 255, 0, 255)


def panel_box(t, s):
    """Inner window of the photographed frame, out to the oak, in output pixels.
    Returns the box and a mask of where the photo shows panel (grey, incl. its shadow)."""
    hsv = cv2.cvtColor(t, cv2.COLOR_BGR2HSV)
    oak = (hsv[..., 0] >= 6) & (hsv[..., 0] <= 26) & (hsv[..., 1] > 55) & (hsv[..., 2] > 135)
    cx, cy = int(510 * s), int(450 * s)
    xs0, xs1, ys0 = [], [], []
    for r in np.linspace(300 * s, 600 * s, 9).astype(int):
        row = oak[r]
        i = cx
        while i > 0 and not row[i - 3:i].all(): i -= 1
        xs0.append(i)
        i = cx
        while i < len(row) - 1 and not row[i:i + 3].all(): i += 1
        xs1.append(i)
    for c in np.linspace(330 * s, 690 * s, 9).astype(int):
        col = oak[:, c]
        i = cy
        while i > 0 and not col[i - 3:i].all(): i -= 1
        ys0.append(i)
    x0, x1, y0 = int(np.median(xs0)), int(np.median(xs1)), int(np.median(ys0))
    ys1 = []
    for c in np.linspace(330 * s, 690 * s, 9).astype(int):
        col = oak[:, c]
        i = int(700 * s)
        while i < len(col) - 1 and not col[i:i + 3].all(): i += 1
        ys1.append(i)
    y1 = int(np.median(ys1))
    panel = (hsv[..., 1] < 40) & (hsv[..., 2] > 60) & ~oak
    return x0, y0, x1, y1, panel


def held(art, size=2048):
    t0 = cv2.imread(T_FILE)
    p0 = cv2.imread(P_FILE)
    s = size / t0.shape[1]
    T = cv2.resize(t0, (size, size), interpolation=cv2.INTER_LANCZOS4)
    P = cv2.resize(p0, (size, size), interpolation=cv2.INTER_LANCZOS4)
    x0, y0, x1, y1, pmask = panel_box(T, s)
    ox0, ox1, otop = int(OUTER_X0 * s), int(OUTER_X1 * s), int(OUTER_TOP * s)
    split = int(SPLIT * s)
    tb = y0 - otop                                   # top bar height
    iw = x1 - x0
    ar = art.shape[1] / art.shape[0]
    ih = int(round(iw / ar))
    ny0 = y1 - ih                                    # new top of the window
    ntop = ny0 - tb                                  # new outer top of the frame
    if ntop < TOP_GAP * s:
        return None, f"too tall for the scene (ratio {ar:.2f}); skipped"
    if ny0 > split - int(20 * s):
        return None, f"too wide for the scene (ratio {ar:.2f}); skipped"

    out = T.astype(np.float32).copy()
    Pf = P.astype(np.float32)
    # 1) a shorter frame uncovers shirt: take it from the plate, feathered into the photo
    if ntop > otop:
        m = np.zeros(T.shape[:2], np.float32)
        m[otop - int(6 * s):ntop, ox0 - int(6 * s):ox1 + int(6 * s)] = 1
        m = cv2.GaussianBlur(m, (0, 0), 4 * s)
        out = out * (1 - m[..., None]) + Pf * m[..., None]
        # the frame casts a soft shadow onto the shirt just above its new top
        sh = np.zeros(T.shape[:2], np.float32)
        sh[ntop - int(10 * s):ntop, ox0:ox1] = 1
        sh = cv2.GaussianBlur(sh, (0, 0), 6 * s) * 0.18
        out *= (1 - sh[..., None])
    # 2) side bars: the photographed run between the top bar and the hands, resized along the grain
    for bx0, bx1 in ((ox0, x0), (x1, ox1)):
        bar = T[y0:split, bx0:bx1]
        out[ny0:split, bx0:bx1] = cv2.resize(bar, (bx1 - bx0, split - ny0), interpolation=cv2.INTER_CUBIC)
    # 3) top bar: the photographed one, moved
    out[ntop:ny0, ox0:ox1] = T[otop:y0, ox0:ox1]
    # 4) the painting, untouched, under the panel's own light
    a = cv2.resize(art, (iw, ih), interpolation=cv2.INTER_AREA if iw < art.shape[1] else cv2.INTER_CUBIC).astype(np.float32)
    L = cv2.cvtColor(T[y0:y1, x0:x1], cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32)
    L = cv2.GaussianBlur(L, (0, 0), 3 * s)
    lm = np.clip(L / max(np.percentile(L, 97), 1), 0.3, 1.0)
    upper = cv2.resize(lm[: split - y0], (iw, split - ny0), interpolation=cv2.INTER_LINEAR)
    lm_new = np.vstack([upper, lm[split - y0:]])
    pan = T[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32)
    tint = pan.mean(0); tint = 1 + (tint / tint.mean() - 1) * 0.35
    lin = srgb_to_lin(a) * lm_new[..., None] * tint[None, None, :]
    res = lin_to_srgb(lin)
    win = out[ny0:y1, x0:x1]
    keep = np.ones((ih, iw), bool)                     # the thumbs sit on the moulding, outside the window
    win[keep] = res[keep]
    out[ny0:y1, x0:x1] = win
    return np.clip(out, 0, 255).astype(np.uint8), f"ratio {ar:.2f}, window {iw}x{ih}px"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("artwork"); ap.add_argument("--out", required=True)
    ap.add_argument("--name", default=""); ap.add_argument("--size", type=int, default=2048)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    import sys
    sys.path.insert(0, HERE)
    from bia_mockup import trim_border
    art = trim_border(cv2.imread(args.artwork, cv2.IMREAD_COLOR))
    img, msg = held(art, args.size)
    stem = args.name or os.path.splitext(os.path.basename(args.artwork))[0]
    if img is None:
        print(f"held: {msg}"); return
    fn = os.path.join(args.out, f"{stem}-07-held.jpg")
    cv2.imwrite(fn, img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"held: {msg} -> {fn}")


if __name__ == "__main__":
    main()
