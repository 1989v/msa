import { apiClient } from './client';
import { RANKING_BASE, type Drink } from './ranking';
export type AssignmentType = 'SIMILAR' | 'RELATED';
export interface SearchConcept { id: string; label: string; aliases: string[]; relatedAliases: string[]; assignments: { drinkKey: string; matchType: AssignmentType }[] }
export interface ConceptSnapshot { revision: number; concepts: SearchConcept[]; excludedDrinkKeys?: string[] }
export interface ConceptMenu extends Drink { conceptId: string | null; matchType: 'EXACT' | AssignmentType | null }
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
  const ids = new Set<string>(); const terms = new Set<string>(); const keys = new Set<string>();
  for (const concept of concepts) {
    if (!concept.id.trim() || !concept.label.trim()) return '대표 메뉴 ID와 이름을 입력하세요.';
    if (ids.has(concept.id)) return '대표 메뉴 ID가 중복되었습니다.';
    ids.add(concept.id);
    for (const term of [...concept.aliases, ...concept.relatedAliases]) {
      const value = normalized(term);
      if (!value || terms.has(value)) return '별칭이 비어 있거나 중복되었습니다. 공백과 대소문자를 확인하세요.';
      terms.add(value);
    }
    for (const assignment of concept.assignments) {
      if (keys.has(assignment.drinkKey)) return '같은 실제 메뉴가 여러 대표 메뉴에 연결되었습니다.';
      keys.add(assignment.drinkKey);
    }
  }
  return '';
}
