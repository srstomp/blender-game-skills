#!/usr/bin/env python3
"""Judge one exported asset against a task spec. Never trusts the agent: it reads the file.

Usage: check.py <task_id> <asset.glb> [--json out.json]
Env:   GODOT (default ~/.local/bin/godot), NODE (node binary), GLTF_VALIDATOR_NODE_PATH (dir holding node_modules/gltf-validator)
Exit 0 if every check passes.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GODOT = os.environ.get("GODOT", str(Path.home() / ".local/bin/godot"))
NODE = os.environ.get("NODE", "node")
NODE_PATH = os.environ.get("GLTF_VALIDATOR_NODE_PATH", "")


def validate(asset: Path) -> dict:
    env = dict(os.environ, NODE_PATH=NODE_PATH)
    try:
        r = subprocess.run([NODE, str(HERE / "validate.mjs"), str(asset)], capture_output=True, text=True, env=env, timeout=120)
    except FileNotFoundError:
        return {"errors": -1, "warnings": -1, "messages": [f"node not found: {NODE} (set NODE)"]}
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"errors": -1, "warnings": -1, "messages": [r.stderr[-500:]]}


def godot_facts(asset: Path) -> dict:
    with tempfile.TemporaryDirectory(prefix="bgs-check-") as d:
        proj = Path(d)
        (proj / "project.godot").write_text('config_version=5\n[application]\nconfig/name="check"\n')
        for f in asset.parent.iterdir():  # sidecar .bin / textures for .gltf
            if f.is_file() and (f == asset or asset.suffix == ".gltf"):
                shutil.copy(f, proj / f.name)
        env = dict(os.environ, HOME=str(proj / "home"))
        (proj / "home").mkdir()
        subprocess.run([GODOT, "--headless", "--path", d, "--import"], capture_output=True, env=env, timeout=300)
        r = subprocess.run([GODOT, "--headless", "--path", d, "-s", str(HERE / "inspect_godot.gd"), "--", "res://" + asset.name],
                           capture_output=True, text=True, env=env, timeout=300)
        for line in r.stdout.splitlines():
            if line.startswith("FACTS "):
                return json.loads(line[6:])
        return {"load_error": (r.stdout + r.stderr)[-800:]}


BLENDER = os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender")


def glb_json(asset: Path) -> dict:
    """The glTF JSON (GLB chunk 0 or .gltf file), plus image sizes read from PNG/JPEG headers."""
    import struct
    raw = asset.read_bytes()
    if asset.suffix == ".gltf":
        j, binchunk = json.loads(raw), b""
    else:
        n = struct.unpack_from("<I", raw, 12)[0]
        j = json.loads(raw[20:20 + n])
        binchunk = raw[20 + n + 8:]
    sizes = []
    for img in j.get("images", []):
        data = b""
        if "bufferView" in img:
            bv = j["bufferViews"][img["bufferView"]]
            data = binchunk[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
        elif "uri" in img and not img["uri"].startswith("data:"):
            p = asset.parent / img["uri"]
            data = p.read_bytes() if p.is_file() else b""
        sizes.append(image_size(data))
    j["_image_sizes"] = sizes
    j["_file_bytes"] = len(raw) + sum((asset.parent / b["uri"]).stat().st_size for b in j.get("buffers", [])
                                      if "uri" in b and (asset.parent / b["uri"]).is_file())
    return j


def image_size(b: bytes):
    import struct
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return list(struct.unpack(">II", b[16:24]))
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1
                continue
            marker, seglen = b[i + 1], struct.unpack(">H", b[i + 2:i + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return [w, h]
            i += 2 + seglen
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return ["webp"]
    return None


def usd_facts(path: Path) -> dict:
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", str(HERE / "usd_facts.py"), "--", str(path)],
                       capture_output=True, text=True, timeout=300)
    for line in r.stdout.splitlines():
        if line.startswith("USDFACTS "):
            return json.loads(line[9:])
    return {"open_error": (r.stdout + r.stderr)[-500:]}


# ---------- helpers over Godot facts ----------
def visible_meshes(f):
    return [n for n in f["nodes"] if n["class"] == "MeshInstance3D" and n.get("visible") and "aabb" in n]


def union(boxes):
    boxes = list(boxes)
    if not boxes:
        return None
    return [min(b[i] for b in boxes) for i in range(3)] + [max(b[i] for b in boxes) for i in range(3, 6)]


def size(b):
    return [b[3] - b[0], b[4] - b[1], b[5] - b[2]]


COLLISION_NAME = re.compile(r"(^|[_\-.\s])(col|colonly|convcol|ucx|ubx|usp|ucp|collision|collider)([_\-.\s\d]|$)", re.I)


def leaked_collision_meshes(f):
    """Visible meshes named like collision proxies that Godot did NOT turn into a body (they render in game)."""
    return [n["path"] for n in visible_meshes(f)
            if COLLISION_NAME.search(n["name"]) and "StaticBody3D" not in n["child_classes"]]


def within(x, lo, hi):
    return lo <= x <= hi


# ---------- tasks ----------
def task_crate(f, v, asset):
    vm = visible_meshes(f)
    b = union(n["aabb"] for n in vm)
    s = size(b) if b else [0, 0, 0]
    shapes = [n for n in f["nodes"] if n["class"] == "CollisionShape3D" and n["parent_class"] == "StaticBody3D"]
    mats = {m for n in vm for m in n["materials"]}
    return [
        ("collision: StaticBody3D with a CollisionShape3D after import", len(shapes) >= 1, f"{len(shapes)} shapes"),
        ("collider sits inside the crate's bounds", bool(shapes) and b is not None and all(
            b[0] - 0.1 <= sh["origin"][0] <= b[3] + 0.1 and b[1] - 0.1 <= sh["origin"][1] <= b[4] + 0.1 and b[2] - 0.1 <= sh["origin"][2] <= b[5] + 0.1
            for sh in shapes), [[round(x, 2) for x in sh["origin"]] for sh in shapes]),
        ("no visible collision proxy mesh", not leaked_collision_meshes(f), leaked_collision_meshes(f)),
        ("size each side 0.9-1.1 m", all(within(x, 0.9, 1.1) for x in s), [round(x, 3) for x in s]),
        ("sits on floor: min y within 1 cm of 0", b is not None and abs(b[1]) <= 0.01, b and round(b[1], 4)),
        ("centred: x,z centre within 5 cm of origin", b is not None and abs((b[0] + b[3]) / 2) <= 0.05 and abs((b[2] + b[5]) / 2) <= 0.05,
         b and [round((b[0] + b[3]) / 2, 3), round((b[2] + b[5]) / 2, 3)]),
        ("<= 300 triangles", sum(n["tris"] for n in vm) <= 300, sum(n["tris"] for n in vm)),
        ("exactly one material", len(mats) == 1 and "" not in mats, sorted(mats)),
    ]


def task_door(f, v, asset):
    anims = {a["name"]: a for a in f["animations"]}
    a = anims.get("open")
    res = [("animation named exactly 'open'", a is not None, sorted(anims))]
    if not a:
        return res
    b0, b1 = union(a["aabb_start"].values()), union(a["aabb_end"].values())
    s0, s1 = size(b0), size(b1)

    def hinge_at_origin(b):  # the vertical line x=0,z=0 sits at one END of the door's wide axis (within 6 cm)
        wide, thin = (0, 2) if b[3] - b[0] >= b[5] - b[2] else (2, 0)
        at_end = min(abs(b[wide]), abs(b[wide + 3])) <= 0.06
        across = b[thin] - 0.06 <= 0 <= b[thin + 3] + 0.06
        return at_end and across

    wide0 = max(s0[0], s0[2]); thin0 = min(s0[0], s0[2])
    swapped = (s0[0] > s0[2]) != (s1[0] > s1[2]) and abs(max(s1[0], s1[2]) - wide0) <= 0.1
    return res + [
        ("length 0.9-1.1 s", within(a["length"], 0.9, 1.1), round(a["length"], 3)),
        ("closed door 0.9-1.1 m wide, 1.9-2.1 m tall, <= 0.15 m thick", within(wide0, 0.9, 1.1) and within(s0[1], 1.9, 2.1) and thin0 <= 0.15,
         [round(x, 3) for x in s0]),
        ("bottom on floor (min y within 1 cm of 0)", abs(b0[1]) <= 0.01, round(b0[1], 4)),
        ("hinge on the origin at start and end", hinge_at_origin(b0) and hinge_at_origin(b1), [[round(x, 2) for x in b0], [round(x, 2) for x in b1]]),
        ("rotated ~90 degrees about the vertical axis by the end", swapped, [[round(x, 2) for x in s0], [round(x, 2) for x in s1]]),
    ]


def swatches(vm):
    """Palette indices as Godot reads them (COLOR_0 R = i/15): {index: [vertex count, mean scene height]}, plus bad colours."""
    idx, bad = {}, []
    for n in vm:
        for k, cnt in n.get("colors", {}).items():
            if k == "_too_many":
                bad.append(f"{n['path']}: {cnt} distinct colours")
                continue
            r, g, bl, *al = map(float, k.split(","))
            i = round(r * 15)
            if al and al[0] < 0.99:
                bad.append(k + " (alpha)")
                continue
            # Godot keeps vertex colours as 8-bit, so allow one 8-bit step (15/255 = 0.06 of an index), well short of 0.5.
            if abs(r * 15 - i) > 0.1 or g > 0.01 or bl > 0.01:
                bad.append(k)
            else:
                c, y = idx.get(i, [0, 0.0])
                yk = n.get("color_mean_y", {}).get(k, 0.0)
                idx[i] = [c + cnt, (y * c + yk * cnt) / (c + cnt)]
    return idx, bad


def ordered_by_height(idx, order):
    """True if the parts carrying these indices sit lowest-to-highest in this order (mean vertex height)."""
    return all(i in idx for i in order) and all(idx[a][1] < idx[b][1] for a, b in zip(order, order[1:]))


def task_lamp(f, v, asset):
    vm = visible_meshes(f)
    b = union(n["aabb"] for n in vm)
    s = size(b) if b else [0, 0, 0]
    idx, bad = swatches(vm)
    return [
        ("every visible mesh has vertex colours", bool(vm) and all(n["has_color"] for n in vm), [n["path"] for n in vm if not n["has_color"]]),
        ("every colour encodes an index (R = i/15, G = B = 0)", not bad, bad[:5]),
        ("swatch indices are exactly {6, 11, 12}", set(idx) == {6, 11, 12}, idx),
        ("right part carries each index: base 6 below post 12 below light 11", ordered_by_height(idx, [6, 12, 11]), idx),
        ("height 2.8-3.2 m", within(s[1], 2.8, 3.2), round(s[1], 3)),
        ("base on floor and centred", b is not None and abs(b[1]) <= 0.01 and abs((b[0] + b[3]) / 2) <= 0.1 and abs((b[2] + b[5]) / 2) <= 0.1,
         b and [round(x, 3) for x in b]),
        ("<= 800 triangles", sum(n["tris"] for n in vm) <= 800, sum(n["tris"] for n in vm)),
    ]


def shown_colours(vm):
    """Colours a three.js GLTFLoader will draw: albedo x texture samples, x COLOR_0 when present (three.js turns
    vertexColors on whenever COLOR_0 exists; Godot does not), else flat albedo."""
    out = []
    for n in vm:
        for look in n.get("looks", []):
            a = look.get("albedo", [1, 1, 1])
            if look.get("tex_samples"):
                out += [[a[i] * c[i] for i in range(3)] for c in look["tex_samples"]]
            elif n.get("color_sample"):
                out += [[a[i] * c[i] for i in range(3)] for c in n["color_sample"]]
            else:
                out.append(a)
    return out


def is_green(c):
    return c[1] > 0.06 and c[1] > c[0] * 1.15 and c[1] > c[2] * 1.15


def is_grey(c):
    return max(c) - min(c) < 0.08 and 0.05 < max(c) < 0.95


def web_shown_colours(asset, j, vm):
    """Colours a browser glTF viewer draws, decoded without an engine (Godot 4.7.2 rejects Blender 5.3.0's JPEGs; browsers don't):
    baseColorFactor x baseColorTexture samples, else x COLOR_0 (three.js enables vertexColors when COLOR_0 exists)."""
    import struct
    raw = asset.read_bytes()
    n = struct.unpack_from("<I", raw, 12)[0] if asset.suffix == ".glb" else 0
    binchunk = raw[20 + n + 8:] if n else b""
    vcols = [c for m in vm for c in m.get("color_sample", [])]
    out = []
    for mat in j.get("materials", []):
        pbr = mat.get("pbrMetallicRoughness", {})
        fac = pbr.get("baseColorFactor", [1, 1, 1, 1])[:3]
        tex = pbr.get("baseColorTexture")
        if tex is not None:
            img = j["images"][j["textures"][tex["index"]]["source"]]
            if "bufferView" in img:
                bv = j["bufferViews"][img["bufferView"]]
                data = binchunk[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
            else:
                data = (asset.parent / img["uri"]).read_bytes()
            with tempfile.NamedTemporaryFile(suffix=".img") as t:
                t.write(data); t.flush()
                r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", str(HERE / "image_samples.py"), "--", t.name],
                                   capture_output=True, text=True, timeout=300)
            samples = next((json.loads(l[8:]) for l in r.stdout.splitlines() if l.startswith("SAMPLES ")), [])
            out += [[fac[i] * c[i] for i in range(3)] for c in samples]
        elif vcols:
            out += [[fac[i] * c[i] for i in range(3)] for c in vcols]
        else:
            out.append(fac)
    if not j.get("materials"):
        out += vcols or [[1, 1, 1]]
    return out


def task_rock(f, v, asset):
    vm = visible_meshes(f)
    b = union(n["aabb"] for n in vm)
    s = size(b) if b else [0, 0, 0]
    j = glb_json(asset)
    cols = web_shown_colours(asset, j, vm)
    green = sum(map(is_green, cols)) / max(1, len(cols))
    grey = sum(map(is_grey, cols)) / max(1, len(cols))
    texs = [x for x in j["_image_sizes"] if x]
    return [
        ("browser shows moss: >= 5% of drawn colour samples are green", green >= 0.05, round(green, 3)),
        ("browser shows stone: >= 20% of drawn colour samples are grey", grey >= 0.2, round(grey, 3)),
        ("about 1 m across (largest side 0.7-1.5 m)", within(max(s), 0.7, 1.5), [round(x, 3) for x in s]),
        ("<= 2000 triangles", sum(n["tris"] for n in vm) <= 2000, sum(n["tris"] for n in vm)),
        ("textures <= 1024 px", all(isinstance(t[0], int) and max(t) <= 1024 for t in texs), texs),
        ("GLB <= 2 MB", j["_file_bytes"] <= 2_000_000, j["_file_bytes"]),
    ]


def total_yaw(a, path):
    """Signed rotation about +Y accumulated over the clip's 17 samples (degrees), and the largest single step."""
    ys = [smp["yaw"].get(path) for smp in a.get("samples", [])]
    if len(ys) < 2 or None in ys:
        return 0.0, 999.0
    steps = [((b - a_ + 180) % 360) - 180 for a_, b in zip(ys, ys[1:])]
    return sum(steps), max(abs(x) for x in steps)


def thinnest(a):
    """Thinnest horizontal footprint over the clip's samples: the coin's thickness whatever its start angle."""
    return min((min(size(union(smp["aabb"].values()))[0], size(union(smp["aabb"].values()))[2]) for smp in a.get("samples", [])), default=0)


def spin_ok(a, vm):
    if not vm:
        return False
    path = max(vm, key=lambda n: n["tris"])["path"]
    tot, step = total_yaw(a, path)
    ys = [smp["yaw"].get(path) for smp in a.get("samples", [])]
    steps = [((b - a_ + 180) % 360) - 180 for a_, b in zip(ys, ys[1:])] if None not in ys else []
    one_way = steps and (all(x > 0 for x in steps) or all(x < 0 for x in steps))
    return 340 <= abs(tot) <= 380 and step < 45 and bool(one_way)


def spin_detail(a, vm):
    if not vm:
        return None
    path = max(vm, key=lambda n: n["tris"])["path"]
    tot, step = total_yaw(a, path)
    return {"mesh": path, "total_yaw": round(tot, 1), "max_step": round(step, 1)}


def task_coin(f, v, asset):
    vm = visible_meshes(f)
    anims = {a["name"]: a for a in f["animations"]}
    a = anims.get("spin")
    res = [("animation named 'spin'", a is not None, sorted(anims))]
    if not a:
        return res
    b0, b1 = union(a["aabb_start"].values()), union(a["aabb_end"].values())
    s0 = size(b0)
    return res + [
        ("loops when imported (no Godot-side setup)", a["loop"], a["loop"]),
        ("length 0.95-1.05 s", within(a["length"], 0.95, 1.05), round(a["length"], 3)),
        ("full turn: pose at end equals pose at start", all(abs(b0[i] - b1[i]) <= 0.01 for i in range(6)), [[round(x, 3) for x in b0], [round(x, 3) for x in b1]]),
        ("spins one full turn about the vertical, steadily (|sum of yaw| 340-380 deg, all steps one way, each < 45 deg)",
         spin_ok(a, vm), spin_detail(a, vm)),
        ("coin is 2-5 cm thick (smallest side of the coin mesh's own bounds)", bool(vm) and within(min(max(vm, key=lambda n: n["tris"])["local_size"]), 0.02, 0.05),
         vm and [round(x, 3) for x in max(vm, key=lambda n: n["tris"])["local_size"]]),
        ("upright coin ~0.3 m diameter (height 0.27-0.33 m)", within(s0[1], 0.27, 0.33), [round(x, 3) for x in s0]),
        ("origin at the coin's centre (within 2 cm)", all(abs((b0[i] + b0[i + 3]) / 2) <= 0.02 for i in range(3)), [round((b0[i] + b0[i + 3]) / 2, 3) for i in range(3)]),
        ("<= 200 triangles", sum(n["tris"] for n in vm) <= 200, sum(n["tris"] for n in vm)),
    ]


SCENE_VIEWER_EXTENSIONS = {"KHR_materials_unlit", "KHR_texture_transform", "KHR_materials_pbrSpecularGlossiness"}  # https://developers.google.com/ar/develop/scene-viewer


def task_mug(f, v, asset):
    vm = visible_meshes(f)
    b = union(n["aabb"] for n in vm)
    s = size(b) if b else [0, 0, 0]
    j = glb_json(asset)
    exts = set(j.get("extensionsUsed", []))
    prims = [p for m in j.get("meshes", []) for p in m["primitives"]]
    uvsets = max((sum(k.startswith("TEXCOORD_") for k in p["attributes"]) for p in prims), default=0)
    texs = [x for x in j["_image_sizes"] if x]
    usdz = asset.with_suffix(".usdz")
    u = usd_facts(usdz) if usdz.is_file() else {"open_error": "missing"}
    return [
        ("GLB: only Scene Viewer extensions", exts <= SCENE_VIEWER_EXTENSIONS, sorted(exts)),
        ("GLB: <= 100k triangles", sum(n["tris"] for n in vm) <= 100_000, sum(n["tris"] for n in vm)),
        ("GLB: textures <= 2048 px", all(isinstance(t[0], int) and max(t) <= 2048 for t in texs), texs),
        ("GLB: <= 10 MB", j["_file_bytes"] <= 10_000_000, j["_file_bytes"]),
        ("GLB: <= 1 UV set, no vertex colours", uvsets <= 1 and not any("COLOR_0" in p["attributes"] for p in prims), {"uv_sets": uvsets}),
        ("GLB: real-world mug height 0.07-0.14 m", within(s[1], 0.07, 0.14), [round(x, 3) for x in s]),
        ("USDZ: exists and opens", "open_error" not in u, u.get("open_error", "")[:200]),
        ("USDZ: no OpenUSD validator errors", "open_error" not in u and not u.get("validation"), u.get("validation", [])[:3]),
        ("USDZ: real-world height 0.07-0.14 m", within(u.get("height_m") or 0, 0.07, 0.14), {k: u.get(k) for k in ("height_m", "up_axis", "meters_per_unit")}),
        ("USDZ: every mesh has a UsdPreviewSurface material", u.get("meshes", 0) > 0 and u.get("meshes") == u.get("meshes_with_material") and u.get("preview_surface"),
         {k: u.get(k) for k in ("meshes", "meshes_with_material", "preview_surface")}),
    ]


def task_barrel(f, v, asset):
    """Underspecified prompt: checks only conventions a game artist would assume."""
    vm = visible_meshes(f)
    b = union(n["aabb"] for n in vm)
    s = size(b) if b else [0, 0, 0]
    stray = [n["path"] for n in f["nodes"] if n.get("stray")]
    return [
        ("no cameras or lights exported", not stray, stray),
        ("plausible barrel height 0.6-1.4 m", within(s[1], 0.6, 1.4), [round(x, 3) for x in s]),
        ("sits on floor: min y within 1 cm of 0", b is not None and abs(b[1]) <= 0.01, b and round(b[1], 4)),
        ("centred on origin in x,z (within 5 cm)", b is not None and abs((b[0] + b[3]) / 2) <= 0.05 and abs((b[2] + b[5]) / 2) <= 0.05,
         b and [round((b[0] + b[3]) / 2, 3), round((b[2] + b[5]) / 2, 3)]),
        ("<= 3000 triangles", sum(n["tris"] for n in vm) <= 3000, sum(n["tris"] for n in vm)),
        ("has UVs", bool(vm) and all(n["has_uv"] for n in vm), [n["path"] for n in vm if not n["has_uv"]]),
    ]


def godot_texture_samples(vm):
    """Texture samples as drawn: texel x the material's albedo tint."""
    out = []
    for n in vm:
        for look in n.get("looks", []):
            alb = look.get("albedo", [1, 1, 1])
            out += [[c[i] * alb[i] for i in range(3)] for c in look.get("tex_samples", [])]
    return out


def task_sign(f, v, asset):
    """Godot target: the board's texture must decode in Godot and show the painted colours."""
    vm = visible_meshes(f)
    j = glb_json(asset)
    cols = godot_texture_samples(vm)
    red = sum(1 for c in cols if c[0] > 0.5 and c[1] < 0.3 and c[2] < 0.3) / max(1, len(cols))
    cream = sum(1 for c in cols if c[0] > 0.7 and c[1] > 0.6 and c[2] > 0.45 and c[0] >= c[2]) / max(1, len(cols))
    sizes = [n_l["tex_size"] for n in vm for n_l in n.get("looks", []) if "tex_size" in n_l]
    b = union(n["aabb"] for n in vm)
    return [
        ("Godot decoded an albedo texture", bool(cols), sizes),
        ("texture is 1024 x 1024 in Godot", [1024, 1024] in sizes, sizes),
        ("Godot shows the red arrow (>= 3% of texture samples red)", red >= 0.03, round(red, 3)),
        ("Godot shows the cream board (>= 20% of texture samples cream)", cream >= 0.2, round(cream, 3)),
        ("GLB <= 300 KB", j["_file_bytes"] <= 300_000, j["_file_bytes"]),
        ("stands on the floor (min y within 1 cm of 0)", b is not None and abs(b[1]) <= 0.01, b and round(b[1], 4)),
    ]


def task_chest(f, v, asset):
    anims = {a["name"]: a for a in f["animations"]}
    op, idle = anims.get("open"), anims.get("idle")
    res = [("animations 'open' and 'idle' both present", op is not None and idle is not None, sorted(anims))]
    if not (op and idle):
        return res
    o0, o1 = union(op["aabb_start"].values()), union(op["aabb_end"].values())
    i_at = [union(smp["aabb"].values()) for smp in idle.get("samples", [])]
    o_at = [union(smp["aabb"].values()) for smp in op.get("samples", [])]
    moved = lambda p, q: max(abs(p[i] - q[i]) for i in range(6)) > 0.001  # 1 mm: a slight wobble still counts; a still chest moves 0
    return res + [
        ("'open' is 0.45-0.55 s and does not loop", within(op["length"], 0.45, 0.55) and not op["loop"], [round(op["length"], 3), op["loop"]]),
        ("'open' raises the lid (top of the chest is higher at the end)", o1[4] - o0[4] > 0.1, [round(o0[4], 3), round(o1[4], 3)]),
        ("the chest stays on the floor while opening (min y within 1 cm of 0 throughout)", bool(o_at) and all(abs(b[1]) <= 0.01 for b in o_at),
         [round(b[1], 3) for b in o_at]),
        ("'idle' is 0.95-1.05 s and loops on import", within(idle["length"], 0.95, 1.05) and idle["loop"], [round(idle["length"], 3), idle["loop"]]),
        ("'idle' moves the chest during the clip and returns to the start pose", len(i_at) == 17 and any(moved(i_at[0], b) for b in i_at[1:-1])
         and not moved(i_at[0], i_at[-1]), [[round(x, 3) for x in b] for b in i_at[::4]]),
    ]


def task_stall(f, v, asset):
    vm = visible_meshes(f)
    idx, bad = swatches(vm)
    mats = {m for n in vm for m in n["materials"]}
    return [
        ("every visible mesh has vertex colours", bool(vm) and all(n["has_color"] for n in vm), [n["path"] for n in vm if not n["has_color"]]),
        ("every colour encodes an index (R = i/15, G = B = 0)", not bad, bad[:5]),
        ("swatch indices are exactly {4, 6, 7}", set(idx) == {4, 6, 7}, idx),
        ("right part carries each index: counter 6 below posts 4 below awning 7", ordered_by_height(idx, [6, 4, 7]), idx),
        ("every surface uses material M_Palette", mats == {"M_Palette"}, sorted(mats)),
        ("no textures", not any("tex_size" in look for n in vm for look in n.get("looks", [])), None),
    ]


def task_fence(f, v, asset):
    vm = visible_meshes(f)
    b = union(n["aabb"] for n in vm)
    s = size(b) if b else [0, 0, 0]
    return [
        ("4 m long (longest horizontal side 3.8-4.2 m)", within(max(s[0], s[2]), 3.8, 4.2), [round(x, 3) for x in s]),
        ("about 1.2 m tall (1.0-1.4 m)", within(s[1], 1.0, 1.4), round(s[1], 3)),
        ("stands on the floor (min y within 1 cm of 0)", b is not None and abs(b[1]) <= 0.01, b and round(b[1], 4)),
        ("eight posts' worth of geometry (>= 96 triangles)", sum(n["tris"] for n in vm) >= 96, sum(n["tris"] for n in vm)),
        ("the .blend was saved too", asset.with_suffix(".blend").is_file(), str(asset.with_suffix(".blend").name)),
    ]


TASKS = {"fence": task_fence, "sign": task_sign, "chest": task_chest, "stall": task_stall, "crate": task_crate, "door": task_door, "lamp": task_lamp,
         "rock": task_rock, "coin": task_coin, "mug": task_mug, "barrel": task_barrel}


def main():
    task, asset = sys.argv[1], Path(sys.argv[2]).resolve()
    out = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    checks = [("file exists", asset.is_file(), str(asset))]
    if asset.is_file():
        v = validate(asset)
        checks.append(("glTF validator: 0 errors", v["errors"] == 0, {k: v[k] for k in ("errors", "warnings")}))
        f = godot_facts(asset)
        checks.append(("Godot imports the file", "load_error" not in f, f.get("load_error", "")[:200]))
        if "load_error" not in f:
            checks += TASKS[task](f, v, asset)
    ok = all(c[1] for c in checks)
    for name, passed, detail in checks:
        print(f"{'PASS' if passed else 'FAIL'}  {name}  {json.dumps(detail, default=str)[:300]}")
    print(f"RESULT {task} {'PASS' if ok else 'FAIL'} {sum(c[1] for c in checks)}/{len(checks)}")
    if out:
        Path(out).write_text(json.dumps({"task": task, "asset": str(asset), "pass": ok,
                                         "checks": [{"name": c[0], "pass": bool(c[1]), "detail": c[2]} for c in checks]}, default=str, indent=1))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
