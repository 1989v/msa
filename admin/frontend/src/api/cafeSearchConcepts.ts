import { apiClient } from './client';
import { RANKING_BASE, type Drink } from './ranking';
export type AssignmentType = 'SIMILAR' | 'RELATED';
export interface SearchConcept { searchVisible?: boolean; searchPriority?: number; id: string; label: string; aliases: string[]; queryAliases?: string[]; relatedAliases: string[]; assignments: { drinkKey: string; matchType: AssignmentType }[] }
export interface ConceptSnapshot { revision: number; concepts: SearchConcept[]; excludedDrinkKeys?: string[] }
export interface ConceptMenu extends Drink { matchReason?: 'EXACT_NAME' | 'REGISTERED_ALIAS' | 'SIMILAR' | 'RELATED' | null; conceptId: string | null; matchType: 'EXACT' | AssignmentType | null }
export interface ConceptMenuPage { content: ConceptMenu[]; totalElements: number; page: number; size: number }
export const CONCEPT_PATH = 'cafe/search-concepts';
export async function saveConcepts(snapshot: ConceptSnapshot): Promise<ConceptSnapshot> {
  return (await apiClient.put<{ data: ConceptSnapshot }>(`${RANKING_BASE}/${CONCEPT_PATH}`, snapshot)).data.data;
}
export async function previewConcepts(q: string): Promise<ConceptMenuPage> {
  return (await apiClient.post<{ data: ConceptMenuPage }>(`${RANKING_BASE}/${CONCEPT_PATH}/preview`, { q, match: 'all', includeRelated: true })).data.data;
}
const normalized = (value: string) => value.normalize('NFKC').toLocaleLowerCase().replace(/\s+/g, '');
export function conceptValidation(concepts: SearchConcept[]): string {
  const ids = new Set<string>(); const terms = new Map<string, string>(); const aliases = new Set<string>(); const keys = new Set<string>();
  if (concepts.length > 100 || concepts.reduce((n, c) => n + c.aliases.length + c.relatedAliases.length + (c.queryAliases?.length ?? 0), 0) > 1000 || concepts.reduce((n, c) => n + c.assignments.length, 0) > 200) return '사전 한도는 대표 메뉴 100개·전체 별칭 1,000개·실제 메뉴 연결 200개입니다.';
  for (const concept of concepts) {
    if (!Number.isInteger(concept.searchPriority ?? 0) || Math.abs(concept.searchPriority ?? 0) > 1000) return '검색 우선순위는 -1000부터 1000까지 정수입니다.';
    if (!concept.id.trim() || !concept.label.trim()) return '대표 메뉴 ID와 이름을 입력하세요.';
    if (ids.has(concept.id)) return '대표 메뉴 ID가 중복되었습니다.';
    ids.add(concept.id);
    for (const term of [concept.label, ...concept.aliases, ...concept.relatedAliases, ...(concept.queryAliases ?? [])]) {
      const value = normalized(term);
      if (!value || (terms.has(value) && terms.get(value) !== concept.id)) return '이름·별칭이 비어 있거나 다른 대표 메뉴와 중복되었습니다.';
      terms.set(value, concept.id);
    }
    for (const term of [...concept.aliases, ...concept.relatedAliases, ...(concept.queryAliases ?? [])]) {
      const value = normalized(term);
      if (aliases.has(value)) return '별칭이 중복되었습니다. 공백과 대소문자를 확인하세요.';
      aliases.add(value);
    }
    for (const assignment of concept.assignments) {
      if (keys.has(assignment.drinkKey)) return '같은 실제 메뉴가 여러 대표 메뉴에 연결되었습니다.';
      keys.add(assignment.drinkKey);
    }
  }
  return '';
}
