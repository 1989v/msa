import AppInstallMenu from '../../components/shell/AppInstallMenu';
import { useEffect, useMemo, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  fetchDealSearch,
  fetchDealSections,
  type DealOffer,
  type DealSection,
} from '../../api/dealApi';
import Footer from '../../components/Footer';
import ThemeToggle from '../../components/ThemeToggle';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import { DEAL_AFFILIATE_NOTE, DEAL_CONDITIONS_NOTE, dealOfferKind, dealHubMeta } from '../../seo/copy.mjs';
import { useSeo } from '../../seo/useSeo';
import './DealPage.css';
import AdSlot from '../../components/ads/AdSlot';

// ADR-0069 혜택 링크 허브 — deal.<domain> 이 정규 주소 (place/game 과 같은 host 인식 루트 라우팅).
//
// 카드의 링크는 반드시 `/go/{slug}` 를 거친다. 원본 URL 을 화면에 걸면 클릭 계측이 비고
// 링크를 교체해도 이미 공유된 주소가 옛 대상으로 계속 나간다.

const ALL = '__all__';

// 글자마다 요청을 보내면 9건짜리 카탈로그를 훑는 데 타자 수만큼의 왕복이 든다.
const SEARCH_DEBOUNCE_MS = 250;
// 서버도 같은 길이에서 자른다 (DealQueryService.MAX_QUERY_LENGTH) — 여기서 먼저 막아
// 잘릴 것이 뻔한 글자가 왕복하지 않게 한다.
const SEARCH_MAX_LENGTH = 60;

/** 입력이 멎은 뒤의 값만 내보낸다. */
function useDebounced<T>(value: T, delayMs: number): T {
  const [settled, setSettled] = useState(value);
  useEffect(() => {
    const timer = setTimeout(() => setSettled(value), delayMs);
    return () => clearTimeout(timer);
  }, [value, delayMs]);
  return settled;
}

function expiryInfo(validUntil: string | null, now: number) {
  if (validUntil === null) return { label: '종료일 미정', expired: false, urgent: false, time: Infinity };
  const time = new Date(validUntil).getTime();
  if (!Number.isFinite(time)) {
    return { label: '종료일 정보 없음', expired: false, urgent: false, time: Infinity };
  }
  if (time <= now) return { label: '종료', expired: true, urgent: false, time };
  const days = Math.ceil((time - now) / 86_400_000);
  return {
    label: days <= 7 ? `${days}일 남음` : `~ ${new Date(time).toLocaleDateString('ko-KR', { month: 'long', day: 'numeric' })}`,
    expired: false,
    urgent: days <= 7,
    time,
  };
}

function OfferCard({ offer, now, selected, full, onCompare }: {
  offer: DealOffer;
  now: number;
  selected: boolean;
  full: boolean;
  onCompare: (offer: DealOffer) => void;
}) {
  const expiry = expiryInfo(offer.validUntil, now);
  const content = <>
    <span className="deal-card__merchant kh-caps">{offer.merchant} · {dealOfferKind(offer)}</span>
    <p className="deal-card__benefit">{offer.benefit}</p>
    <h3 className="deal-card__title">{offer.title}</h3>
    {offer.summary && <p className="deal-card__summary">{offer.summary}</p>}
    <div className="deal-card__foot">
      <span className={`deal-card__expiry${expiry.urgent ? ' is-urgent' : ''}`}>
        {expiry.label}
      </span>
      {offer.disclosureRequired && <span className="deal-card__affiliate">{DEAL_AFFILIATE_NOTE}</span>}
    </div>
  </>;

  return (
    <article className={`deal-card kh-card${expiry.expired ? ' is-expired' : ''}${selected ? ' is-selected' : ''}`}>
      {expiry.expired ? <div className="deal-card__content">{content}</div> : (
        <a
          className="deal-card__content"
          href={`/go/${offer.slug}`}
          target="_blank"
          rel={offer.disclosureRequired ? 'sponsored nofollow noopener' : 'nofollow noopener'}
        >{content}</a>
      )}
      <button
        type="button"
        className="deal-compare-button kh-button-ghost"
        aria-label={`${offer.title} 비교`}
        aria-pressed={selected}
        aria-describedby="deal-compare-hint"
        disabled={full && !selected}
        onClick={() => onCompare(offer)}
      >{selected ? '비교 선택됨' : '비교'}</button>
    </article>
  );
}

export default function DealPage() {
  useHeritageSurface();
  useSeo(dealHubMeta());

  const [active, setActive] = useState<string>(ALL);
  const [draft, setDraft] = useState('');
  const [sort, setSort] = useState('default');
  const [compared, setCompared] = useState<(DealOffer & { observedAt: number })[]>([]);
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const refresh = () => setNow(Date.now());
    const timer = window.setInterval(refresh, 30_000);
    window.addEventListener('focus', refresh);
    return () => {
      window.clearInterval(timer);
      window.removeEventListener('focus', refresh);
    };
  }, []);
  const searchText = draft.trim();
  const query = useDebounced(searchText, SEARCH_DEBOUNCE_MS);
  const searching = searchText.length > 0;
  const pendingSearch = searching && searchText !== query;

  const { data, isLoading, isError, isFetching, refetch, dataUpdatedAt } = useQuery({
    queryKey: ['deal', 'sections'],
    queryFn: fetchDealSections,
    staleTime: 5 * 60 * 1000,
  });

  const {
    data: hits,
    isFetching: hitsLoading,
    isError: hitsError,
    refetch: retrySearch,
    dataUpdatedAt: searchUpdatedAt,
  } = useQuery({
    queryKey: ['deal', 'search', query],
    queryFn: () => fetchDealSearch(query),
    enabled: searching && !pendingSearch,
    staleTime: 60 * 1000,
  });

  const sections: DealSection[] = useMemo(
    () => (data ?? []).filter((s) => s.offers.length > 0), [data],
  );
  const effectiveActive = sections.some((section) => section.category.code === active) ? active : ALL;
  // A selected offer retains the newest response observed, even after its search leaves the cache key.
  const comparisonSources = useMemo(() => [
    { sections: data ?? [], updatedAt: dataUpdatedAt },
    { sections: pendingSearch ? [] : hits ?? [], updatedAt: searchUpdatedAt },
  ].sort((left, right) => right.updatedAt - left.updatedAt),
  [data, dataUpdatedAt, hits, searchUpdatedAt, pendingSearch]);
  const comparisonItems = useMemo(() => compared.map((selected) => {
    for (const source of comparisonSources) {
      if (source.updatedAt <= selected.observedAt) continue;
      const current = source.sections.flatMap((section) => section.offers)
        .find((offer) => offer.slug === selected.slug);
      if (current) return { ...current, observedAt: source.updatedAt };
    }
    return selected;
  }), [compared, comparisonSources]);
  // Persist only strictly newer observations before committing this render. On the
  // retry their timestamps equal observedAt, so this adjustment always terminates.
  if (comparisonItems.some((item, index) => item !== compared[index])) {
    setCompared(comparisonItems);
  }
  const results: DealSection[] = pendingSearch ? [] : (hits ?? []);
  const visible = searching
    ? results
    : effectiveActive === ALL ? sections : sections.filter((s) => s.category.code === effectiveActive);
  const shown = visible.map((section) => ({
    ...section,
    offers: sort === 'expiry' ? [...section.offers].sort((a, b) => {
      const left = expiryInfo(a.validUntil, now);
      const right = expiryInfo(b.validUntil, now);
      if (left.expired !== right.expired) return left.expired ? 1 : -1;
      if (left.time === right.time) return 0;
      return left.time - right.time;
    }) : section.offers,
  }));
  const total = sections.reduce((sum, s) => sum + s.offers.length, 0);
  const hitCount = results.reduce((sum, s) => sum + s.offers.length, 0);
  const searchBusy = pendingSearch || hitsLoading;
  const hasList = data !== undefined;
  const hasHits = hits !== undefined;
  const toggleCompare = (offer: DealOffer) => setCompared((current) =>
    current.some((item) => item.slug === offer.slug)
      ? current.filter((item) => item.slug !== offer.slug)
      : current.length < 3 ? [...current, {
        ...offer,
        observedAt: comparisonSources.find((source) => source.sections.some((section) =>
          section.offers.some((item) => item === offer)))?.updatedAt ?? 0,
      }] : current,
  );

  return (
    <div className="deal-page">
      <header className="deal-header">
        <div className="deal-header__bar">
          <a className="deal-header__brand kh-display" href="https://1989v.com">
            1989v
          </a>
          <AppInstallMenu /><ThemeToggle />
        </div>
        <h1 className="deal-header__title kh-display">
          <span className="kh-display-accent">혜택</span> 링크
        </h1>
        <p className="deal-header__subtitle">
          여행 · 커머스 · 구독 · 교육 · 생활 혜택을 분류별로 모았습니다.
        </p>
      </header>
      <p className="deal-header__subtitle">{DEAL_CONDITIONS_NOTE}</p>

      <div className="deal-search">
        <label className="deal-search__label" htmlFor="deal-search-input">
          혜택 검색
        </label>
        <input
          id="deal-search-input"
          className="kh-field"
          type="search"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          placeholder="이름, 제공처, 혜택 내용으로 검색"
          autoComplete="off"
          maxLength={SEARCH_MAX_LENGTH}
        />
        {draft && <button type="button" className="kh-button-ghost deal-clear" onClick={() => {
          setDraft('');
          document.getElementById('deal-search-input')?.focus();
        }}>검색어 지우기</button>}
        {searching && <p className="deal-search__count" role="status">
          {searchBusy ? '검색 중…' : hitsError ? '검색에 실패했습니다.' : `${hitCount}건`}
        </p>}
      </div>

      {/* 검색 중에는 분류 칩을 숨긴다 — 결과가 이미 분류별로 묶여 있어 필터가 이중이 된다 */}
      {!searching && sections.length > 0 && (
        <nav className="deal-filters" aria-label="카테고리">
          <button
            type="button"
            className={`deal-chip kh-button-ghost${effectiveActive === ALL ? ' is-active' : ''}`}
            aria-pressed={effectiveActive === ALL}
            onClick={() => setActive(ALL)}
          >
            전체 <span className="deal-chip__count kh-mono">{total}</span>
          </button>
          {sections.map((s) => (
            <button
              key={s.category.code}
              type="button"
              className={`deal-chip kh-button-ghost${effectiveActive === s.category.code ? ' is-active' : ''}`}
              aria-pressed={effectiveActive === s.category.code}
              onClick={() => setActive(s.category.code)}
            >
              {s.category.label} <span className="deal-chip__count kh-mono">{s.offers.length}</span>
            </button>
          ))}
        </nav>
      )}

      <div className="deal-toolbar">
        <p id="deal-compare-hint">혜택을 최대 3개 골라 비교하세요. ({compared.length}/3)</p>
        <label className="deal-sort">정렬
          <select className="kh-field" value={sort} onChange={(event) => setSort(event.target.value)}>
            <option value="default">기본순</option>
            <option value="expiry">마감 임박순</option>
          </select>
        </label>
      </div>

      {compared.length > 0 && <section className="deal-comparison kh-card" aria-labelledby="deal-comparison-title">
        <div className="deal-comparison__head">
          <h2 id="deal-comparison-title">혜택 비교</h2>
          <button className="kh-button-ghost" type="button" onClick={() => setCompared([])}>비교 비우기</button>
        </div>
        <div className="deal-comparison__grid">
          {comparisonItems.map((offer) => <article key={offer.slug} className="deal-comparison__item">
            <p className="deal-card__merchant">{offer.merchant}</p>
            <h3>{offer.title}</h3>
            <dl>
              <div><dt>혜택</dt><dd className="deal-card__benefit">{offer.benefit}</dd></div>
              <div><dt>상세 조건</dt><dd>{offer.summary || '상세 조건은 제공처에서 확인하세요.'}</dd></div>
              <div><dt>종료일</dt><dd>{expiryInfo(offer.validUntil, now).label}</dd></div>
            </dl>
            <button type="button" className="kh-button-ghost" aria-label={`${offer.title} 비교 제외`}
              onClick={() => toggleCompare(offer)}>비교 제외</button>
          </article>)}
        </div>
      </section>}

      <main className="deal-main" aria-busy={searching ? searchBusy : isLoading}>
        {!searching && isLoading && <p className="deal-state" role="status">불러오는 중…</p>}
        {!searching && isError && <div className="deal-state kh-status-error" role="alert">
          <p>{hasList ? '최신 혜택을 불러오지 못했습니다. 이전에 불러온 정보를 표시합니다.' : '혜택을 불러오지 못했습니다.'}</p>
          <button type="button" className="kh-button-ghost" disabled={isFetching} onClick={() => void refetch()}>다시 시도</button>
        </div>}
        {!searching && !isLoading && !isError && sections.length === 0 && (
          <p className="deal-state">아직 등록된 혜택이 없습니다.</p>
        )}
        {searching && searchBusy && <p className="deal-state" role="status">검색 중…</p>}
        {searching && !pendingSearch && hitsError && <div className="deal-state kh-status-error" role="alert">
          <p>{hasHits ? '검색 결과를 갱신하지 못했습니다. 이전에 불러온 정보를 표시합니다.' : '검색에 실패했습니다.'}</p>
          <button type="button" className="kh-button-ghost" disabled={hitsLoading} onClick={() => void retrySearch()}>다시 시도</button>
        </div>}
        {searching && !hitsError && !searchBusy && hitCount === 0 && (
          <p className="deal-state">‘{query}’ 검색 결과가 없습니다.</p>
        )}

        {shown.map((section) => (
          <section key={section.category.code} className="deal-section">
            <div className="kh-section-head">
              <h2>{section.category.label}</h2>
              {section.category.tagline && (
                <span className="kh-section-label">{section.category.tagline}</span>
              )}
            </div>
            <div className="deal-grid">
              {section.offers.map((offer) => (
                <OfferCard key={offer.slug} offer={offer} now={now}
                  selected={compared.some((item) => item.slug === offer.slug)}
                  full={compared.length >= 3} onCompare={toggleCompare} />
              ))}
            </div>
          </section>
        ))}
      </main>

      {/* 목록 바깥에 둔다 — 제휴 고지가 붙은 카드 사이에 끼면 어느 쪽이 광고인지 흐려진다.
          자체 광고는 싣지 않는다 — 제휴 고지 곁에서 광고와 제휴가 흐려지는 것은 자체 광고도 같다 (ADR-0098) */}
      <AdSlot placement="deal-hub-end" selfAds={false} shape="horizontal" minHeight={90} />

      {/* 조건 변동 고지는 공통 푸터의 슬롯으로 — 공정위 고지는 해당 카드 안에 있다 (ADR-0069). */}
      <Footer>
        <p>
          혜택 내용과 조건은 예고 없이 바뀔 수 있습니다. 이용 전에 제공처 페이지에서 최신 조건을
          확인하세요.
        </p>
      </Footer>
    </div>
  );
}
