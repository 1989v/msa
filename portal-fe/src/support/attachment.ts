export interface Screenshot {
  base64: string;
  extension: 'png' | 'jpg' | 'jpeg';
  blob: Blob;
}

export async function readAttachment(file: File): Promise<Screenshot> {
  const extension = file.name.toLowerCase().split('.').pop();
  if (!/\.(png|jpe?g)$/i.test(file.name) || !extension || !['png', 'jpg', 'jpeg'].includes(extension) || file.size < 1 || file.size > 640 * 1024) throw new Error('invalid screenshot');
  const png = extension === 'png';
  const mime = png ? 'image/png' : 'image/jpeg';
  if (file.type && file.type !== mime) throw new Error('invalid screenshot');
  const bytes = new Uint8Array(await file.arrayBuffer());
  if (bytes.length < 4 || bytes.length > 640 * 1024) throw new Error('invalid screenshot');
  const validSignature = png
    ? bytes.length >= 8 && [137, 80, 78, 71, 13, 10, 26, 10].every((value, index) => bytes[index] === value)
    : bytes[0] === 255 && bytes[1] === 216 && bytes[2] === 255;
  if (!validSignature) throw new Error('invalid screenshot');
  const blob = new Blob([bytes], { type: mime });
  const url = URL.createObjectURL(blob);
  try {
    await new Promise<void>((resolve, reject) => {
      const image = new Image();
      image.onload = () => image.naturalWidth > 0 && image.naturalHeight > 0 && image.naturalWidth <= 2048 && image.naturalHeight <= 2048 ? resolve() : reject(new Error('invalid dimensions'));
      image.onerror = () => reject(new Error('invalid image'));
      image.src = url;
    });
  } finally { URL.revokeObjectURL(url); }
  let binary = '';
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return { base64: btoa(binary), extension: extension as Screenshot['extension'], blob };
}

export function screenshotBlob(base64: string): Blob {
  if (!base64.length || base64.length > 2_000_000 || base64.length % 4 !== 0 || /[^A-Za-z0-9+/=]/.test(base64) || !/^[A-Za-z0-9+/]*={0,2}$/.test(base64)) throw new Error('invalid screenshot');
  const bytes = Uint8Array.from(atob(base64), character => character.charCodeAt(0));
  if (bytes[0] !== 255 || bytes[1] !== 216 || bytes[2] !== 255) throw new Error('invalid screenshot');
  return new Blob([bytes], { type: 'image/jpeg' });
}
