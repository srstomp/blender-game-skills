extends SceneTree
func _init() -> void:
	for f in ["t.jpg", "plane.glb.jpg", "plane.glb.seq1.jpg"]:
		var im := Image.new()
		var e := im.load_jpg_from_buffer(FileAccess.get_file_as_bytes(OS.get_environment("R") + "/" + f))
		print(f, " -> ", error_string(e), " size ", im.get_size())
	quit()
