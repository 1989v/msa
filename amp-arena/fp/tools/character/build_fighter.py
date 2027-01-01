# 인물 한 명을 만들어 GLB 로 내보낸다 (Blender + MPFB, 에셋은 MakeHuman CC0 기본 묶음).
#   blender -b --python build_fighter.py -- <프리셋.json> <출력.glb>   (출력은 assets-raw/char, 그다음 pack-assets.mjs)
# 프리셋: { "macro": {...}, "skin": "...", "eyes": "...", "hair": "...", "clothes": [...], "subdiv": 1 }
import bpy, json, os, sys

from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.locationservice import LocationService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService

preset_path, out_path = sys.argv[sys.argv.index('--') + 1:][:2]
with open(preset_path, encoding='utf-8') as f:
    preset = json.load(f)

for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

data = LocationService.get_user_data()


def asset(kind, name, ext):
    path = os.path.join(data, kind, name, name + ext)
    if not os.path.exists(path):
        raise SystemExit('에셋 없음: ' + path)
    return path


macro = TargetService.get_default_macro_info_dict()
for key, value in preset['macro'].items():
    macro[key] = value

# 관절 도우미 그룹(detailed_helpers)을 빼면 뼈대가 몸에 맞춰지지 않고 기본 위치에 남는다
basemesh = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True,
                                     feet_on_ground=True, scale=0.1, macro_detail_dict=macro)
HumanService.set_character_skin(asset('skins', preset['skin'], '.mhmat'), basemesh, skin_type='GAMEENGINE',
                                material_instances=False)
rig = HumanService.add_builtin_rig(basemesh, 'game_engine', import_weights=True)
if rig is None:
    raise SystemExit('뼈대를 만들지 못했다')

parts = [('eyes', 'high-poly', 'Eyes'), ('eyebrows', preset['eyebrows'], 'Eyebrows'),
         ('eyelashes', preset['eyelashes'], 'Eyelashes'), ('teeth', 'teeth_base', 'Teeth'),
         ('tongue', 'tongue01', 'Tongue')]
if preset.get('hair'):
    parts.append(('hair', preset['hair'], 'Hair'))
for name in preset['clothes']:
    parts.append(('clothes', name, 'Clothes'))
for kind, name, asset_type in parts:
    HumanService.add_mhclo_asset(asset(kind, name, '.mhclo'), basemesh, asset_type=asset_type, subdiv_levels=0,
                                 material_type='GAMEENGINE')

# 모디파이어를 굳히려면 형태 키가 없어야 한다
TargetService.bake_targets(basemesh)

meshes = [o for o in bpy.data.objects if o.type == 'MESH']
levels = int(preset.get('subdiv', 0))
for obj in meshes:
    for mod in list(obj.modifiers):
        if mod.type == 'SUBSURF':
            obj.modifiers.remove(mod)
    if levels > 0 and obj is basemesh:
        mod = obj.modifiers.new('Subdivision', 'SUBSURF')
        mod.levels = levels
        mod.render_levels = levels

report = {'bones': [b.name for b in rig.data.bones], 'meshes': {}}
for obj in meshes:
    report['meshes'][obj.name] = {'verts': len(obj.data.vertices), 'materials': [m.name for m in obj.data.materials if m],
                                  'modifiers': [m.type for m in obj.modifiers]}
report['height'] = max((basemesh.matrix_world @ v.co).z for v in basemesh.data.vertices)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True, export_apply=True,
                          export_skins=True, export_animations=False, export_morph=False, export_tangents=True,
                          export_yup=True, export_image_format='WEBP', export_image_quality=90)
with open(os.path.splitext(out_path)[0] + '.report.json', 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
print('내보냄:', out_path, os.path.getsize(out_path))
