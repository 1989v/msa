import assets from 'virtual:tour-map-assets';
export function tourMapUrl(id: string): string {
  const url = assets[id];
  if (!url) throw new Error('Unknown tour scene');
  return url;
}
