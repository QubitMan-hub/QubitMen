"""Page builder: steps with big numbers, a box with the parts you need, arrows, labels and right / wrong pictures. Writes one HTML file, which Edge turns into a PDF."""

import base64, hashlib, html, io, json, math, os, pathlib, re, shutil, subprocess, sys, time, zlib, numpy as np
from draw import picture, View, Image

ROOT = pathlib.Path(__file__).resolve().parents[3]
CACHE = ROOT / "build/man/cache"
CACHE.mkdir(parents=True, exist_ok=True)
DOTS = 7.2  # picture dots per mm on paper


def save(im):
    b = io.BytesIO()
    im.quantize(200, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(b, "PNG", optimize=True)
    return b.getvalue()


def shot(parts, w, h, **k):  # w, h in mm; pictures already drawn once are taken from build/man/cache
    size = (round(w * DOTS), round(h * DOTS))
    H = hashlib.sha1(
        repr(
            (
                size,
                sorted(
                    (
                        a,
                        (
                            [getattr(x, "name", x) for x in b]
                            if isinstance(b, (list, tuple)) and a in ("new", "ghost")
                            else np.asarray(b).tolist() if a in ("box", "R") and b is not None else b
                        ),
                    )
                    for a, b in k.items()
                ),
                "v5",
            )
        ).encode()
    )
    for p in parts:
        H.update(p.name.encode())
        H.update(zlib.crc32(np.ascontiguousarray(p.v.round(2))).to_bytes(4, "big"))
        H.update(zlib.crc32(np.ascontiguousarray(p.c.round(2))).to_bytes(4, "big"))
    f = CACHE / H.hexdigest()[:20]
    if not f.with_suffix(".json").exists():
        im, v = picture(parts, size=size, **k)
        for ext, data in (
            (".png", save(im)),
            (".json", json.dumps([np.asarray(v.R).tolist(), [float(q) for q in v.fit], list(v.size)]).encode()),
        ):  # three booklets are drawn at the same time: never leave half a file
            t = f.with_suffix(f".{os.getpid()}")
            t.write_bytes(data)
            try:
                os.replace(t, f.with_suffix(ext))
            except PermissionError:
                t.unlink()  # another booklet is reading the same finished picture
    for again in range(40):  # Windows locks a file for a moment while another booklet writes it
        try:
            R, fit, sz = json.loads(f.with_suffix(".json").read_text())
            return f.with_suffix(".png").read_bytes(), View(np.array(R), fit, sz)
        except OSError:
            time.sleep(0.05)
    raise OSError(f"cannot read {f}")


uri = lambda b: "data:image/png;base64," + base64.b64encode(b).decode()
E = lambda s: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s, quote=False))


def arrow_svg(a, b, w=2.6, fill="#ffd400"):  # fat LEGO-like arrow from a to b, in mm
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a)
    d = (b - a) / max(L, 1e-6)
    n = np.array((-d[1], d[0]))
    hl = min(w * 1.9, L * 0.6)
    q = b - d * hl
    P = [a + n * w * 0.42, q + n * w * 0.42, q + n * w * 1.15, b, q - n * w * 1.15, q - n * w * 0.42, a - n * w * 0.42]
    return f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x, y in P)}" fill="{fill}" stroke="#111" stroke-width=".45" stroke-linejoin="round"/>'


def badge(m, w):
    c, sym = (
        (
            "#1a9c3e",
            '<path d="M-2.6 .2 L-.8 2.2 L2.8 -2.2" fill="none" stroke="#fff" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>',
        )
        if m == "ok"
        else (
            "#e4002b",
            '<path d="M-2.1 -2.1 L2.1 2.1 M2.1 -2.1 L-2.1 2.1" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/>',
        )
    )
    return f'<g transform="translate({w-6:.1f},{6})"><circle r="4.6" fill="{c}"/>{sym}</g>'


class Pic:
    """One picture. arrows: [(from, to)] in 3D; tags: [(point, text, dx, dy)] with dx, dy in mm on paper; dots: [(point, text)] = numbered circles; mark: "ok" or "no"."""

    def __init__(s, parts, new=(), arrows=(), tags=(), dots=(), mark=None, cap="", **cam):
        s.parts, s.new, s.arrows, s.tags, s.dots, s.mark, s.cap, s.cam = (
            [p for p in parts if p is not None],
            new,
            arrows,
            tags,
            dots,
            mark,
            cap,
            cam,
        )

    def html(s, w, h):
        ch = 0 if not s.cap else 5.2 if len(s.cap) < w / 2.0 else 9.4
        ph = h - ch
        b, v = shot(s.parts, w, ph, new=list(s.new), **s.cam)
        mm = lambda p: tuple(c / DOTS for c in v.at(p))
        g = []
        for a in s.arrows:
            g.append(arrow_svg(mm(a[0]), mm(a[1]), *(a[2:] or ())))
        for p, t, dx, dy in s.tags:
            x, y = mm(p)
            X, Y = x + dx, y + dy
            lines = t.split("|")
            fs = 3.3
            tw = max(sum(0.72 if c.isupper() else 0.56 for c in l) for l in lines) * fs + 2.4
            th = len(lines) * fs * 1.18 + 1.4
            X = min(max(X, tw / 2 + 0.4), w - tw / 2 - 0.4)
            Y = min(max(Y, th / 2 + 0.4), ph - th / 2 - 0.4)
            if abs(dx) + abs(dy) > 0:
                g.append(
                    f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{X:.2f}" y2="{Y:.2f}" stroke="#111" stroke-width=".5"/><circle cx="{x:.2f}" cy="{y:.2f}" r=".75" fill="#111"/>'
                )
            g.append(
                f'<rect x="{X-tw/2:.2f}" y="{Y-th/2:.2f}" width="{tw:.2f}" height="{th:.2f}" rx="1.1" fill="#fff" stroke="#111" stroke-width=".35"/>'
                + "".join(
                    f'<text x="{X:.2f}" y="{Y-th/2+.7+fs*1.18*(i+.79):.2f}" font-size="{fs}" text-anchor="middle" font-weight="{700}">{html.escape(l)}</text>'
                    for i, l in enumerate(lines)
                )
            )
        for q in s.dots:
            p, t = q[0], str(q[1])
            dx, dy = q[2:4] if len(q) > 3 else (0, 0)
            x, y = mm(p)
            X, Y = x + dx, y + dy
            if dx or dy:
                g.append(
                    f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{X:.2f}" y2="{Y:.2f}" stroke="#111" stroke-width=".45"/>'
                )
            g.append(
                f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="2.35" fill="#ffd400" stroke="#111" stroke-width=".4"/><text x="{X:.2f}" y="{Y+1.12:.2f}" font-size="3.2" text-anchor="middle" font-weight="800">{t}</text>'
            )
        if s.mark:
            g.append(badge(s.mark, w))
        cap = f'<div class="cap" style="height:{ch}mm">{E(s.cap)}</div>' if s.cap else ""
        return f'<div class="pic" style="width:{w}mm;height:{h}mm"><svg width="{w}mm" height="{ph}mm" viewBox="0 0 {w} {ph}"><image href="{uri(b)}" width="{w}" height="{ph}"/>{"".join(g)}</svg>{cap}</div>'


class Flat:  # a drawing made by hand in SVG; body(w, h) returns SVG in mm
    def __init__(s, body, cap="", mark=None):
        s.body, s.cap, s.mark = body, cap, mark

    def html(s, w, h):
        ch = 0 if not s.cap else 5.2 if len(s.cap) < w / 2.0 else 9.4
        return (
            f'<div class="pic" style="width:{w}mm;height:{h}mm"><svg width="{w}mm" height="{h-ch}mm" viewBox="0 0 {w} {h-ch}">{s.body(w, h-ch)}{badge(s.mark, w) if s.mark else ""}</svg>'
            + (f'<div class="cap" style="height:{ch}mm">{E(s.cap)}</div>' if s.cap else "")
            + "</div>"
        )


ICON = {}


def icon(name, parts, yaw=-30, pitch=28, w=20, h=16, **k):
    ICON[name] = (uri(shot(parts, w, h, yaw=yaw, pitch=pitch, pad=0.05, line=1.1, **k)[0]), w, h)


class Step:
    """parts: [(icon, how many, note)]; pics: big picture first; inset pictures are smaller ones at the bottom. say: one short line. check: green box. stop: red box."""

    def __init__(s, pic, parts=(), say="", check="", stop="", inset=(), split=0.62):
        s.pic, s.parts, s.say, s.check, s.stop, s.inset, s.split = pic, parts, say, check, stop, inset, split


class Book:
    def __init__(s, title, color):
        s.title, s.color, s.pages, s.n, s.bag, s.items, s.first = title, color, [], 0, "", {}, {}

    def raw(s, body, cls=""):
        s.pages.append(f'<section class="page {cls}">{body}<div class="pn">@PN@</div></section>')

    def head(s, big, small=""):
        return f"<h1>{E(big)}</h1>" + (f'<p class="lead">{E(small)}</p>' if small else "")

    def restart(s, bag):
        s.n, s.bag = 0, bag
        s.items.setdefault(bag, [])
        s.first[bag] = len(s.pages)

    def cell(s, st, w, h):
        s.n += 1
        s.items.setdefault(s.bag, []).extend(st.parts)
        top = 17.5 if st.parts else 13.5
        foot = 0
        F = ""
        for k, t in (("say", st.say), ("check", st.check), ("stop", st.stop)):
            if t:
                ln = max(1, math.ceil(len(t.replace("*", "")) * 1.93 / (w - (6 if k == "say" else 14))))
                hh = (1.2 if k == "say" else 3.6) + ln * 4.6
                foot += hh + 1.2
                F += (
                    f'<div class="{k}" style="height:{hh:.1f}mm">'
                    + ("" if k == "say" else "<i>✓</i>" if k == "check" else "<i>!</i>")
                    + f"<span>{E(t)}</span></div>"
                )
        P = "".join(
            f'<div class="pt"><img src="{ICON[n][0]}" style="height:{11.6}mm"><b>{c}x</b>'
            + (f"<em>{E(e[0])}</em>" if e else "")
            + "</div>"
            for n, c, *e in st.parts
        )
        body = h - top - foot - 1.5
        pics = ""
        if st.inset:
            tall = h > w * 1.02 or w < 120
            k = len(st.inset)
            iw = (w - 3 * (k - 1)) / k if tall else w * (1 - st.split) - 3
            ih = body * (1 - st.split) - 2 if tall else (body - 3 * (k - 1)) / k
            bw, bh = (w, body * st.split) if tall else (w * st.split, body)
            pics = (
                f'<div class="{"col" if tall else "row"}">{st.pic.html(round(bw, 1), round(bh, 1))}<div class="{"row" if tall else "col"} ins">'
                + "".join(f'<div class="box">{q.html(round(iw-1.4, 1), round(ih-1.4, 1))}</div>' for q in st.inset)
                + "</div></div>"
            )
        else:
            pics = st.pic.html(round(w, 1), round(body, 1))
        return (
            f'<div class="cell" style="width:{w}mm;height:{h}mm"><div class="top" style="height:{top}mm"><div class="num">{s.n}</div>'
            + (f'<div class="parts">{P}</div>' if P else "")
            + f'</div>{pics}<div class="foot">{F}</div></div>'
        )

    def page(s, *steps, cols=None, title=None):
        k = len(steps)
        cols = cols or (1 if k == 1 else 2 if k in (2, 4) else 3)
        rows = -(-k // cols)
        W, H = 279.0, 187.0 - (11 if title else 0)
        w, h = (W - 6 * (cols - 1)) / cols, (H - 5 * (rows - 1)) / rows
        s.raw(
            f'<div class="bagtag">{E(s.bag)}</div>'
            + (f"<h2>{E(title)}</h2>" if title else "")
            + f'<div class="grid" style="grid-template-columns:repeat({cols},{w}mm)">'
            + "".join(s.cell(q, round(w, 1), round(h, 1)) for q in steps)
            + "</div>"
        )

    def write(s, name):
        out = ROOT / "build/man" / f"{name}.html"
        out.write_text(
            f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{E(s.title)}</title><style>{CSS.replace("ACCENT", s.color)}</style>'
            + "".join(q.replace("@PN@", str(i + 1)) for i, q in enumerate(s.pages))
            + "</html>",
            encoding="utf-8",
        )
        return out


CSS = """
@page{size:297mm 210mm;margin:0} *{box-sizing:border-box;margin:0;padding:0} body{font:4.0mm/1.18 Arial,"Helvetica Neue",sans-serif;color:#111;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:297mm;height:210mm;background:#e3edf4;position:relative;overflow:hidden;page-break-after:always;padding:9mm 9mm 0} .pn{position:absolute;right:7mm;bottom:4mm;font:800 5.4mm Arial} .bagtag{position:absolute;left:9mm;bottom:4.2mm;font:700 3.5mm Arial;color:#4b5b68}
.grid{display:grid;gap:5mm 6mm} .cell{display:flex;flex-direction:column;overflow:hidden} .top{display:flex;gap:4mm;align-items:flex-start} .num{font:900 13.5mm/12.5mm "Arial Black",Arial;letter-spacing:-.6mm;min-width:11mm}
.parts{display:flex;gap:3mm;background:#cfe2ef;border:.35mm solid #5d7688;border-radius:1.6mm;padding:.9mm 2.4mm .5mm;height:16.8mm;align-items:flex-end} .pt{position:relative;text-align:center;min-width:10mm} .pt img{display:block;margin:0 auto} .pt b{font:800 3.6mm/3.4mm Arial;float:left} .pt em{font:700 2.9mm/3.4mm Arial;margin-left:1mm;white-space:nowrap}
.pic svg{display:block;overflow:hidden} .cap{font:700 3.5mm/4.3mm Arial;text-align:center;padding-top:.6mm} .row{display:flex;gap:3mm} .col{display:flex;flex-direction:column;gap:2mm} .box{background:#fff;border:.4mm solid #5d7688;border-radius:1.8mm;padding:.3mm;overflow:hidden}
.foot{margin-top:auto} .say{font:700 4.05mm/4.6mm Arial;padding:.4mm 1mm} .check,.stop{display:flex;gap:2mm;align-items:center;border-radius:1.6mm;font:700 3.75mm/4.5mm Arial;padding:0 2.4mm;margin-top:1.2mm;background:#fff;border:.5mm solid} .check{border-color:#1a9c3e} .stop{border-color:#e4002b} .check i,.stop i{flex:none;font:900 4.2mm/6mm Arial;width:6mm;height:6mm;border-radius:50%;color:#fff;text-align:center;background:#1a9c3e} .stop i{background:#e4002b}
h1{font:900 10mm/11mm "Arial Black",Arial;letter-spacing:-.3mm} h2{font:900 6.6mm/8.4mm "Arial Black",Arial;min-height:11mm;padding-bottom:1.6mm} .lead{font:400 4.6mm/6mm Arial;margin-top:1.5mm;max-width:230mm}
.bag{background:ACCENT} .bag .bagno{font:900 78mm/70mm "Arial Black",Arial;color:#fff;-webkit-text-stroke:1.3mm #111;letter-spacing:-3mm} .items{display:grid;gap:2.4mm} .it{background:#fff;border:.35mm solid #5d7688;border-radius:1.8mm;padding:1.4mm 2mm;display:flex;gap:2.2mm;align-items:center;overflow:hidden} .it .im{flex:none;width:21mm;text-align:center} .it img{max-width:21mm;max-height:15mm} .it b.c{font:900 4.6mm/5mm Arial;display:block} .it .nm{font:800 3.35mm/3.9mm Arial} .it .bw{font:400 3.0mm/3.5mm Arial;color:#222} table{border-collapse:collapse;font:3.75mm/4.6mm Arial;background:#fff} td,th{border:.3mm solid #7d93a3;padding:1.3mm 2.2mm;text-align:left;vertical-align:middle} th{background:#cfe2ef;font-weight:800}
.card{background:#fff;border:.4mm solid #5d7688;border-radius:2.4mm;padding:3mm}
"""


def browser():
    """Edge, Chrome or Chromium: any of them turns the HTML file into a PDF."""
    names = "msedge google-chrome chrome chromium chromium-browser".split()
    usual = [
        "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
        "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
        "C:/Program Files/Google/Chrome/Application/chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    found = [p for p in usual if pathlib.Path(p).exists()] + [p for p in map(shutil.which, names) if p]
    if not found:
        sys.exit("No Edge, Chrome or Chromium found. One of them is needed to make the PDF.")
    return found[0]


def pdf(html_file, out):
    profile = f"{ROOT/'build/edge'}_{pathlib.Path(out).stem}"
    subprocess.run(
        [
            browser(),
            "--headless=new",
            f"--user-data-dir={profile}",
            "--no-pdf-header-footer",
            f"--print-to-pdf={out}",
            pathlib.Path(html_file).as_uri(),
        ],
        check=True,
        capture_output=True,
        timeout=120,
    )
