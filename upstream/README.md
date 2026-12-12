# Upstream bugs found during the evaluation

Status on 2026-12-12. Tested on macOS 27.2.1 (Apple Silicon) with official Blender and Godot builds. Log files start with the version of Blender that wrote the files they test. Issue states and commit ids were checked on the trackers and in the Blender and glTF-Blender-IO repositories on that date.

| Bug | Where | Status |
|---|---|---|
| Blender writes the JPEG ICC marker with sequence number 0 | [blender#166788](https://projects.blender.org/blender/blender/issues/166788) (filed by someone else) | Fixed in Blender 5.3.1 for new files; files written by 5.3.0 still fail in Godot |
| Godot refuses the whole JPEG because of that marker | [godotengine/godot#126124](https://github.com/godotengine/godot/issues/126124) | Open; reproduced on 4.7.2 and 4.8-rc2 |
| The glTF exporter writes `texCoord: -1` after a Join | [KhronosGroup/glTF-Blender-IO#2816](https://github.com/KhronosGroup/glTF-Blender-IO/issues/2816) | Closed: fixed in the 5.4 alpha by glTF-Blender-IO PR #2795; still present in 5.3.1 |

## JPEG ICC marker

The Blender 5.3.0 writer (`source/blender/imbuf/intern/format_jpeg.cc:693` at `02f0899d78e3`) builds the marker by hand, ending in the bytes `0, 0, 1`, so the chunk sequence number is 0. The ICC spec numbers chunks from 1. The fix (`bc34d0a1fb` on main, `443a31c82c` on the 5.3 branch) calls libjpeg-turbo's `jpeg_write_icc_profile()` instead.

In Godot, libjpeg-turbo turns the bad sequence number into a warning (`jdicc.c`), and `tj3DecompressHeader()` returns -1 after any warning (`turbojpeg.c`). Godot's `image_loader_libjpeg_turbo.cpp` treats any negative header result as `ERR_FILE_CORRUPT`, even though only the colour profile is affected.

- `save_jpg.py`: saves a JPEG with `Image.save()` and prints the sequence number. Blender 5.3.0 gives 0 of 1, and 5.3.1 gives 1 of 1.
- `export_jpg_glb.py`: exports a GLB with a JPEG texture and extracts the embedded JPEG. It also writes a copy with the sequence byte set to 1.
- `icc_seq.gd`: Godot-only repro, the script in the Godot issue. Run it with `godot --headless -s icc_seq.gd`.
- `load_jpgs.gd`: loads the Blender JPEGs in Godot.
- `blender_checks.py`: Blender decodes the JPEG; checks `save_render()` bytes and the UV indices after a Join.
- Logs:
  - `5.3.0-godot.log`: both Godot versions refuse the 5.3.0 files, and the patched copy loads;
  - `5.3.0-godot-glb-import.log`: Godot imports the GLB with no texture on its material;
  - `5.3.1-blender.log` and `5.3.1-godot.log`: after the 5.3.1 fix, the texture imports;
  - `godot-4.8-rc2-provenance.log`: the 4.8-rc2 binary that was tested matches the official zip.

## texCoord -1

After `bpy.ops.object.join()` merges a UV-mapped object into an active object that has no UV maps, the joined mesh has a UV map but `active_render_index` is -1. The 5.3 exporter writes that value as `texCoord` unchecked.

- `repro_join.py`: the repro from the issue.
- Logs:
  - `5.3.0-texcoord.log` and `5.3.0-validator.log`: `VALUE_NOT_IN_RANGE`;
  - `5.4-alpha-*.log`: `texCoord` is omitted and the validator reports 0 errors.

Godot imports the 5.3.0 file correctly anyway: its glTF importer uses -1 to mean "not set" and falls back to `TEXCOORD_0` (`modules/gltf/gltf_document.cpp`, 4.7.2).
