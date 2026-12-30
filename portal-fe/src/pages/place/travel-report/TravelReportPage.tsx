import type {TravelLang} from '../travel/paths';
import {regionLabel} from '../tour3d/regionLabel';
import {observationKst} from '../travel-records/exportRecords';
import {reportDays,reportMap,reportSummaryText,type ReportEntry} from './reportModel';
import {reportCopy} from './reportCopy';
import type {LocalPhoto} from './localPhoto';
export default function TravelReportPage({entries,lang,photos={},captions={}}:{entries:ReportEntry[];lang:TravelLang;photos?:Record<string,LocalPhoto>;captions?:Record<string,string>}){
 const t=reportCopy[lang],map=reportMap(entries),days=reportDays(entries);
 const dateTitle=days.length>1?`${days[0].day} – ${days.at(-1)!.day}`:days[0]?.day??t.title;
 return <article className="travel-report-page" lang={lang}>
  <header><p className="travel-report-eyebrow">{t.title}</p><h1>{dateTitle}</h1><div className="travel-report-summary">{reportSummaryText(entries,lang)}</div><p>{t.note}</p></header>
  {map.pins.length>0&&<figure className="travel-report-map"><svg viewBox="0 0 300 160" role="img" aria-label={t.mapNote}><g className="travel-report-grid" aria-hidden="true">{[50,100,150,200,250].map(x=><line key={`x${x}`} x1={x} y1="8" x2={x} y2="152"/>)}{[40,80,120].map(y=><line key={`y${y}`} x1="8" y1={y} x2="292" y2={y}/>)}<text x="274" y="15">N ↑</text></g>{map.lines.map((line,index)=><line key={index} x1={line.a.x} y1={line.a.y} x2={line.b.x} y2={line.b.y}/>)}{map.pins.map(pin=><g key={`${pin.x}/${pin.y}`}><title>{pin.numbers.join(' · ')}. {pin.labels.join(' / ')}</title><circle cx={pin.x} cy={pin.y} r="8"/><text x={pin.x} y={pin.y} textAnchor="middle" dy="3">{pin.numbers.length>1?`${pin.numbers[0]}+${pin.numbers.length-1}`:pin.numbers[0]}</text></g>)}</svg><figcaption>{t.mapNote}</figcaption></figure>}
  {reportDays(entries).map(({day,entries:rows})=><section className="travel-report-day" key={day}><h2>{day} <small>KST</small></h2><ol>{rows.map(entry=><li key={entry.key} className="travel-report-entry"><div className="travel-report-entry-heading"><span className="travel-report-number">{entries.indexOf(entry)+1}</span><div><h3>{entry.label}</h3><p>{entry.region?regionLabel(entry.region,lang):t.missing}</p></div></div><dl>{entry.observedAt&&<div><dt>{t.observation}</dt><dd>{observationKst(entry.observedAt)}</dd></div>}{entry.stampedAt&&<div><dt>{t.stamp}</dt><dd>{observationKst(entry.stampedAt)}</dd></div>}</dl>{photos[entry.key]&&<img src={photos[entry.key].url} width={photos[entry.key].width} height={photos[entry.key].height} alt={entry.label}/>} {captions[entry.key]&&<p className="travel-report-caption">{captions[entry.key]}</p>}</li>)}</ol></section>)}
  <footer><p>{t.note}</p><p>{t.mapNote}</p></footer>
 </article>;
}
