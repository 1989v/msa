"""capture script variant that may look upward and takes the field of view of a photograph; for comparison pictures only"""
import os
T = os.path.expanduser('~/.cache/msa-diorama/tools/')
s = open(T + 'shots.mjs').read()
a = 'S.flight=null; const spec'
assert s.count(a) == 1
b = 'S.flight=null; const FOV=${+(process.env.FOV??45)}; S.controls.maxPolarAngle=Math.PI; S.controls.minPolarAngle=0; S.camera.fov=FOV; S.camera.updateProjectionMatrix(); const spec'
open(T + 'shots-free.mjs', 'w').write(s.replace(a, b))
q = open(T + 'shoot.sh').read()
open(T + 'shoot-free.sh', 'w').write(q.replace('shots.mjs', 'shots-free.mjs'))
os.chmod(T + 'shoot-free.sh', 0o755)
p = os.path.expanduser('~/IdeaProjects/msa-diorama-jeolla/portal-fe/src/pages/place/tour3d/diorama/surface.glsl.ts')
g = open(p).read()
a = 's=mix(s,L(vec3(96.,74.,67.)),step(.72,t)*.8); s=mix(s,L(vec3(108.,113.,104.)),step(t,.18)*.8); s=mix(s,L(vec3(138.,112.,86.)),step(.965,t)*.7); c=mix(c,s*mix(.70,1.22,fract(t*9.7))'
assert g.count(a) == 1
g = g.replace(a, 's=mix(s,L(vec3(94.,81.,76.)),step(.74,t)*.8); s=mix(s,L(vec3(103.,105.,101.)),step(t,.18)*.8); s=mix(s,L(vec3(122.,109.,94.)),step(.965,t)*.7); c=mix(c,s*mix(.72,1.20,fract(t*9.7))')
open(p, 'w').write(g)
