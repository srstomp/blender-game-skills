#!/usr/bin/env python3
"""Import a glTF/GLB into a throwaway Godot 4 project, headless, and print what Godot actually built.

Usage: godot_facts.py <file.glb|file.gltf> [--json]
Godot: $GODOT, else `godot` on PATH, else common install paths. Python stdlib only.
Exit: 0 no problems found, 1 problems found (listed under PROBLEMS), 2 could not run.
Advisories (CHECK THESE) never change the exit code.
The user's own Godot settings are never touched: Godot runs with a temporary HOME.
"""
import base64, json, os, re, shutil, struct, subprocess, sys, tempfile, time, urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOISE = re.compile(r"leaked|PagedAllocator|still in use|RID allocations|ObjectDB instances|instance_notify_deleted|^\s+at: ")
PROXY_NAME = re.compile(r"(^|[_\-.\s])(col|ucx|ubx|usp|ucp|collision|collider)([_\-.\s\d]|$)", re.I)


def find_godot():
    for c in (os.environ.get("GODOT"), shutil.which("godot"), shutil.which("godot4"),
              "/Applications/Godot.app/Contents/MacOS/Godot", str(Path.home() / ".local/bin/godot")):
        if c and Path(c).is_file():
            return c
    return None


# ---------- the glTF file itself (stdlib parse) ----------
def uri_bytes(base: Path, uri: str) -> bytes:
    if uri.startswith("data:"):
        return base64.b64decode(uri.split(",", 1)[1])
    return (base / urllib.parse.unquote(uri)).read_bytes()


def read_gltf(path: Path):
    raw = path.read_bytes()
    binchunk = None
    if raw[:4] == b"glTF":
        off, j = 12, None
        while off + 8 <= len(raw):
            length, ctype = struct.unpack_from("<II", raw, off)
            chunk = raw[off + 8: off + 8 + length]
            if ctype == 0x4E4F534A:
                j = json.loads(chunk)
            elif ctype == 0x004E4942:
                binchunk = chunk
            off += 8 + length
        if j is None:
            raise ValueError("GLB has no JSON chunk")
    else:
        j = json.loads(raw)
    buffers = [binchunk if "uri" not in b else uri_bytes(path.parent, b["uri"]) for b in j.get("buffers", [])]
    return j, buffers, len(raw)


FMT = {5126: ("f", 4, 1.0), 5125: ("I", 4, 1.0), 5123: ("H", 2, 65535.0), 5122: ("h", 2, 32767.0), 5121: ("B", 1, 255.0), 5120: ("b", 1, 127.0)}
COMPS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read_view(j, buffers, view, offset, ctype, comps, count, normalized):
    fmt, size, scale = FMT[ctype]
    bv = j["bufferViews"][view]
    stride = bv.get("byteStride", size * comps)
    base = bv.get("byteOffset", 0) + offset
    data = buffers[bv["buffer"]]
    sc = scale if normalized else 1.0
    return [tuple(v / sc for v in struct.unpack_from("<" + fmt * comps, data, base + k * stride)) for k in range(count)]


def accessor_values(j, buffers, i):
    a = j["accessors"][i]
    comps, n = COMPS[a["type"]], a["count"]
    norm = a.get("normalized", False) or a["componentType"] in (5121, 5123)
    vals = (read_view(j, buffers, a["bufferView"], a.get("byteOffset", 0), a["componentType"], comps, n, norm)
            if "bufferView" in a else [tuple([0.0] * comps)] * n)
    sp = a.get("sparse")
    if sp:
        idx = read_view(j, buffers, sp["indices"]["bufferView"], sp["indices"].get("byteOffset", 0), sp["indices"]["componentType"], 1, sp["count"], False)
        new = read_view(j, buffers, sp["values"]["bufferView"], sp["values"].get("byteOffset", 0), a["componentType"], comps, sp["count"], norm)
        vals = list(vals)
        for (k,), v in zip(idx, new):
            vals[int(k)] = v
    return vals


def texture_source(j, tex_index):
    t = j["textures"][tex_index]
    if "source" in t:
        return t["source"]
    return next((e["source"] for e in t.get("extensions", {}).values() if "source" in e), None)


def file_facts(path: Path):
    facts = {"bytes": path.stat().st_size, "extensions_used": [], "extensions_required": [], "animations": [], "images": [],
             "hidden_colours": [], "textured_materials": {}, "external_files": []}
    try:
        j, buffers, nbytes = read_gltf(path)
    except Exception as e:  # report, never crash: the Godot import below still runs
        facts["parse_error"] = f"{type(e).__name__}: {e}"
        return facts
    facts.update({"extensions_used": j.get("extensionsUsed", []), "extensions_required": j.get("extensionsRequired", []),
                  "animations": [a.get("name", f"animation_{i}") for i, a in enumerate(j.get("animations", []))],
                  "images": [im.get("mimeType", Path(im.get("uri", "")).suffix or "embedded") for im in j.get("images", [])],
                  "external_files": [urllib.parse.unquote(x["uri"]) for x in j.get("buffers", []) + j.get("images", [])
                                     if "uri" in x and not x["uri"].startswith("data:")]})
    try:
        used = {p["material"] for mesh in j.get("meshes", []) for p in mesh["primitives"] if "material" in p}
        for mi, m in enumerate(j.get("materials", [])):
            t = m.get("pbrMetallicRoughness", {}).get("baseColorTexture")
            if t is not None and mi in used:
                src = texture_source(j, t["index"])
                facts["textured_materials"].setdefault(m.get("name", ""), facts["images"][src] if src is not None else "?")
    except Exception as e:
        facts["parse_error"] = f"materials unreadable: {type(e).__name__}: {e}"
    try:
        for mesh in j.get("meshes", []):
            for p in mesh["primitives"]:
                sets = sorted(k for k in p["attributes"] if k.startswith("COLOR_"))
                if len(sets) > 1:
                    c0 = set(accessor_values(j, buffers, p["attributes"]["COLOR_0"]))
                    others = {k: set(accessor_values(j, buffers, p["attributes"][k])) for k in sets[1:]}
                    if all(all(abs(x - 1) < 1e-3 for x in v[:3]) for v in c0) and any(v != c0 for v in others.values()):
                        facts["hidden_colours"].append(f"mesh '{mesh.get('name', '?')}': COLOR_0 is all white while "
                                                       f"{', '.join(others)} hold other values; engines read COLOR_0")
    except Exception as e:
        facts["parse_error"] = f"vertex colours unreadable: {type(e).__name__}: {e}"
    return facts


# ---------- Godot ----------
def godot_facts(path: Path, godot: str, ff: dict):
    proj = Path(tempfile.mkdtemp(prefix="import-proof-")).resolve()
    try:
        (proj / "project.godot").write_text('config_version=5\n[application]\nconfig/name="import-proof"\n')
        (proj / "home").mkdir()
        # Place the file deep enough that sidecars referenced with "../" still land inside the project.
        ups = max([Path(rel).parts.count("..") for rel in ff.get("external_files", [])] or [0])
        home_dir = proj.joinpath(*(["d"] * ups)) if ups else proj
        home_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(path, home_dir / path.name)
        for rel in ff.get("external_files", []):  # sidecar buffers and images, at the same relative paths
            src, dst = (path.parent / rel).resolve(), (home_dir / rel).resolve()
            if src.is_file() and str(dst).startswith(str(proj)):
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(src, dst)
        res_path = "res://" + str((home_dir / path.name).relative_to(proj))
        env = dict(os.environ, HOME=str(proj / "home"))
        imp = subprocess.run([godot, "--headless", "--path", str(proj), "--import"], capture_output=True, text=True, env=env, timeout=600)
        run = subprocess.run([godot, "--headless", "--path", str(proj), "-s", str(HERE / "inspect.gd"), "--", res_path],
                             capture_output=True, text=True, env=env, timeout=600)
        log = [l.strip() for l in (imp.stdout + imp.stderr + run.stderr).splitlines()
               if (l.startswith("ERROR") or l.startswith("WARNING")) and not NOISE.search(l)]
        facts = next((json.loads(l[6:]) for l in run.stdout.splitlines() if l.startswith("FACTS ")), {"load_error": run.stdout[-500:] + run.stderr[-500:]})
        version = subprocess.run([godot, "--version"], capture_output=True, text=True).stdout.strip()
        return facts, log, version
    finally:
        shutil.rmtree(proj, ignore_errors=True)


# ---------- report ----------
def fmt_box(b):
    return f"size {b[3]-b[0]:.3f} x {b[4]-b[1]:.3f} x {b[5]-b[2]:.3f}  (x {b[0]:.3f}..{b[3]:.3f}, y {b[1]:.3f}..{b[4]:.3f}, z {b[2]:.3f}..{b[5]:.3f})"


def problems_of(g, ff, log):
    """Hard problems (always wrong) and advisories (often wrong; compare with the brief)."""
    probs, checks = [], []
    if ff.get("parse_error"):
        checks.append(f"could not fully parse the file in Python ({ff['parse_error']}); Godot's view below is still valid")
    if "load_error" in g:
        probs.append(f"Godot could not load the file: {g['load_error'][:300]}")
        if ff["extensions_required"]:
            probs.append(f"the file requires extensions {ff['extensions_required']}")
        return probs, checks
    probs += [f"Godot logged: {l}" for l in dict.fromkeys(l for l in log if l.startswith("ERROR"))]
    godot_mats = [m for n in g["nodes"] for m in n.get("materials", [])]
    textured_names = {m["name"] for m in godot_mats if m.get("texture")}
    names = {m["name"] for m in godot_mats}
    if ff["textured_materials"] and not textured_names:
        probs.append(f"the file has base colour textures ({', '.join(sorted(set(ff['textured_materials'].values())))}) but no Godot material has a texture")
    else:
        for name, mime in ff["textured_materials"].items():
            if name and name in names and name not in textured_names:
                probs.append(f"material '{name}': the file has a base colour texture ({mime}) but Godot's material has none")
    for n in g["nodes"]:
        if n["class"] == "MeshInstance3D" and n.get("visible") and PROXY_NAME.search(n["name"]) and "StaticBody3D" not in n["children"]:
            checks.append(f"'{n['path']}' is named like a collision proxy but renders as a visible mesh with no collision body")
    checks += ff["hidden_colours"]
    return probs, checks


def report(path, g, ff, log, version, secs):
    lines = [f"import-proof: {path}  ({version}, {secs:.1f} s)"]
    probs, checks = problems_of(g, ff, log)
    lines.append("PROBLEMS (always wrong): " + ("none" if not probs else ""))
    lines += [f"  - {p}" for p in probs]
    if checks:
        lines.append("CHECK THESE (often wrong; compare with the brief):")
        lines += [f"  - {c}" for c in checks]
    if "load_error" in g:
        return "\n".join(lines), probs
    lines.append("SCENE (metres, +Y up, as Godot built it)")
    vis = []
    for n in g["nodes"]:
        depth = 0 if n["path"] == "." else n["path"].count("/") + 1
        pad = "  " * (depth + 1)
        extra = ""
        if n["class"] == "MeshInstance3D" and "bounds" in n:
            extra = f"  {n['tris']} tris  {fmt_box(n['bounds'])}" + ("" if n.get("visible") else "  HIDDEN") + ("" if n["has_uv"] else "  no UVs")
            if n.get("visible"):
                vis.append(n)
        if "shape" in n:
            extra = f"  {n['shape']}"
        lines.append(f"{pad}{n['name']}  {n['class']}{extra}")
        for m in n.get("materials", []):
            alb = m.get("albedo")
            lines.append(f"{pad}  material '{m['name'] or '(unnamed)'}'" + (f"  albedo ({alb[0]:.3f}, {alb[1]:.3f}, {alb[2]:.3f}, {alb[3]:.3f})" if alb else "")
                         + (f"  texture {m['texture'][0]}x{m['texture'][1]}" if m.get("texture") else "  no texture")
                         + ("  vertex colour as albedo" if m.get("uses_vertex_colour") else ""))
        vc = n.get("vertex_colours")
        if vc:
            if "distinct" in vc:
                lines.append(f"{pad}  vertex colours: {vc['distinct']} distinct values")
            else:
                for k, v in sorted(vc.items(), key=lambda kv: kv[1]["mean_height"]):
                    lines.append(f"{pad}  vertex colour RGBA ({k}): {v['vertices']} vertices, mean height {v['mean_height']:.3f}")
    if vis:
        b = [min(n["bounds"][i] for n in vis) for i in range(3)] + [max(n["bounds"][i] for n in vis) for i in range(3, 6)]
        lines.append(f"VISIBLE TOTAL: {sum(n['tris'] for n in vis)} tris, {fmt_box(b)}, lowest point y = {b[1]:.3f}, "
                     f"centre x = {(b[0]+b[3])/2:.3f}, z = {(b[2]+b[5])/2:.3f}")
    lines.append("ANIMATIONS (Godot AnimationPlayer): " + ("none" if not g["animations"] else ""))
    for a in g["animations"]:
        tracks = sorted({t.split(":")[0] for t in a["tracks"]})
        lines.append(f"  '{a['name']}'  {a['length']:.3f} s  loop: {'yes' if a['loop'] else 'no'}  animates: {', '.join(tracks)}")
        for frac, bb in zip(("0", "1/4", "1/2", "3/4", "end"), a["bounds"]):
            if bb:
                lines.append(f"      at {frac:>3}: {fmt_box(bb)}")
    lines.append(f"FILE: {ff['bytes']} bytes, extensions used {ff['extensions_used'] or 'none'}, images {ff['images'] or 'none'}, "
                 f"animations in the file {ff['animations'] or 'none'}")
    other = [l for l in log if not l.startswith("ERROR")]
    if other:
        lines.append("GODOT WARNINGS:")
        lines += [f"  {l}" for l in other[:10]]
    return "\n".join(lines), probs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        sys.exit(2)
    path = Path(args[0]).resolve()
    godot = find_godot()
    if not path.is_file() or not godot:
        print(f"import-proof: cannot run ({'no file ' + str(path) if not path.is_file() else 'Godot 4 not found; set GODOT'})")
        sys.exit(2)
    t0 = time.time()
    ff = file_facts(path)
    g, log, version = godot_facts(path, godot, ff)
    text, probs = report(path, g, ff, log, version, time.time() - t0)
    if "--json" in sys.argv:
        print(json.dumps({"problems": probs, "checks": problems_of(g, ff, log)[1], "godot": g, "file": ff, "log": log, "version": version}))
    else:
        print(text)
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()
