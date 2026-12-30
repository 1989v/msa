import {expect,it,vi} from 'vitest';
import {photoDimensions,photoSize,downsamplePhoto,PHOTO_FILE_LIMIT} from '../localPhoto';
it('rejects spoofed, excessive and unsupported images before decode',async()=>{
 const png=new Uint8Array(24);png.set([137,80,78,71,13,10,26,10]);png.set([73,72,68,82],12);const view=new DataView(png.buffer);view.setUint32(16,4000);view.setUint32(20,4000);expect(photoDimensions(png,'image/png')).toEqual({width:4000,height:4000});view.setUint32(20,4001);expect(()=>photoDimensions(png,'image/png')).toThrow();expect(()=>photoDimensions(png,'image/jpeg')).toThrow();const bitmap=vi.fn();vi.stubGlobal('createImageBitmap',bitmap);await expect(downsamplePhoto(new File(['<svg/>'],'x.svg',{type:'image/svg+xml'}))).rejects.toThrow();await expect(downsamplePhoto(new File([new Uint8Array(PHOTO_FILE_LIMIT+1)],'x.png',{type:'image/png'}))).rejects.toThrow();expect(bitmap).not.toHaveBeenCalled();vi.unstubAllGlobals();
});
it('downsamples without enlarging and preserves aspect',()=>{expect(photoSize(4000,2000)).toEqual({width:1200,height:600});expect(photoSize(300,200)).toEqual({width:300,height:200});});
