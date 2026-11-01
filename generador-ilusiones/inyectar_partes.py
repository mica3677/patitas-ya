#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Copia las figuras de figuras_partes.py dentro de index.html (entre /*PARTES-BEGIN*/ y /*PARTES-END*/). Uso: python3 inyectar_partes.py [archivo.html ...]"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figuras_partes as f


def redondea(o):
    if isinstance(o, float): return round(o, 4)
    if isinstance(o, list): return [redondea(x) for x in o]
    if isinstance(o, dict): return {k: redondea(v) for k, v in o.items()}
    return o


bloque = "/*PARTES-BEGIN*/const PARTES = " + json.dumps(redondea(f.SPEC), separators=(",", ":")) + ";/*PARTES-END*/"
for ruta in sys.argv[1:] or [os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")]:
    t = open(ruta, encoding="utf-8").read()
    if "/*PARTES-BEGIN*/" in t: t = re.sub(r"/\*PARTES-BEGIN\*/.*?/\*PARTES-END\*/", lambda m: bloque, t, flags=re.S)
    else: t = t.replace("// PARTES-AQUI", bloque, 1)
    open(ruta, "w", encoding="utf-8").write(t); print("listo", ruta)
