import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
img = bpy.data.images.new('t', 64, 64)
img.pixels[:] = [0.5, 0.2, 0.1, 1.0] * (64 * 64)
img.filepath_raw = out; img.file_format = 'JPEG'; img.save()
d = open(out, 'rb').read(); i = d.find(b'ICC_PROFILE\x00')
print('ICC sequence number', d[i + 12], 'of', d[i + 13])
