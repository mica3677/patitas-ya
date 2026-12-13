import sys, numpy as np
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
K = np.array([250, 5, 250], np.float32)
R, G, B = a[...,0], a[...,1], a[...,2]
m = np.minimum(R, B) - G
lo, hi = 25.0, 200.0
alpha = 1 - np.clip((m - lo) / (hi - lo), 0, 1)
# achicar 1 px el borde y suavizar
A = Image.fromarray((alpha*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
alpha = np.asarray(A).astype(np.float32)/255
# recuperar el color real del pelo quitando la mezcla con el magenta
al = np.clip(alpha, 0.05, 1)[...,None]
fg = (a - (1-al)*K) / al
fg = fg.clip(0, 255)
R, G, B = fg[...,0], fg[...,1], fg[...,2]
exc = np.clip(np.minimum(R, B) - G, 0, None)
fg[...,0] -= exc; fg[...,2] -= exc
edge = alpha < 0.97
fg[...,1] = np.where(edge, np.minimum(fg[...,1], np.maximum(fg[...,0], fg[...,2])), fg[...,1])
alpha = np.clip((alpha - 0.12) / 0.88, 0, 1)
out = np.dstack([fg.clip(0,255), alpha*255]).astype(np.uint8)
out[out[...,3]==0]=0
im = Image.fromarray(out, "RGBA")
im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
im.save(dst, optimize=True)
print(im.size)
