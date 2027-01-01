# tris.sh <site>: triangles of the meshes drawn in the browser
F=$LANE_ROOT/portal-fe; W=$(python -c "import pack;print(pack.WORK)")
python - "$1" "$W" "$S" <<'P'
import pickle,sys,json
sys.path.insert(0,'.'); D=pickle.load(open(f'{sys.argv[2]}/{sys.argv[1]}/site.pkl','rb')); json.dump(dict(city=[int(v) for v in D['city']],walls=[int(v) for v in D['walls']],mats=D['mats']),open(sys.argv[3]+'/mg/rows.json','w'))
P
cat > $F/.tris.ts <<'P'
import { readFileSync } from 'node:fs';
import { drawBuildings, drawWalls } from './src/pages/place/tour3d/diorama/drawn';
const d = JSON.parse(readFileSync(process.argv[2], 'utf8')), t = performance.now();
for (const [n, g] of [['city', drawBuildings(Int16Array.from(d.city), d.mats)], ['walls', drawWalls(Int16Array.from(d.walls), d.mats)]] as const) console.log(n, g ? [g.index!.count / 3, g.attributes.position.count] : 0);
console.log('ms', Math.round(performance.now() - t));
P
(cd $F && node_modules/.bin/esbuild .tris.ts --bundle --platform=node --format=esm --outfile=$S/mg/tris.mjs --log-level=error); rm $F/.tris.ts; node $S/mg/tris.mjs $S/mg/rows.json
