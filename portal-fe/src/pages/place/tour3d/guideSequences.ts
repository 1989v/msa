import reviewed from './guide-sequences.json';
import type {Site} from './types';
export interface GuideSequence {id:string;pointIds:string[]}
/** A suggested reading order only. No walking time, route or access claim. */
export function guideSequences(site:Site):GuideSequence[] {
 if(site.points.length<2)return [];
 const sequences=(reviewed as Record<string,GuideSequence[]>)[site.id];
 return sequences ?? [{id:'default',pointIds:site.points.map(point=>point.id)}];
}
