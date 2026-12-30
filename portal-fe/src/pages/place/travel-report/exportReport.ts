import type {TravelLang} from '../travel/paths';
import {regionLabel} from '../tour3d/regionLabel';
import {observationKst} from '../travel-records/exportRecords';
import {reportCopy} from './reportCopy';
import {reportMap,reportMarkdown,reportSummaryText,type ReportEntry} from './reportModel';
import type {LocalPhoto} from './localPhoto';
export const PNG_ENTRY_LIMIT=20;
const download=(blob:Blob,name:string)=>{const url=URL.createObjectURL(blob),link=document.createElement('a');link.href=url;link.download=name;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
export function downloadReportMarkdown(entries:ReportEntry[],lang:TravelLang,captions:Record<string,string>){download(new Blob([reportMarkdown(entries,lang,reportCopy[lang],captions)],{type:'text/markdown;charset=utf-8'}),'travel-records.md');}
/** Draw selected public report data directly; never rasterize unrelated page content or remote photos. */
export async function downloadReportPng(entries:ReportEntry[],lang:TravelLang,photos:Record<string,LocalPhoto>,captions:Record<string,string>,stillCurrent:()=>boolean=()=>true){
 if(!entries.length||entries.length>PNG_ENTRY_LIMIT)throw Error('PNG entry limit');
 const t=reportCopy[lang],canvas=document.createElement('canvas');canvas.width=1000;
 canvas.height=850+entries.reduce((sum,entry)=>sum+430+(photos[entry.key]?300:0)+(captions[entry.key]?120:0),0);
 if(canvas.height>16000||canvas.height*canvas.width>16_000_000)throw Error('PNG pixel limit');
 const context=canvas.getContext('2d');if(!context)throw Error('Canvas unavailable');
 const page=document.querySelector<HTMLElement>('.travel-report-page');
 const color=(token:string,fallback:string)=>{if(!page)return fallback;const probe=document.createElement('span');probe.style.color=`var(${token})`;page.append(probe);const result=getComputedStyle(probe).color;probe.remove();return result;};
 const paper=color('--kh-hanji','Canvas'),ink=color('--kh-ink','CanvasText'),accent=color('--ko-accent-primary','Highlight');
 context.fillStyle=paper;context.fillRect(0,0,canvas.width,canvas.height);context.fillStyle=ink;context.font='bold 32px system-ui';context.fillText(t.title,50,60);
 context.font='18px system-ui';
 const text=(value:string,y:number,width=900)=>{let line='';for(const character of value){if(context.measureText(line+character).width>width){context.fillText(line,50,y);y+=28;line='';}line+=character;}context.fillText(line,50,y);return y+32;};
 let y=text(reportSummaryText(entries,lang),105);y=text(t.note,y);context.strokeStyle=ink;context.lineWidth=1;context.beginPath();context.moveTo(50,y);context.lineTo(950,y);context.stroke();y+=16;
 const map=reportMap(entries);if(map.pins.length){context.save();context.translate(50,y+16);context.scale(3,3);context.strokeStyle=ink;context.globalAlpha=.12;context.lineWidth=.25;for(const x of [50,100,150,200,250]){context.beginPath();context.moveTo(x,8);context.lineTo(x,152);context.stroke();}for(const y of [40,80,120]){context.beginPath();context.moveTo(8,y);context.lineTo(292,y);context.stroke();}context.globalAlpha=1;context.strokeStyle=accent;context.lineWidth=0.8;
 for(const line of map.lines){context.beginPath();context.moveTo(line.a.x,line.a.y);context.lineTo(line.b.x,line.b.y);context.stroke();}
 for(const pin of map.pins){context.fillStyle=accent;context.beginPath();context.arc(pin.x,pin.y,7,0,Math.PI*2);context.fill();context.fillStyle=paper;context.font='7px system-ui';context.textAlign='center';context.fillText(pin.numbers.length>1?`${pin.numbers[0]}+${pin.numbers.length-1}`:String(pin.numbers[0]),pin.x,pin.y+2.5);}
 context.restore();context.fillStyle=ink;context.font='16px system-ui';y+=510;y=text(t.mapNote,y);}else{y=text(t.missing,y);}
 let previousDay='';
 for(let index=0;index<entries.length;index++){
  if(!stillCurrent())throw Error('Report closed');const entry=entries[index],day=observationKst(entry.timestamp).slice(0,10);if(day!==previousDay){context.font='bold 20px system-ui';y=text(day,y+20);previousDay=day;}context.font='bold 23px system-ui';y=text(`${index+1}. ${entry.label}`,y+20);context.font='16px system-ui';
  if(entry.region)y=text(regionLabel(entry.region,lang),y);
  if(entry.observedAt)y=text(`${t.observation}: ${observationKst(entry.observedAt)}`,y);
  if(entry.stampedAt)y=text(`${t.stamp}: ${observationKst(entry.stampedAt)}`,y);
  const photo=photos[entry.key];if(photo){const bitmap=await createImageBitmap(photo.blob);try{if(!stillCurrent())throw Error('Report closed');const scale=Math.min(600/photo.width,260/photo.height);context.drawImage(bitmap,50,y,photo.width*scale,photo.height*scale);y+=photo.height*scale+16;}finally{bitmap.close();}}
  if(captions[entry.key])y=text(captions[entry.key],y);y+=18;
 }
 if(y+40>canvas.height)throw Error('PNG height limit');
 const cropped=document.createElement('canvas');cropped.width=canvas.width;cropped.height=Math.ceil(y+40);const target=cropped.getContext('2d');if(!target)throw Error('Canvas unavailable');target.drawImage(canvas,0,0,cropped.width,cropped.height,0,0,cropped.width,cropped.height);
 const blob=await new Promise<Blob>((resolve,reject)=>cropped.toBlob(value=>value?resolve(value):reject(Error('PNG unavailable')),'image/png'));if(!stillCurrent())throw Error('Report closed');download(blob,'travel-report.png');
}
