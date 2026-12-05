extends SceneTree
# Loads one imported glTF/GLB scene and prints what Godot built, as one JSON line prefixed "FACTS ".
# Run by godot_facts.py inside a throwaway project: godot --headless --path <proj> -s inspect.gd -- res://<file>

func _initialize():
	var path: String = OS.get_cmdline_user_args()[0]
	var packed = load(path)
	if packed == null:
		print("FACTS " + JSON.stringify({"load_error": "Godot could not load " + path}))
		quit(1)
		return
	var scene: Node = packed.instantiate()
	root.add_child(scene)
	var facts := {"nodes": [], "animations": []}
	for n in [scene] + scene.find_children("*", "", true, false):
		facts.nodes.append(_node(n, scene))
	for ap in scene.find_children("*", "AnimationPlayer", true, false):
		for anim_name in ap.get_animation_list():
			var a: Animation = ap.get_animation(anim_name)
			var e := {"name": String(anim_name), "length": a.length, "loop": a.loop_mode != Animation.LOOP_NONE,
				"tracks": [], "bounds": []}
			for t in a.get_track_count():
				e.tracks.append(String(a.track_get_path(t)))
			ap.play(anim_name)
			for frac in [0.0, 0.25, 0.5, 0.75, 1.0]:
				ap.seek(min(a.length * frac, a.length - 0.0005), true)  # exactly length wraps to 0 on looping clips
				e.bounds.append(_bounds(scene))
			ap.stop()
			facts.animations.append(e)
	print("FACTS " + JSON.stringify(facts))
	quit()

# Scene-space transform built from local transforms (global_transform is stale in a tree that has not ticked).
func _xf(n: Node, scene: Node) -> Transform3D:
	var t := Transform3D.IDENTITY
	var cur: Node = n
	while cur != null and cur != scene.get_parent():
		if cur is Node3D:
			t = cur.transform * t
		cur = cur.get_parent()
	return t

func _box(b: AABB) -> Array:
	return [b.position.x, b.position.y, b.position.z, b.end.x, b.end.y, b.end.z]

func _bounds(scene: Node) -> Array:
	var u = null
	for m in scene.find_children("*", "MeshInstance3D", true, false):
		if m.mesh and m.is_visible_in_tree():
			var b: AABB = _xf(m, scene) * m.get_aabb()
			u = b if u == null else u.merge(b)
	return _box(u) if u != null else []

func _node(n: Node, scene: Node) -> Dictionary:
	var f := {"path": String(scene.get_path_to(n)), "name": String(n.name), "class": n.get_class(),
		"children": n.get_children().map(func(c): return c.get_class())}
	if n is Node3D:
		f["visible"] = n.is_visible_in_tree()
	if n is CollisionShape3D and n.shape:
		f["shape"] = n.shape.get_class()
	if n is MeshInstance3D and n.mesh:
		var xf := _xf(n, scene)
		f["bounds"] = _box(xf * n.get_aabb())
		var tris := 0
		var colours := {}
		var has_uv := true
		for s in n.mesh.get_surface_count():
			var arr: Array = n.mesh.surface_get_arrays(s)
			var idx = arr[Mesh.ARRAY_INDEX]
			tris += (idx.size() if idx else arr[Mesh.ARRAY_VERTEX].size()) / 3
			if arr[Mesh.ARRAY_TEX_UV] == null:
				has_uv = false
			var cols = arr[Mesh.ARRAY_COLOR]
			if cols != null:
				var verts = arr[Mesh.ARRAY_VERTEX]
				for i in cols.size():
					var c: Color = cols[i]
					var k := "%.4f %.4f %.4f %.4f" % [c.r, c.g, c.b, c.a]
					var e = colours.get(k, [0, 0.0])
					colours[k] = [e[0] + 1, e[1] + (xf * verts[i]).y]
		f["tris"] = tris
		f["has_uv"] = has_uv
		var cl := {}
		for k in colours:
			cl[k] = {"vertices": colours[k][0], "mean_height": colours[k][1] / colours[k][0]}
		f["vertex_colours"] = cl if cl.size() <= 32 else {"distinct": cl.size()}
		f["has_vertex_colours"] = not colours.is_empty()
		var mats := []
		for s in n.mesh.get_surface_count():
			var m = n.get_active_material(s)
			var md := {"name": m.resource_name if m else "(none)"}
			if m is BaseMaterial3D:
				md["albedo"] = [m.albedo_color.r, m.albedo_color.g, m.albedo_color.b, m.albedo_color.a]
				md["uses_vertex_colour"] = m.vertex_color_use_as_albedo
				md["transparency"] = m.transparency
				if m.albedo_texture:
					var img: Image = m.albedo_texture.get_image()
					md["texture"] = [img.get_width(), img.get_height()]
			mats.append(md)
		f["materials"] = mats
	return f
