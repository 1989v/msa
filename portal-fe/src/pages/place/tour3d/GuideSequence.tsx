import {useState} from 'react';
import type {GuideLang} from './regionLabel';
import type {Site} from './types';
import {guideSequences} from './guideSequences';
import {localizedPointTitle} from './guide-locales';
import {useGuideProgress} from './guideProgress';
const labels={
 ko:{open:'해설 보기',title:'추천 해설 순서',choose:'해설 묶음',default:'전체 해설',highlights:'주요 장소',garden:'전각과 정원',photo:'사진 명소',fortress:'성곽',palace:'행궁',note:'해설을 읽는 추천 순서입니다. 실제 보행 경로가 아니며, 출입 가능 여부는 현장에서 확인하세요.',start:'첫 해설 보기',previous:'이전 해설',next:'다음 해설',all:'전체 해설 순서',mark:'방문 표시',undo:'방문 표시 취소',progress:'직접 방문 표시'},
 en:{open:'Open guide',title:'Suggested guide order',choose:'Guide sequence',default:'All guides',highlights:'Highlights',garden:'Halls and gardens',photo:'Photo sights',fortress:'Fortress',palace:'Royal residence',note:'Suggested reading order, not a walking route. Confirm current access on site.',start:'Open first guide',previous:'Previous guide',next:'Next guide',all:'Show all guide stops',mark:'Mark visited',undo:'Undo visit',progress:'Manually marked visits'},
 ja:{open:'解説を開く',title:'おすすめの解説順',choose:'解説の組み合わせ',default:'すべての解説',highlights:'主なスポット',garden:'殿閣と庭園',photo:'写真スポット',fortress:'城郭',palace:'行宮',note:'解説を読むおすすめ順です。徒歩ルートではありません。立ち入りの可否は現地でご確認ください。',start:'最初の解説を開く',previous:'前の解説',next:'次の解説',all:'解説順をすべて見る',mark:'訪問済みにする',undo:'訪問記録を取り消す',progress:'手動の訪問記録'},
 'zh-CN':{open:'打开解说',title:'推荐解说顺序',choose:'解说组合',default:'全部解说',highlights:'主要景点',garden:'殿阁与庭园',photo:'摄影景点',fortress:'城郭',palace:'行宫',note:'这是推荐阅读顺序，并非步行路线。请在现场确认是否允许进入。',start:'打开首个解说',previous:'上一个解说',next:'下一个解说',all:'查看全部解说顺序',mark:'标记已到访',undo:'撤销到访标记',progress:'手动到访记录'},
};
export default function GuideSequence({site,lang,selected,onSelect}:{site:Site;lang:GuideLang;selected:string;onSelect:(id:string)=>void}) {
 const t=labels[lang],sequences=guideSequences(site);
 const [picked,setPicked]=useState('');
 const sequence=sequences.find(item=>item.id===picked)??sequences[0];
 const {visited,toggleVisited}=useGuideProgress(site);
 if(!sequence)return null;
 const points=sequence.pointIds.flatMap(id=>{const point=site.points.find(point=>point.id===id);return point?[point]:[];});
 const index=points.findIndex(point=>point.id===selected),current=points[index];
 const title=(point:Site['points'][number])=>localizedPointTitle(point.id,lang)??(lang==='en'?point.titleEn??point.title:point.title);
 return <section className="tour3d-sequence" aria-label={t.title}>
  <h3>{t.title}</h3>
  {sequences.length>1&&<label>{t.choose}<select value={sequence.id} onChange={event=>setPicked(event.target.value)}>{sequences.map(item=><option key={item.id} value={item.id}>{t[item.id as keyof typeof t]??t.default}</option>)}</select></label>}
  <p className="tour3d-sequence-note">{t.note}</p>
  <div className="tour3d-sequence-controls">
   <button type="button" disabled={index<=0} onClick={()=>onSelect(points[index-1].id)}>{t.previous}</button>
   <span>{index+1} / {points.length}</span>
   <button type="button" disabled={index>=points.length-1} onClick={()=>onSelect(points[index+1].id)}>{index<0?t.start:t.next}</button>
  </div>
  <p>{t.progress}: {points.filter(point=>visited.includes(point.id)).length} / {points.length}</p>
  {current&&<button type="button" aria-pressed={visited.includes(current.id)} onClick={()=>toggleVisited(current.id)}>{title(current)} · {visited.includes(current.id)?t.undo:t.mark}</button>}
  <details><summary>{t.all}</summary><ol>{points.map(point=><li key={point.id}><button type="button" aria-label={`${title(point)} · ${t.open}`} aria-current={selected===point.id?'step':undefined} onClick={()=>onSelect(point.id)}>{title(point)}{visited.includes(point.id)?' ✓':''}</button></li>)}</ol></details>
 </section>;
}
