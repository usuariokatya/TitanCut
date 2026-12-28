"""Logo, icono y marca de agua de TitanCut. Necesita Impact y Arial Black (vienen con Windows)."""
import math, os
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts") + "/"
ROJO, HONDO, BLANCO, NEGRO = (224, 20, 45, 255), (138, 12, 28, 255), (245, 245, 245, 255), (17, 17, 17, 255)
fu = lambda n, z: ImageFont.truetype(F + n, z); capa = lambda w, h: Image.new("RGBA", (w, h), (0, 0, 0, 0))


def tinta(m, c): i = Image.new("RGBA", m.size, c); i.putalpha(m); return i
def mueve(m, x, y): r = Image.new("L", m.size, 0); r.paste(m, (round(x), round(y))); return r


def letras(t, z, f="impact.ttf", inc=.14, aire=0):
    """Máscara de texto inclinado, recortada a su tamaño."""
    q = fu(f, z); w = int(sum(q.getlength(c) + aire for c in t)) + z * 2; m = Image.new("L", (w, z * 2), 0); d = ImageDraw.Draw(m); x = z
    for c in t: d.text((x, z), c, font=q, fill=255, anchor="lm"); x += q.getlength(c) + aire
    m = m.transform(m.size, Image.AFFINE, (1, inc, -inc * z, 0, 1, 0), Image.BICUBIC); return m.crop(m.getbbox())


def icono(S=1024):
    im = capa(S, S); d = ImageDraw.Draw(im); r = S * .21
    d.rounded_rectangle((0, 0, S - 1, S - 1), r, fill=ROJO)
    forma = im.getchannel("A")
    # corte: recta que cruza el icono subiendo hacia la derecha
    ang = math.radians(-17); ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux; cx, cy = S * .5, S * .53; g = S * .021; des = S * .055
    def mitad(lado, sep):
        m = Image.new("L", (S, S), 0); a = (cx - ux * S * 2 + nx * sep * lado, cy - uy * S * 2 + ny * sep * lado); b = (cx + ux * S * 2 + nx * sep * lado, cy + uy * S * 2 + ny * sep * lado)
        ImageDraw.Draw(m).polygon([a, b, (b[0] + nx * lado * S * 3, b[1] + ny * lado * S * 3), (a[0] + nx * lado * S * 3, a[1] + ny * lado * S * 3)], fill=255); return m
    im.paste(HONDO, (0, 0), ImageChops.multiply(forma, mitad(1, 0)))
    t = letras("TK", round(S * .74)); m = Image.new("L", (S, S), 0); m.paste(t, (round((S - t.width) / 2 - S * .012), round((S - t.height) / 2 - S * .005)))
    for lado, dx in ((-1, des * .5), (1, -des * .5)):
        k = mueve(ImageChops.multiply(m, mitad(lado, g)), dx * ux, dx * uy)
        so = Image.new("L", (S, S), 0)
        for i in range(round(S * .032)): so = ImageChops.lighter(so, mueve(k, i, i))
        im.alpha_composite(tinta(ImageChops.multiply(so, forma), NEGRO)); im.alpha_composite(tinta(k, BLANCO))
    h = Image.new("L", (S, S), 0); q = ImageDraw.Draw(h); L = [(cx + ux * s * S + nx * o, cy + uy * s * S + ny * o) for s, o in ((-1, 0), (.2, -g * .42), (1, 0), (.2, g * .42))]; q.polygon(L, fill=255)
    im.alpha_composite(tinta(ImageChops.multiply(h, forma), BLANCO)); return im


def cinta(t, z, fondo=BLANCO, col=NEGRO):
    q = fu("ariblk.ttf", z); w = int(sum(q.getlength(c) + z * .08 for c in t)); im = capa(w + z * 2, int(z * 1.75)); d = ImageDraw.Draw(im); k = z * .22
    d.polygon([(k, 0), (im.width - 1, 0), (im.width - k, im.height - 1), (0, im.height - 1)], fill=fondo); x = z
    for c in t: d.text((x, im.height * .49), c, font=q, fill=col, anchor="lm"); x += q.getlength(c) + z * .08
    return im.rotate(2, Image.BICUBIC, expand=True)


def nombre(z=300, borde=False):
    a, b = letras("Titan", z), letras("Cut", z); h = max(a.height, b.height); s = round(z * .04); w = a.width + b.width + round(z * .03); ci = cinta("BY TITANKATYA19", round(z * .2)); p = round(z * .1)
    im = capa(max(w, ci.width) + p * 3, h + int(ci.height * .92) + p * 2); xb = p + a.width + round(z * .03)
    for m, x, c, so in ((a, p, BLANCO, ROJO), (b, xb, ROJO, BLANCO)):
        y = p + h - m.height; im.alpha_composite(tinta(m, NEGRO if borde else so), (x + s, y + s)); im.alpha_composite(tinta(m, c), (x, y))
    im.alpha_composite(ci, (p, p + h - round(z * .02)))
    return im.crop(im.getbbox())


def con_filo(im, g, col=NEGRO):
    b = capa(im.width + g * 4, im.height + g * 4); b.alpha_composite(im, (g * 2, g * 2)); a = b.getchannel("A").filter(ImageFilter.MaxFilter(g * 2 + 1)).filter(ImageFilter.GaussianBlur(1)); r = tinta(a, col); r.alpha_composite(b); return r


def junto(ic, no, k=.8):
    H = ic.height; n = no.resize((round(no.width * H * k / no.height), round(H * k)), Image.LANCZOS); im = capa(H + round(H * .13) + n.width, H); im.alpha_composite(ic); im.alpha_composite(n, (H + round(H * .13), round(H * (1 - k) / 2))); return im


if __name__ == "__main__":
    ic = icono(); ic.save(D + "/logo_1024.png"); ic.resize((256, 256), Image.LANCZOS).save(D + "/icono.png")
    ic.save(D + "/icono.ico", sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
    L = junto(ic, nombre()); L.resize((round(L.width * 240 / L.height), 240), Image.LANCZOS).save(D + "/logo.png")
    w = con_filo(junto(ic.resize((400, 400), Image.LANCZOS), nombre(200, True)), 5); w.resize((800, round(w.height * 800 / w.width)), Image.LANCZOS).save(D + "/marca_agua.png")
    W, H = 1280, 640; b = Image.new("RGBA", (W, H), NEGRO); d = ImageDraw.Draw(b); q = fu("impact.ttf", 34); t = "TITANKATYA19  ×  " * 9
    f = Image.new("RGBA", (W + 300, 58), ROJO); ImageDraw.Draw(f).text((0, 29), t, font=q, fill=NEGRO, anchor="lm"); f = f.rotate(3, Image.BICUBIC, expand=True); b.alpha_composite(f, (-120, 10)); b.alpha_composite(f, (-60, H - 150))
    l = L.resize((980, round(L.height * 980 / L.width)), Image.LANCZOS); b.alpha_composite(l, ((W - 980) // 2, (H - l.height) // 2)); b.convert("RGB").save(D + "/portada.png")
