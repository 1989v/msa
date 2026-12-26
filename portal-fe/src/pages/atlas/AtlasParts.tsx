import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { suggestConcepts } from '../../api/searchApi';
import AtlasSearchField from './AtlasSearchField';
import type { ConceptKind, SuggestItem } from '../../types/graph';

/** 노드 유형 글리프 — 모양으로 가른다(색만으로 가르지 않는다). 모양은 CSS 가 그린다 */
export function KindGlyph({ kind, className = '' }: { kind?: ConceptKind | null; className?: string }) {
  const k = (kind ?? 'TERM').toLowerCase();
  return <span className={`atlas-glyph atlas-glyph--${k} ${className}`} aria-hidden="true" />;
}

/** k-heritage 섹션 머리 — `01_` 순번이 제목 앞, 아래로 전폭 괘선 */
export function SectionHead({ index, title, meta }: { index: number; title: string; meta?: string }) {
  return (
    <div className="atlas-section-head">
      <span className="kh-mono atlas-section-head__index">{String(index).padStart(2, '0')}_</span>
      <h2>{title}</h2>
      {meta && <span className="kh-mono atlas-section-head__meta">{meta}</span>}
    </div>
  );
}

/** 개념으로 바로 가기 — 통합 검색의 concept 묶음(BM25 상위) */
export function ConceptSearch({ compact = false }: { compact?: boolean }) {
  const [query, setQuery] = useState('');
  const [result, setResult] = useState<{ query: string; suggestions: SuggestItem[]; failed: boolean }>({ query: '', suggestions: [], failed: false });
  useEffect(() => {
    if (!query.trim()) return;
    let cancelled = false;
    const timer = setTimeout(() => {
      suggestConcepts(query.trim())
        .then((suggestions) => {
          if (!cancelled) setResult({ query, suggestions, failed: false });
        })
        .catch(() => {
          if (!cancelled) setResult({ query, suggestions: [], failed: true });
        });
    }, 200);
    return () => { cancelled = true; clearTimeout(timer); };
  }, [query]);
  const loading = !!query.trim() && result.query !== query;
  const suggestions = !loading && result.query === query ? result.suggestions : [];
  const navigate = useNavigate();
  return (
    <AtlasSearchField
      className={`atlas-search ${compact ? 'atlas-search--compact' : ''}`}
      query={query}
      onQuery={(value) => {
        setQuery(value);
        setResult({ query: '', suggestions: [], failed: false });
      }}
      label="개념 찾기"
      placeholder={compact ? '개념으로 바로 가기' : '개념으로 바로 가기 — HNSW, 멱등성…'}
      busy={loading}
      onPick={(id) => navigate(`/tech/c/${encodeURIComponent(id)}`)}
      message={loading ? '개념을 찾는 중입니다…' : result.failed ? '검색 결과를 불러오지 못했습니다. 검색어를 다시 입력해 주세요.' : suggestions.length === 0 ? '일치하는 개념이 없습니다.' : `검색 결과 ${suggestions.length}개`}
      options={suggestions.map((suggestion) => ({
        id: suggestion.conceptId,
        content: <><span>{suggestion.name}</span><span className="kh-mono">{suggestion.conceptId}</span></>,
      }))}
      prefix={
        <svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.6" aria-hidden="true">
          <circle cx="9" cy="9" r="5.5" />
          <path d="m13.2 13.2 3.8 3.8" />
        </svg>
      }
    />
  );
}
