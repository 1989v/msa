import layers from './kit/layers.webp?url';
import court from './kit/court.webp?url';
import slab from './kit/slab.webp?url';
import sky from './kit/sky.webp?url';
import packs from './packs.json';
import type { DioramaUrls } from './scene';

const files: Record<string, string> = packs;
export function dioramaUrls(id: string): DioramaUrls {
  if (!files[id]) throw new Error(`No diorama for ${id}`);
  return { base: `/dioramas/packs/${files[id]}`, kit: { layers, court, slab, sky } };
}
