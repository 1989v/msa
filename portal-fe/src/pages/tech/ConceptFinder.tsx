import { useId, useMemo, useRef, useState } from 'react';
import type { DrillData } from './TechDrillPage';
import './ConceptFinder.css';

interface Props {
  data: DrillData;
  paths: Map<string, { owner: string; id: string }[]>;
  onSelect: (id: string) => void;
}

const PAGE_SIZE = 8;
const normalize = (value: string) => value.normalize('NFKC').toLocaleLowerCase().replace(/\s+/g, ' ').trim();

/** Search only concepts with a navigable path supplied by the page. */
export default function ConceptFinder({ data, paths, onSelect }: Props) {
  const [query, setQuery] = useState('');
  const [limit, setLimit] = useState(PAGE_SIZE);
  const input = useRef<HTMLInputElement>(null);
  const id = useId();
  const needle = normalize(query);
  const availableCount = [...paths].filter(([conceptId, path]) => path.length > 0 && data.concepts[conceptId]).length;
  const results = useMemo(() => {
    if (!needle) return [];
    const tokens = needle.split(' ');
    return [...paths.entries()].flatMap(([conceptId, path]) => {
      const concept = data.concepts[conceptId];
      if (!concept || path.length === 0) return [];
      const name = normalize(concept.name);
      const description = normalize(concept.description);
      if (!tokens.every((token) => name.includes(token) || description.includes(token))) return [];
      const rank = name === needle ? 0 : name.startsWith(needle) ? 1 : name.includes(needle) ? 2 : tokens.every((token) => name.includes(token)) ? 3 : 4;
      const context = [data.root, ...path.slice(0, -1).map((step) => step.id)]
        .map((ancestorId) => data.concepts[ancestorId]?.name).filter(Boolean).join(' › ');
      return [{ id: conceptId, concept, rank, context }];
    }).sort((a, b) => a.rank - b.rank || a.concept.name.localeCompare(b.concept.name, 'ko') || a.id.localeCompare(b.id));
  }, [data, paths, needle]);

  return (
    <section className="td-finder" aria-labelledby={`${id}-title`}>
      <h2 id={`${id}-title`}>개념 찾기</h2>
      <label htmlFor={`${id}-input`}>이 분야의 개념 이름이나 설명 검색</label>
      <div className="td-finder-input-row">
        <input
          ref={input}
          id={`${id}-input`}
          type="search"
          value={query}
          aria-describedby={`${id}-status`}
          placeholder="궁금한 개념을 입력하세요"
          onChange={(event) => { setQuery(event.target.value); setLimit(PAGE_SIZE); }}
        />
        {query && <button type="button" onClick={() => { setQuery(''); setLimit(PAGE_SIZE); input.current?.focus(); }}>검색어 지우기</button>}
      </div>
      <p id={`${id}-status`} className="td-finder-status" role="status">
        {!needle ? `이 분야에서 개념 ${availableCount}개를 검색할 수 있습니다.` : results.length === 0 ? '검색 결과가 없습니다. 다른 검색어를 입력해 주세요.' : `검색 결과 ${results.length}개 중 ${Math.min(limit, results.length)}개 표시`}
      </p>
      {results.length > 0 && (
        <>
          <ul className="td-finder-results" aria-label="개념 검색 결과">
            {results.slice(0, limit).map((result) => (
              <li key={result.id}>
                <button type="button" className="td-finder-result" onClick={() => onSelect(result.id)}>
                  <strong>{result.concept.name}</strong>
                  <span className="td-finder-context">{result.context}</span>
                  <span className="td-finder-description">{result.concept.description}</span>
                </button>
              </li>
            ))}
          </ul>
          {limit < results.length && <button type="button" className="td-finder-more" onClick={() => setLimit((current) => current + PAGE_SIZE)}>검색 결과 더 보기</button>}
        </>
      )}
    </section>
  );
}
