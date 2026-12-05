# Run with Blender's Python (it bundles OpenUSD): blender -b --factory-startup --python usd_facts.py -- <file.usdz>
# Prints one line "USDFACTS {json}": OpenUSD validator errors, stage metadata, size in metres, materials.
import json, sys
from pxr import Usd, UsdGeom, UsdShade, UsdValidation

path = sys.argv[sys.argv.index("--") + 1]
facts = {}
stage = Usd.Stage.Open(path)
if not stage:
    print("USDFACTS " + json.dumps({"open_error": path}))
    sys.exit(0)
ctx = UsdValidation.ValidationContext(UsdValidation.ValidationRegistry().GetOrLoadAllValidators())
errs = ctx.Validate(stage)
facts["validation"] = [{"name": e.GetName(), "type": str(e.GetType()), "msg": e.GetMessage()[:200]}
                       for e in errs if "Error" in str(e.GetType())]
facts["up_axis"] = UsdGeom.GetStageUpAxis(stage)
mpu = UsdGeom.GetStageMetersPerUnit(stage)
facts["meters_per_unit"] = mpu
bbox = UsdGeom.BBoxCache(Usd.TimeCode.Default(), [UsdGeom.Tokens.default_, UsdGeom.Tokens.render]).ComputeWorldBound(stage.GetPseudoRoot()).ComputeAlignedRange()
size = [(bbox.GetMax()[i] - bbox.GetMin()[i]) * mpu for i in range(3)] if not bbox.IsEmpty() else [0, 0, 0]
facts["size_m"] = size
up = {"Y": 1, "Z": 2}.get(facts["up_axis"], 1)
facts["height_m"] = size[up]
facts["min_up_m"] = (bbox.GetMin()[up] * mpu) if not bbox.IsEmpty() else None
meshes = [p for p in stage.Traverse() if p.IsA(UsdGeom.Mesh)]
facts["meshes"] = len(meshes)
bound = 0
for m in meshes:
    mat, _ = UsdShade.MaterialBindingAPI(m).ComputeBoundMaterial()
    if mat:
        bound += 1
facts["meshes_with_material"] = bound
facts["preview_surface"] = any(p.IsA(UsdShade.Shader) and UsdShade.Shader(p).GetIdAttr().Get() == "UsdPreviewSurface" for p in stage.Traverse())
print("USDFACTS " + json.dumps(facts))
