# Run with Blender's Python: blender -b --factory-startup --python image_samples.py -- <image file>
# Prints "SAMPLES [[r,g,b], ...]": a 16x16 grid of display-space (sRGB) colours, decoded by Blender (OIIO), not by an engine.
import bpy, json, sys
img = bpy.data.images.load(sys.argv[sys.argv.index("--") + 1])
w, h = img.size
px = img.pixels[:]
out = []
for i in range(16):
    for j in range(16):
        x, y = int((i + 0.5) * w / 16), int((j + 0.5) * h / 16)
        k = (y * w + x) * 4
        out.append(px[k:k + 3])
lin = img.colorspace_settings.name.lower() not in ("srgb", "srgb_rec709_scene")
to_srgb = lambda c: 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
print("SAMPLES " + json.dumps([[to_srgb(c) for c in s] if lin else list(s) for s in out]))
