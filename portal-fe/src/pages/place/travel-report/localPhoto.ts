export const PHOTO_FILE_LIMIT=10*1024*1024;
export const PHOTO_PIXEL_LIMIT=16_000_000;
export const PHOTO_COUNT_LIMIT=12;
export interface LocalPhoto {url:string;width:number;height:number;blob:Blob}
/** Decode dimensions before allocating an image; SVG, remote URLs and unbounded images are rejected. */
export function photoDimensions(bytes:Uint8Array,mime:string):{width:number;height:number}{
 const view=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 let width=0,height=0;
 if(mime==='image/png'&&bytes.length>=24&&[137,80,78,71,13,10,26,10].every((byte,index)=>bytes[index]===byte)&&String.fromCharCode(...bytes.slice(12,16))==='IHDR'){
  width=view.getUint32(16);height=view.getUint32(20);
 }else if(mime==='image/jpeg'&&bytes[0]===255&&bytes[1]===216){
  let offset=2;
  while(offset+4<=bytes.length){
   if(bytes[offset]!==255)break;
   while(bytes[offset]===255)offset++;
   const marker=bytes[offset++];if(marker===217||marker===218)break;
   if(marker===1||(marker>=208&&marker<=215))continue;
   if(offset+2>bytes.length)break;
   const length=view.getUint16(offset);if(length<2||offset+length>bytes.length)break;
   if([192,193,194,195,197,198,199,201,202,203,205,206,207].includes(marker)&&length>=7){height=view.getUint16(offset+3);width=view.getUint16(offset+5);break;}
   offset+=length;
  }
 }else if(mime==='image/webp'&&bytes.length>=30&&String.fromCharCode(...bytes.slice(0,4))==='RIFF'&&String.fromCharCode(...bytes.slice(8,12))==='WEBP'){
  const kind=String.fromCharCode(...bytes.slice(12,16));
  if(kind==='VP8X'){width=1+bytes[24]+(bytes[25]<<8)+(bytes[26]<<16);height=1+bytes[27]+(bytes[28]<<8)+(bytes[29]<<16);}
  else if(kind==='VP8 '&&bytes[23]===157&&bytes[24]===1&&bytes[25]===42){width=view.getUint16(26,true)&0x3fff;height=view.getUint16(28,true)&0x3fff;}
  else if(kind==='VP8L'&&bytes[20]===47){width=1+((bytes[21]|(bytes[22]<<8))&0x3fff);height=1+(((bytes[22]>>6)|(bytes[23]<<2)|(bytes[24]<<10))&0x3fff);}
 }
 if(width<1||height<1||width>12000||height>12000||width*height>PHOTO_PIXEL_LIMIT)throw Error('Unsupported photo dimensions');
 return {width,height};
}
export function photoSize(width:number,height:number,max=1200){const scale=Math.min(1,max/width,max/height);return {width:Math.max(1,Math.round(width*scale)),height:Math.max(1,Math.round(height*scale))};}
export async function downsamplePhoto(file:File):Promise<LocalPhoto>{
 if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size<1||file.size>PHOTO_FILE_LIMIT)throw Error('Unsupported photo file');
 photoDimensions(new Uint8Array(await file.slice(0,131072).arrayBuffer()),file.type);
 const bitmap=await createImageBitmap(file);
 try{
  if(bitmap.width*bitmap.height>PHOTO_PIXEL_LIMIT||bitmap.width<1||bitmap.height<1)throw Error('Unsupported decoded dimensions');
  const size=photoSize(bitmap.width,bitmap.height),canvas=document.createElement('canvas');canvas.width=size.width;canvas.height=size.height;
  const context=canvas.getContext('2d');if(!context)throw Error('Canvas unavailable');context.drawImage(bitmap,0,0,size.width,size.height);
  // Canvas creates a new JPEG without original metadata or file bytes.
  const blob=await new Promise<Blob>((resolve,reject)=>canvas.toBlob(value=>value?resolve(value):reject(Error('Photo encoding failed')),'image/jpeg',0.82));
  return {url:URL.createObjectURL(blob),blob,...size};
 }finally{bitmap.close();}
}
export function disposePhoto(photo?:LocalPhoto){if(photo)URL.revokeObjectURL(photo.url);}
