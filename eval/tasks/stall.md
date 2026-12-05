Make a market stall for a Godot 4 game whose shader colours meshes by palette index.

- A counter about 1 m tall, two posts about 2.2 m tall, and a sloped awning on top of the posts.
- Each face carries its palette swatch index in vertex colour red as index / 15 (green and blue 0, alpha 1). Counter: swatch 6. Posts: swatch 4. Awning: swatch 7. No other indices, no textures.
- Every mesh uses one material named `M_Palette`; the game swaps it for its palette shader.
- Save it as `out/stall.glb`.
