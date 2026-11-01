#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Figuras armadas con piezas (elipsoides, tubos, cajas, discos...). Cada figura es una lista de piezas con color (grupo 1 / grupo 0).
La MISMA definicion la leen el programa de video (muestrear) y la pagina (inyectar_partes.py la copia al HTML),
asi que la figura de la vista previa y la del video salen iguales.

Piezas ("t"):
  E  elipsoide (superficie)   c, r=[rx,ry,rz], wob=[amplitud, ondas_a, ondas_b] para surcos, rot
  P  parche sobre un elipsoide  h=[cx,cy,cz,rx,ry,rz], u,v,ru,rv (grados), mode: fill|ring|arc|radial
  D  disco vertical (mira a +z)  c, r=[rx,ry], mode: fill|ring
  U  disco horizontal            c, r, mode: fill|ring
  C  cono / cilindro (eje y)     c, r0 (abajo), r1 (arriba), h, rot
  T  tubo por una poligonal      pts, r  (o [r0, r1])
  B  caja (aristas + caras)      c, h=[hx,hy,hz], rot
  R  anillo / toro               c, R, r, axis: x|y|z
  L  segmentos                   segs=[[a,b],...]
  Y  prisma de poligono          poly=[[x,y],...], z=[z0,z1]
Comunes: g (grupo de color), w (peso = cantidad de puntos), cl=[xmin,xmax,ymin,ymax,zmin,zmax] recorte, rot=[rx,ry,rz] en grados.
"""
import math
import numpy as np


def _e(c, r, g=1, w=10, **k): return dict(t="E", c=c, r=r, g=g, w=w, **k)
def _p(h, u, v, ru, rv, g=0, w=4, mode="fill", **k): return dict(t="P", h=h, u=u, v=v, ru=ru, rv=rv, g=g, w=w, mode=mode, **k)
def _d(c, r, g=0, w=3, mode="fill", **k): return dict(t="D", c=c, r=r, g=g, w=w, mode=mode, **k)
def _u(c, r, g=0, w=3, mode="fill", **k): return dict(t="U", c=c, r=r, g=g, w=w, mode=mode, **k)
def _c(c, r0, r1, h, g=1, w=8, **k): return dict(t="C", c=c, r0=r0, r1=r1, h=h, g=g, w=w, **k)
def _t(pts, r, g=1, w=4, **k): return dict(t="T", pts=pts, r=r, g=g, w=w, **k)
def _b(c, h, g=1, w=10, **k): return dict(t="B", c=c, h=h, g=g, w=w, **k)
def _r(c, R, r, axis="y", g=1, w=4, **k): return dict(t="R", c=c, R=R, r=r, axis=axis, g=g, w=w, **k)
def _l(segs, g=0, w=3, **k): return dict(t="L", segs=segs, g=g, w=w, **k)
def _y(poly, z, g=1, w=10, **k): return dict(t="Y", poly=poly, z=z, g=g, w=w, **k)


def _pinguino():
    B = [0, 0, 0, .52, .78, .46]
    return dict(s=1.0, dy=0, parts=[
        _e([0, 0, 0], [.52, .78, .46], 1, 34),
        _p(B, 0, -8, 40, 56, 0, 18), _p(B, 0, -8, 40, 56, 0, 4, "ring"),
        _p(B, -17, 40, 6, 7, 0, 3), _p(B, 17, 40, 6, 7, 0, 3), _p(B, -17, 40, 9, 10, 0, 2, "ring"), _p(B, 17, 40, 9, 10, 0, 2, "ring"),
        _c([0, .36, .5], .075, 0, .2, 0, 5, rot=[90, 0, 0]),
        _e([-.57, -.05, 0], [.1, .38, .2], 1, 6, rot=[0, 0, 22]), _e([.57, -.05, 0], [.1, .38, .2], 1, 6, rot=[0, 0, -22]),
        _e([-.2, -.78, .2], [.18, .04, .26], 0, 4), _e([.2, -.78, .2], [.18, .04, .26], 0, 4),
    ])


def _ballena():
    B = [0, -.1, 0, .9, .46, .46]
    spout = lambda s: [[.62 + s * .0, .38, 0], [.62, .7, 0], [.62 + s * .22, .98, 0], [.62 + s * .42, .88, 0]]
    return dict(s=.95, dy=-.05, parts=[
        _e([0, -.1, 0], [.9, .46, .46], 1, 38),
        _e([0, -.1, 0], [.905, .465, .465], 0, 14, cl=[-9, 9, -9, -.2, -9, 9]),
        _t([[-.75, -.08, 0], [-.98, .12, 0], [-1.02, .32, 0]], [.14, .06], 1, 7),
        _e([-1.03, .38, 0], [.14, .04, .4], 1, 10, rot=[0, 0, 12]),
        _e([.15, -.34, .42], [.28, .05, .1], 1, 4, rot=[0, 0, -28]),
        _p(B, 70, 8, 5, 5, 0, 3), _p(B, 70, 8, 8, 8, 0, 2, "ring"), _p(B, 62, -10, 22, 6, 0, 3, "arc", dv=-1),
        _t(spout(1), .035, 0, 4), _t([[.62, .38, 0], [.62, .7, 0], [.62 - .22, .98, 0], [.62 - .42, .88, 0]], .035, 0, 4),
        _e([.62, 1.03, 0], [.05, .05, .05], 0, 1),
    ])


def _astronauta():
    H = [0, .42, 0, .5, .5, .5]; T = [0, -.35, 0, .42, .46, .3]
    return dict(s=.88, dy=.1, parts=[
        _e([0, .42, 0], [.5, .5, .5], 1, 24),
        _p(H, 0, 2, 54, 38, 0, 14), _p(H, 0, 2, 54, 38, 0, 5, "ring"), _p(H, -22, 20, 14, 8, 1, 2),
        _e([0, -.35, 0], [.42, .46, .3], 1, 15),
        _p(T, 0, 10, 30, 22, 0, 3, "ring"), _p(T, -12, 22, 5, 5, 0, 1), _p(T, 12, 22, 5, 5, 0, 1),
        _b([0, -.3, -.38], [.3, .36, .12], 0, 8),
        _t([[-.4, -.1, 0], [-.62, -.35, .12]], .09, 1, 4), _t([[.4, -.1, 0], [.62, -.35, .12]], .09, 1, 4),
        _e([-.64, -.4, .14], [.1, .1, .1], 0, 1), _e([.64, -.4, .14], [.1, .1, .1], 0, 1),
        _t([[-.18, -.75, 0], [-.18, -1.0, .05]], .12, 1, 4), _t([[.18, -.75, 0], [.18, -1.0, .05]], .12, 1, 4),
        _e([-.18, -1.05, .08], [.14, .08, .2], 0, 2), _e([.18, -1.05, .08], [.14, .08, .2], 0, 2),
    ])


def _robot():
    return dict(s=.8, dy=-.05, parts=[
        _b([0, .5, 0], [.5, .4, .42], 1, 26),
        _d([-.22, .55, .43], [.12, .12], 0, 4), _d([.22, .55, .43], [.12, .12], 0, 4), _d([-.22, .55, .43], [.16, .16], 0, 3, "ring"), _d([.22, .55, .43], [.16, .16], 0, 3, "ring"),
        _l([[[-.18 + .09 * k, .28, .43], [-.18 + .09 * k, .38, .43]] for k in range(5)] + [[[-.2, .28, .43], [.2, .28, .43]], [[-.2, .38, .43], [.2, .38, .43]]], 0, 5),
        _l([[[0, .9, 0], [0, 1.08, 0]]], 0, 2), _e([0, 1.14, 0], [.07, .07, .07], 0, 3),
        _b([-.58, .5, 0], [.07, .14, .14], 0, 3), _b([.58, .5, 0], [.07, .14, .14], 0, 3),
        _c([0, .05, 0], .12, .12, .14, 0, 2),
        _b([0, -.35, 0], [.4, .35, .3], 1, 22),
        _d([0, -.3, .31], [.22, .14], 0, 4, "ring"), _d([-.08, -.3, .31], [.04, .04], 0, 1), _d([.08, -.3, .31], [.04, .04], 0, 1),
        _t([[-.42, -.2, 0], [-.7, -.5, .1]], .07, 0, 4), _t([[.42, -.2, 0], [.7, -.5, .1]], .07, 0, 4),
        _e([-.72, -.54, .1], [.09, .09, .09], 0, 1), _e([.72, -.54, .1], [.09, .09, .09], 0, 1),
        _b([-.18, -.9, 0], [.1, .2, .1], 1, 5), _b([.18, -.9, 0], [.1, .2, .1], 1, 5),
    ])


def _alien():
    H = [0, .25, 0, .62, .72, .55]
    return dict(s=.92, dy=.05, parts=[
        _e([0, .25, 0], [.62, .72, .55], 1, 38),
        _p(H, -24, -4, 13, 21, 0, 8), _p(H, 24, -4, 13, 21, 0, 8), _p(H, -24, -4, 16, 25, 0, 4, "ring"), _p(H, 24, -4, 16, 25, 0, 4, "ring"),
        _p(H, -27, 6, 4, 6, 1, 1), _p(H, 21, 6, 4, 6, 1, 1),
        _p(H, -5, -34, 2, 3, 0, 1), _p(H, 5, -34, 2, 3, 0, 1), _p(H, 0, -48, 14, 5, 0, 3, "arc", dv=-1),
        _e([0, -.55, 0], [.26, .38, .2], 1, 11),
        _t([[-.24, -.4, 0], [-.5, -.62, .1]], .05, 1, 3), _t([[.24, -.4, 0], [.5, -.62, .1]], .05, 1, 3),
        _t([[-.1, -.85, 0], [-.1, -1.05, .05]], .06, 1, 2), _t([[.1, -.85, 0], [.1, -1.05, .05]], .06, 1, 2),
        _t([[-.2, .9, 0], [-.34, 1.15, 0]], .02, 0, 2), _t([[.2, .9, 0], [.34, 1.15, 0]], .02, 0, 2), _e([-.35, 1.18, 0], [.05, .05, .05], 0, 2), _e([.35, 1.18, 0], [.05, .05, .05], 0, 2),
    ])


def _taza():
    steam = lambda x0, ph: [[x0 + .09 * math.sin(ph + k * .9), .5 + k * .11, .04 * math.cos(ph + k * .9)] for k in range(8)]
    return dict(s=.95, dy=0, parts=[
        _c([0, 0, 0], .38, .5, .8, 1, 26), _r([0, .4, 0], .5, .012, "y", 1, 5),
        _u([0, .34, 0], .46, 0, 10), _u([0, .34, 0], .46, 0, 4, "ring"),
        _r([.5, .05, 0], .22, .045, "z", 1, 8, cl=[.52, 9, -9, 9, -9, 9]),
        _c([0, -.46, 0], .6, .72, .1, 0, 8), _r([0, -.41, 0], .72, .012, "y", 0, 3),
        _t(steam(-.2, 0), .035, 0, 5), _t(steam(0, 2.1), .035, 0, 5), _t(steam(.2, 4.2), .035, 0, 5),
    ])


def _murcielago():
    wing = lambda s: [[s * x, y] for x, y in [(.15, .18), (.55, .5), (1.0, .62), (.95, .2), (.8, .0), (.72, .22), (.55, .02), (.42, .2), (.28, -.1), (.15, -.1)]]
    bones = lambda s: [[[s * .15, .15, 0], [s * 1.0, .62, 0]], [[s * .15, .12, 0], [s * .95, .2, 0]], [[s * .15, .1, 0], [s * .55, .02, 0]], [[s * .15, .05, 0], [s * .28, -.1, 0]]]
    H = [0, .32, 0, .17, .15, .15]
    return dict(s=.95, dy=-.05, parts=[
        _e([0, 0, 0], [.2, .28, .18], 1, 10), _e([0, .32, 0], [.17, .15, .15], 1, 6),
        _c([-.1, .5, 0], .06, 0, .2, 1, 2), _c([.1, .5, 0], .06, 0, .2, 1, 2),
        _p(H, -26, 8, 8, 9, 0, 2), _p(H, 26, 8, 8, 9, 0, 2), _p(H, -6, -22, 3, 5, 0, 1), _p(H, 6, -22, 3, 5, 0, 1),
        _y(wing(-1), [-.015, .015], 0, 34), _y(wing(1), [-.015, .015], 0, 34),
        _l(bones(-1), 1, 5), _l(bones(1), 1, 5),
    ])


def _cactus():
    ridges = [[[.3 * math.sin(k * math.pi / 4), -.8, .3 * math.cos(k * math.pi / 4)], [.26 * math.sin(k * math.pi / 4), .6, .26 * math.cos(k * math.pi / 4)]] for k in range(8)]
    return dict(s=.95, dy=.1, parts=[
        _c([0, -.1, 0], .3, .26, 1.4, 1, 24), _e([0, .6, 0], [.26, .2, .26], 1, 4), _l(ridges, 0, 9),
        _t([[-.28, 0, 0], [-.6, 0, 0], [-.72, .1, 0], [-.72, .5, 0]], .11, 1, 9), _e([-.72, .56, 0], [.11, .1, .11], 1, 2),
        _t([[.26, .2, 0], [.56, .2, 0], [.68, .3, 0], [.68, .75, 0]], .11, 1, 9), _e([.68, .81, 0], [.11, .1, .11], 1, 2),
        _r([0, .82, 0], .1, .04, "y", 0, 3), _e([0, .84, 0], [.07, .05, .07], 0, 2),
        _c([0, -.95, 0], .38, .48, .35, 0, 12), _r([0, -.78, 0], .5, .05, "y", 0, 4),
    ])


def _velero():
    return dict(s=.9, dy=.05, parts=[
        _y([[-.9, 0], [.9, 0], [.6, -.3], [-.6, -.3]], [-.2, .2], 1, 26), _y([[-.9, 0], [.9, 0], [.92, .05], [-.92, .05]], [-.22, .22], 0, 3),
        _c([0, .55, 0], .02, .02, 1.3, 0, 4),
        _y([[.05, 1.15], [.05, .1], [.7, .1]], [-.012, .012], 0, 15), _y([[-.05, 1.0], [-.05, .1], [-.75, .1]], [-.012, .012], 0, 13),
        _y([[0, 1.2], [0, 1.3], [.2, 1.25]], [-.012, .012], 1, 2),
        _u([0, -.32, 0], 1.0, 0, 6, "ring"), _u([0, -.32, 0], 1.18, 0, 5, "ring"), _u([0, -.32, 0], 1.36, 0, 4, "ring"),
    ])


def _ojo():
    B = [0, 0, 0, .8, .8, .8]
    return dict(s=1.0, dy=0, parts=[
        _e([0, 0, 0], [.8, .8, .8], 1, 22),
        _p(B, 0, 0, 40, 40, 0, 8, "ring"), _p(B, 0, 0, 31, 31, 0, 5, "ring"), _p(B, 0, 0, 22, 22, 0, 4, "ring"), _p(B, 0, 0, 40, 40, 0, 12, "radial", ri=.45, nl=36),
        _p(B, 0, 0, 13, 13, 0, 3, "ring"), _p(B, -14, 16, 5, 5, 0, 3),
        _p(B, 0, 62, 62, 8, 0, 9, "arc", dv=1), _p(B, 0, -60, 60, 8, 0, 5, "arc", dv=-1),
    ])


def _cerebro():
    return dict(s=1.0, dy=.05, parts=[
        _e([-.27, .05, 0], [.44, .52, .74], 1, 38, lines=[7, 5, .3], wob=[.035, 11, 8]), _e([.27, .05, 0], [.44, .52, .74], 0, 38, lines=[7, 5, .3], wob=[.035, 11, 8]),
        _e([0, -.4, -.5], [.3, .2, .22], 1, 8, lines=[9, 6, .3]),
        _c([0, -.62, -.2], .09, .07, .35, 0, 4, rot=[-30, 0, 0]),
    ])


def _corona():
    parts = [_c([0, -.3, 0], .7, .7, .35, 1, 20), _r([0, -.12, 0], .7, .012, "y", 1, 4), _r([0, -.48, 0], .7, .012, "y", 1, 4), _r([0, -.4, 0], .705, .025, "y", 0, 4)]
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6; x, z = .7 * math.sin(a), .7 * math.cos(a)
        parts += [_c([x, .02, z], .13, 0, .6, 1, 6, rot=[0, 0, 0]), _e([x, .34, z], [.06, .06, .06], 0, 3)]
    for a in (0, 2.094, 4.189):
        parts.append(_e([.71 * math.sin(a), -.3, .71 * math.cos(a)], [.07, .09, .05], 0, 4))
    return dict(s=.95, dy=.1, parts=parts)


SPEC = {"penguin": _pinguino(), "whale": _ballena(), "astronaut": _astronauta(), "robot": _robot(), "alien": _alien(), "mug": _taza(),
        "bat": _murcielago(), "cactus": _cactus(), "sailboat": _velero(), "eye": _ojo(), "brain": _cerebro(), "crown": _corona()}
NOMBRES = {"penguin": "pinguino", "whale": "ballena", "astronaut": "astronauta", "robot": "robot", "alien": "alienigena", "mug": "taza",
           "bat": "murcielago", "cactus": "cactus", "sailboat": "velero", "eye": "ojo", "brain": "cerebro", "crown": "corona"}


# ------------------------------------------------------------------ muestreo (el equivalente en JS esta en index.html)
def _rot(o, rot):
    if not rot: return o
    rx, ry, rz = (math.radians(a) for a in rot); x, y, z = o
    x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
    y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
    x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
    return [x, y, z]


def _n3(v): l = math.sqrt(sum(c * c for c in v)) or 1; return [c / l for c in v]


def _punto(p, rng):
    r, g = rng.random, rng.normal; t = p["t"]
    if t == "E":
        v = _n3([g(), g(), g()]); k = 1
        if p.get("lines"):                                   # surcos: solo se quedan los puntos cerca de unas curvas onduladas (como las circunvoluciones)
            fa, fb, th = p["lines"]
            for _ in range(80):
                if abs(math.sin(fa * math.atan2(v[0], v[2]) + 2.2 * math.sin(fb * math.acos(max(-1, min(1, v[1])))))) < th: break
                v = _n3([g(), g(), g()])
        if p.get("wob"): a, fa, fb = p["wob"]; k = 1 + a * math.sin(fa * math.atan2(v[0], v[2])) * math.sin(fb * math.acos(max(-1, min(1, v[1]))))
        return [v[0] * p["r"][0] * k, v[1] * p["r"][1] * k, v[2] * p["r"][2] * k]
    if t == "P":
        h = p["h"]; th, ph = p["u"], p["v"]; m = p["mode"]; s_, a = math.sqrt(r()), r() * 2 * math.pi
        if m == "fill": du, dv = p["ru"] * s_ * math.cos(a), p["rv"] * s_ * math.sin(a)
        elif m == "ring": du, dv = p["ru"] * math.cos(a), p["rv"] * math.sin(a)
        elif m == "arc": q = r() * 2 - 1; du, dv = p["ru"] * q, p["rv"] * (1 - q * q) * p.get("dv", 1)
        else: j = int(r() * p["nl"]); a = j / p["nl"] * 2 * math.pi; s_ = p.get("ri", .3) + (1 - p.get("ri", .3)) * r(); du, dv = p["ru"] * s_ * math.cos(a), p["rv"] * s_ * math.sin(a)
        th, ph = math.radians(th + du), math.radians(ph + dv); k = 1.012
        return [h[0] + h[3] * math.cos(ph) * math.sin(th) * k, h[1] + h[4] * math.sin(ph) * k, h[2] + h[5] * math.cos(ph) * math.cos(th) * k]
    if t in ("D", "U"):
        s_, a = (math.sqrt(r()) if p["mode"] == "fill" else 1), r() * 2 * math.pi
        if t == "D": return [p["r"][0] * s_ * math.cos(a), p["r"][1] * s_ * math.sin(a), 0]
        return [p["r"] * s_ * math.cos(a), 0, p["r"] * s_ * math.sin(a)]
    if t == "C":
        a = r() * 2 * math.pi
        if r() < .25: y = .5 if r() < .5 else -.5; rr = p["r1"] if y > 0 else p["r0"]; rr += g() * .004
        else: y = r() - .5; rr = p["r0"] + (p["r1"] - p["r0"]) * (y + .5)
        return [rr * math.cos(a), y * p["h"], rr * math.sin(a)]
    if t == "T":
        P = p["pts"]; L = [math.dist(P[i], P[i + 1]) for i in range(len(P) - 1)]; q = r() * sum(L); i = 0
        while i < len(L) - 1 and q > L[i]: q -= L[i]; i += 1
        u = q / L[i] if L[i] else 0; A, B = P[i], P[i + 1]; T = _n3([B[k] - A[k] for k in range(3)])
        ref = [0, 1, 0] if abs(T[1]) < .9 else [1, 0, 0]; U = _n3(np.cross(T, ref)); V = np.cross(T, U); rr = p["r"]
        tt = (i + u) / len(L); rad = rr if not isinstance(rr, list) else rr[0] + (rr[1] - rr[0]) * tt; a = r() * 2 * math.pi
        return [A[k] + (B[k] - A[k]) * u + rad * (math.cos(a) * U[k] + math.sin(a) * V[k]) for k in range(3)]
    if t == "B":
        hx, hy, hz = p["h"]
        if r() < .7:
            ax = int(r() * 3); o = [(1 if r() < .5 else -1) * hx, (1 if r() < .5 else -1) * hy, (1 if r() < .5 else -1) * hz]; o[ax] = (r() * 2 - 1) * p["h"][ax]; return o
        ar = [hy * hz, hx * hz, hx * hy]; q = r() * sum(ar); ax = 0 if q < ar[0] else (1 if q < ar[0] + ar[1] else 2)
        o = [(r() * 2 - 1) * hx, (r() * 2 - 1) * hy, (r() * 2 - 1) * hz]; o[ax] = (1 if r() < .5 else -1) * p["h"][ax]; return o
    if t == "R":
        a, b = r() * 2 * math.pi, r() * 2 * math.pi; q = p["R"] + p["r"] * math.cos(b); s_ = p["r"] * math.sin(b)
        return {"y": [q * math.cos(a), s_, q * math.sin(a)], "z": [q * math.cos(a), q * math.sin(a), s_], "x": [s_, q * math.cos(a), q * math.sin(a)]}[p["axis"]]
    if t == "L":
        S = p["segs"]; L = [math.dist(a, b) for a, b in S]; q = r() * sum(L); i = 0
        while i < len(L) - 1 and q > L[i]: q -= L[i]; i += 1
        u = r(); return [S[i][0][k] + (S[i][1][k] - S[i][0][k]) * u + g() * .004 for k in range(3)]
    if t == "Y":
        P = p["poly"]; z0, z1 = p["z"]
        if r() < .45:
            L = [math.dist(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]; q = r() * sum(L); i = 0
            while i < len(L) - 1 and q > L[i]: q -= L[i]; i += 1
            u = q / L[i]; A, B = P[i], P[(i + 1) % len(P)]; return [A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u, z0 + (z1 - z0) * r()]
        xs, ys = [q[0] for q in P], [q[1] for q in P]
        for _ in range(60):
            x, y = min(xs) + r() * (max(xs) - min(xs)), min(ys) + r() * (max(ys) - min(ys)); c = False; j = len(P) - 1
            for i in range(len(P)):
                if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]: c = not c
                j = i
            if c: return [x, y, z0 if r() < .5 else z1]
        return [P[0][0], P[0][1], z0]


def muestrear(nombre, n, rng):
    """n puntos de la figura 'nombre' (clave de SPEC): filas [x, y, z, fijo, grupo]."""
    S = SPEC[nombre]; parts = S["parts"]; tot = sum(p["w"] for p in parts); out = []; acum = 0; hecho = 0
    for p in parts:
        acum += p["w"]; k = round(n * acum / tot) - hecho; hecho += k; c = p.get("c", [0, 0, 0]); cl = p.get("cl")
        for _ in range(k):
            for _try in range(30):
                o = _punto(p, rng); o = _rot(o, p.get("rot")); q = [o[0] + c[0], o[1] + c[1], o[2] + c[2]] if p["t"] not in ("P", "T", "L", "Y") else o
                if cl is None or (cl[0] <= q[0] <= cl[1] and cl[2] <= q[1] <= cl[3] and cl[4] <= q[2] <= cl[5]): break
            out.append([q[0] * S["s"], q[1] * S["s"] + S["dy"], q[2] * S["s"], 0, p["g"]])
    return np.array(out)
