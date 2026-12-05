extends SceneTree
# Imports one glTF/GLB the way Godot does and prints the facts a checker needs as one JSON line.
# Usage: godot --headless --path <project> -s inspect_godot.gd -- res://asset.glb

func _initialize():
	var path: String = OS.get_cmdline_user_args()[0]
	var packed = load(path)
	if packed == null:
		print("FACTS " + JSON.stringify({"load_error": path}))
		quit(1)
		return
	var scene: Node = packed.instantiate()
	root.add_child(scene)
	var facts := {"nodes": [], "animations": []}
	for n in [scene] + scene.find_children("*", "", true, false):
		facts.nodes.append(_node_facts(n, scene))
	for ap in scene.find_children("*", "AnimationPlayer", true, false):
		for anim_name in ap.get_animation_list():
			var a: Animation = ap.get_animation(anim_name)
			var entry := {"name": String(anim_name), "length": a.length, "loop": a.loop_mode != Animation.LOOP_NONE, "tracks": a.get_track_count()}
			ap.play(anim_name)
			var at := []  # mesh bounds and yaw (rotation about +Y, degrees) at 17 evenly spaced times, 0 .. end
			for k in 17:
				ap.seek(min(a.length * k / 16.0, a.length - 0.0005), true)  # exactly length wraps to 0 on looping clips
				var yaw := {}
				for m in scene.find_children("*", "MeshInstance3D", true, false):
					var bx: Vector3 = _xf(m, scene).basis.x
					yaw[String(scene.get_path_to(m))] = rad_to_deg(atan2(-bx.z, bx.x))
				at.append({"aabb": _mesh_aabbs(scene), "yaw": yaw})
			entry["samples"] = at
			entry["aabb_at"] = [at[0].aabb, at[4].aabb, at[8].aabb, at[12].aabb, at[16].aabb]
			entry["aabb_start"] = at[0].aabb
			entry["aabb_end"] = at[16].aabb
			ap.stop()
			facts.animations.append(entry)
	print("FACTS " + JSON.stringify(facts))
	quit()

func _mesh_aabbs(scene: Node) -> Dictionary:
	var d := {}
	for m in scene.find_children("*", "MeshInstance3D", true, false):
		d[String(scene.get_path_to(m))] = _aabb(_xf(m, scene) * m.get_aabb())
	return d

# Scene-space transform from local transforms; global_transform is stale in a tree that has not ticked.
func _xf(n: Node, scene: Node) -> Transform3D:
	var t := Transform3D.IDENTITY
	var cur: Node = n
	while cur != null and cur != scene.get_parent():
		if cur is Node3D:
			t = cur.transform * t
		cur = cur.get_parent()
	return t

func _aabb(b: AABB) -> Array:
	return [b.position.x, b.position.y, b.position.z, b.end.x, b.end.y, b.end.z]

func _node_facts(n: Node, scene: Node) -> Dictionary:
	var f := {"path": String(scene.get_path_to(n)), "name": String(n.name), "class": n.get_class(),
		"parent_class": n.get_parent().get_class() if n != scene else "",
		"child_classes": n.get_children().map(func(c): return c.get_class())}
	if n is Node3D:
		var o: Vector3 = _xf(n, scene).origin
		f["origin"] = [o.x, o.y, o.z]
		f["visible"] = n.is_visible_in_tree()
	if n is MeshInstance3D and n.mesh:
		f["aabb"] = _aabb(_xf(n, scene) * n.get_aabb())
		var la: AABB = n.get_aabb()
		f["local_size"] = [la.size.x, la.size.y, la.size.z]
		var tris := 0
		var swatches := {}
		var swatch_y := {}  # summed scene-space height per colour, to tell which part carries which colour
		var xf := _xf(n, scene)
		var has_color := true
		var has_uv := true
		for s in n.mesh.get_surface_count():
			var arr: Array = n.mesh.surface_get_arrays(s)
			var idx = arr[Mesh.ARRAY_INDEX]
			tris += (idx.size() if idx else arr[Mesh.ARRAY_VERTEX].size()) / 3
			if arr[Mesh.ARRAY_TEX_UV] == null:
				has_uv = false
			var cols = arr[Mesh.ARRAY_COLOR]
			if cols == null:
				has_color = false
			else:
				var verts = arr[Mesh.ARRAY_VERTEX]
				for i in cols.size():
					var c: Color = cols[i]
					var k := "%.3f,%.3f,%.3f,%.3f" % [c.r, c.g, c.b, c.a]
					swatches[k] = swatches.get(k, 0) + 1
					swatch_y[k] = swatch_y.get(k, 0.0) + (xf * verts[i]).y
		f["tris"] = tris
		f["surfaces"] = n.mesh.get_surface_count()
		f["has_color"] = has_color
		f["has_uv"] = has_uv
		f["colors"] = swatches if swatches.size() <= 64 else {"_too_many": swatches.size()}
		if swatches.size() <= 64:
			var ys := {}
			for k in swatches:
				ys[k] = swatch_y[k] / swatches[k]
			f["color_mean_y"] = ys
		var mats := []
		var looks := []  # what each surface shows: albedo colour, and samples of its albedo texture
		for s in n.mesh.get_surface_count():
			var m = n.get_active_material(s)
			mats.append(m.resource_name if m else "")
			var look := {}
			if m is BaseMaterial3D:
				look["albedo"] = [m.albedo_color.r, m.albedo_color.g, m.albedo_color.b]
				look["vertex_color_as_albedo"] = m.vertex_color_use_as_albedo
				if m.albedo_texture:
					var img: Image = m.albedo_texture.get_image()
					if img.is_compressed():
						img.decompress()
					look["tex_size"] = [img.get_width(), img.get_height()]
					var samples := []
					for i in 16:
						for j in 16:
							var c := img.get_pixel(int((i + 0.5) * img.get_width() / 16), int((j + 0.5) * img.get_height() / 16))
							samples.append([c.r, c.g, c.b])
					look["tex_samples"] = samples
			looks.append(look)
		f["materials"] = mats
		f["looks"] = looks
		var vsample := []
		var cols0 = n.mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]
		if cols0:
			var step: int = max(1, cols0.size() / 256)
			for i in range(0, cols0.size(), step):
				vsample.append([cols0[i].r, cols0[i].g, cols0[i].b])
		f["color_sample"] = vsample
	if n is Camera3D or n is Light3D:
		f["stray"] = true
	if n is CollisionShape3D and n.shape:
		f["shape"] = n.shape.get_class()
	return f
