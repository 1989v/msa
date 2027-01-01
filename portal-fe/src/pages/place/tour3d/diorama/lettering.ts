import { letters, words } from './lettering.json';

/** Words printed on menus and cartons, one to a cell of a small texture. A letter is LETTER texels high. */
const LETTER = 48, MARGIN = 4, CELL = { w: 208, h: LETTER + 2 * MARGIN }, COLUMNS = 2, ROWS = Math.ceil(words.length / COLUMNS);
const advance = (c: string) => (c === ',' ? 0.3 : c === ' ' ? 0.45 : c >= '0' && c <= '9' ? 0.6 : 1.04);
const WIDTHS = words.map((word) => [...word].reduce((sum, c) => sum + advance(c), 0));

/** Draws the words; rows run upwards, as texture coordinates do. */
export function drawWords(): { data: Uint8Array; width: number; height: number } {
  const canvas = document.createElement('canvas'), width = (canvas.width = CELL.w * COLUMNS), height = (canvas.height = CELL.h * ROWS);
  const context = canvas.getContext('2d', { willReadFrequently: true })!;
  Object.assign(context, { strokeStyle: '#fff', lineWidth: LETTER * 0.115, lineJoin: 'miter', lineCap: 'square' });
  words.forEach((word, i) => {
    let x = Math.floor(i / ROWS) * CELL.w + MARGIN;
    const foot = height - (i % ROWS) * CELL.h - MARGIN;
    for (const c of word) {
      const wide = LETTER * (advance(c) < 1 ? advance(c) * 0.84 : 0.94);
      for (const stroke of (letters as Record<string, string>)[c]?.split('|') ?? []) {
        context.beginPath();
        stroke.split(' ').forEach((point) => { const [u, v] = point.split(',').map(Number); context.lineTo(x + 2 + (u / 100) * wide, foot - 2 - (v / 100) * (LETTER - 4)); });
        context.stroke();
      }
      x += LETTER * advance(c);
    }
  });
  const source = context.getImageData(0, 0, width, height).data, data = new Uint8Array(width * height);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) data[(height - 1 - y) * width + x] = source[(y * width + x) * 4 + 3];
  return { data, width, height };
}

/** word(p, w, …): ink of word w at p, counted in letter heights from its lower left corner; gx, gy: how p changes from pixel to pixel. */
export const WORD_GLSL = /* glsl */ `uniform sampler2D uWord; const float WN[${words.length}]=float[${words.length}](${WIDTHS.map((w) => w.toFixed(2)).join(',')});
float word(vec2 p,int w,vec2 gx,vec2 gy){ if(p.x<0.||p.y<0.||p.x>WN[w]||p.y>1.) return 0.; const vec2 s=vec2(${LETTER}.)/vec2(${CELL.w * COLUMNS}.,${CELL.h * ROWS}.); vec2 o=vec2(float(w/${ROWS})*${CELL.w}.,float(w%${ROWS})*${CELL.h}.)/${LETTER}.+${(MARGIN / LETTER).toFixed(4)}; return textureGrad(uWord,(o+p)*s,gx*s,gy*s).x; }`;
