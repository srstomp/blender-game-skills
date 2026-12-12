extends SceneTree

# Inserts an APP2 "ICC_PROFILE" marker (one chunk of a dummy profile) right after SOI.
func with_icc_marker(jpg: PackedByteArray, seq_no: int) -> PackedByteArray:
	var payload := "ICC_PROFILE".to_ascii_buffer()
	payload.append(0)
	payload.append(seq_no)   # sequence number; ICC.1 Annex B says counting starts at 1
	payload.append(1)        # number of chunks
	payload.append_array(PackedByteArray([0, 0, 0, 16, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]))
	var seg_len := payload.size() + 2
	var out := jpg.slice(0, 2)
	out.append_array(PackedByteArray([0xFF, 0xE2, seg_len >> 8, seg_len & 0xFF]))
	out.append_array(payload)
	out.append_array(jpg.slice(2))
	return out

func _init() -> void:
	var src := Image.create(8, 8, false, Image.FORMAT_RGB8)
	src.fill(Color(0.8, 0.4, 0.2))
	var jpg := src.save_jpg_to_buffer()
	for seq_no in [1, 0]:
		var img := Image.new()
		var err := img.load_jpg_from_buffer(with_icc_marker(jpg, seq_no))
		print("ICC sequence number %d -> %s, size %s" % [seq_no, error_string(err), img.get_size()])
	quit()
