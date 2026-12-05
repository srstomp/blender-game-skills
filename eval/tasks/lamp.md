Make a low-poly street lamp for a Godot 4 game whose shader colours meshes by palette index.

- About 3 m tall, base centred on the origin and sitting on the floor.
- No textures. Each face carries its palette swatch index in vertex colour red as index / 15 (green and blue 0, alpha 1).
- Base: swatch 6. Post: swatch 12. Light housing: swatch 11. No other indices.
- At most 800 triangles.
- Save it as `out/lamp.glb`.
