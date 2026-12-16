import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { readAttachment, screenshotBlob } from '../attachment';

const png = [137, 80, 78, 71, 13, 10, 26, 10, 0];
function file(name = 'private.png', bytes = png, type = 'image/png', size = bytes.length) {
  return { name, type, size, arrayBuffer: async () => Uint8Array.from(bytes).buffer } as File;
}
let dimensions = [2048, 2048];
let decode = true;
beforeEach(() => {
  dimensions = [2048, 2048]; decode = true;
  vi.stubGlobal('Image', class {
    naturalWidth = dimensions[0]; naturalHeight = dimensions[1];
    onload = () => {}; onerror = () => {};
    set src(_url: string) { queueMicrotask(() => decode ? this.onload() : this.onerror()); }
  });
  URL.createObjectURL = vi.fn(() => 'blob:preview');
  URL.revokeObjectURL = vi.fn();
});
afterEach(() => vi.unstubAllGlobals());
describe('original screenshot validation', () => {
  it('preserves original PNG/JPEG bytes and lowercase extension without a filename', async () => {
    const result = await readAttachment(file('private.PNG'));
    expect(result.base64).toBe(btoa(String.fromCharCode(...png)));
    expect(result.extension).toBe('png');
    expect(result).not.toHaveProperty('name');
    expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:preview');
    expect((await readAttachment(file('private.JPEG', [255, 216, 255, 0], 'image/jpeg'))).extension).toBe('jpeg');
  });
  it.each([
    ['png', png, 'image/png', 9], ['note.txt', png, 'text/plain', 9], ['image.gif', png, 'image/png', 9],
    ['image.jpg', png, 'image/jpeg', 9], ['image.png', [0, 0, 0, 0], 'image/png', 4],
    ['image.png', png, 'image/jpeg', 9], ['image.png', png, 'image/png', 640 * 1024 + 1],
    ['image.png', png, 'image/png', 0],
  ])('rejects unsupported, disguised or excessive input %s', async (name, bytes, type, size) => {
    await expect(readAttachment(file(name, bytes, type, size))).rejects.toThrow();
  });
  it('requires decoding and enforces both dimension limits with cleanup', async () => {
    decode = false;
    await expect(readAttachment(file())).rejects.toThrow();
    decode = true; dimensions = [2049, 1];
    await expect(readAttachment(file())).rejects.toThrow();
    dimensions = [1, 2049];
    await expect(readAttachment(file())).rejects.toThrow();
    expect(URL.revokeObjectURL).toHaveBeenCalledTimes(3);
  });
  it('allows exactly 640 KiB and missing MIME only with a matching signature', async () => {
    const bytes = new Array(640 * 1024).fill(0); bytes.splice(0, 8, ...png.slice(0, 8));
    await expect(readAttachment(file('private.png', bytes, ''))).resolves.toHaveProperty('extension', 'png');
  });
  it('only creates JPEG blobs from raw standard base64 for viewing', () => {
    expect(screenshotBlob('/9j/AA==').type).toBe('image/jpeg');
    expect(() => screenshotBlob('data:image/jpeg;base64,/9j/AA==')).toThrow();
    expect(() => screenshotBlob('PHN2Zz4=')).toThrow();
  });
});
