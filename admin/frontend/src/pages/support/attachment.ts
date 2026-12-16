export function screenshotBlob(base64: string): Blob {
  if (!base64.length || base64.length > 2_000_000 || base64.length % 4 !== 0 || /[^A-Za-z0-9+/=]/.test(base64) || !/^[A-Za-z0-9+/]*={0,2}$/.test(base64)) throw new Error('invalid screenshot');
  const bytes = Uint8Array.from(atob(base64), character => character.charCodeAt(0));
  if (bytes[0] !== 255 || bytes[1] !== 216 || bytes[2] !== 255) throw new Error('invalid screenshot');
  return new Blob([bytes], { type: 'image/jpeg' });
}
