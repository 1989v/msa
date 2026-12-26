import { useRef, useState } from 'react';
import RankWebNav from './RankWebNav';
import { useCafeDesktop } from './useCafeDesktop';
import AppInstallMenu from '../../components/shell/AppInstallMenu';
import { Link, useLocation, useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { fetchRankingBoard, type RankingEntry } from '../../api/rankingApi';
import Footer from '../../components/Footer';
import ThemeToggle from '../../components/ThemeToggle';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import { RANK_GAS_SOURCE, rankBoardMeta } from '../../seo/copy.mjs';
import { useSeo } from '../../seo/useSeo';
import {
  capturedLabel,
  formatPrice,
  googleMapsDirectionsUrl,
  movementLabel,
  movementTone,
  payloadNumber,
} from './rankView';
import './RankPage.css';
import './RankBoardPage.css';

// ADR-0081 — 리더보드 상세. 순위·가격·등락이 한 줄에 다 보여야 한다.
//
// 길안내는 구글맵으로 넘긴다. 경로를 우리가 계산하려면 요청마다 유료 API 를 불러야 하고,
// 출발지가 전국에 흩어지면 캐시도 듣지 않는다. Maps URLs 는 조립 링크라 키·쿼터가 없다.

function payloadText(entry: RankingEntry, key: string): string | null {
  const value = entry.payload[key];
  return typeof value === 'string' && value.trim() ? value : null;
}

function EntryRow({ entry, unit }: { entry: RankingEntry; unit: string }) {
  const brand = payloadText(entry, 'brandName') ?? payloadText(entry, 'brandCode');
  const address = payloadText(entry, 'roadAddress');
  const isSelf = entry.payload.isSelf === true;

  return (
    <li className="rank-row kh-card" value={entry.rank}>
      <span className="rank-row__rank kh-mono">{entry.rank}<span className="rank-detail__sr-only">위</span></span>
      <span className={`rank-row__move kh-mono ${movementTone(entry.movement)}`}>
        {movementLabel(entry.movement)}
      </span>
      <span className="rank-row__body">
        <span className="rank-row__name">{entry.subjectName}</span>
        {address && <span className="rank-row__addr">{address}</span>}
        <span className="rank-row__tags">
          {brand && <span className="rank-tag kh-caps">{brand}</span>}
          {isSelf && <span className="rank-tag kh-caps is-self">셀프</span>}
        </span>
      </span>
      <span className="rank-row__score kh-mono">
        {formatPrice(entry.score)}
        <em>{unit}</em>
      </span>
      <a
        className="rank-row__nav kh-button-ghost"
        href={googleMapsDirectionsUrl({
          name: entry.subjectName,
          latitude: payloadNumber(entry.payload, 'latitude'),
          longitude: payloadNumber(entry.payload, 'longitude'),
          roadAddress: address,
        })}
        target="_blank"
        rel="noopener noreferrer"
        aria-label={`${entry.subjectName} 길찾기 (새 탭)`}
      >
        길찾기
      </a>
    </li>
  );
}

export default function RankBoardPage() {
  useHeritageSurface();
  const desktop = useCafeDesktop();
  const { slug = '' } = useParams();
  const location = useLocation();
  const rankScope: unknown = location.state?.rankScope;
  const backTo = typeof rankScope === 'string' && rankScope.trim()
    ? `/?${new URLSearchParams({ scope: rankScope })}` : '/';
  const [search, setSearch] = useState({ slug, value: '' });
  const searchText = search.slug === slug ? search.value : '';
  const inputRef = useRef<HTMLInputElement>(null);
  const clearSearch = () => {
    setSearch({ slug, value: '' });
    inputRef.current?.focus();
  };

  const { data, isLoading, isError, isFetching, refetch } = useQuery({
    queryKey: ['ranking', 'board', slug],
    queryFn: () => fetchRankingBoard(slug),
    enabled: slug.length > 0,
    staleTime: 5 * 60 * 1000,
  });

  useSeo(data ? rankBoardMeta(data) : { title: '랭킹', description: '' });
  const query = searchText.trim().toLocaleLowerCase();
  const entries = data?.entries.filter(entry => !query ||
    [entry.subjectName, payloadText(entry, 'roadAddress') ?? '']
      .some(value => value.toLocaleLowerCase().includes(query))) ?? [];
  const captured = capturedLabel(data?.capturedAt ?? null);

  return (
    <>
    {desktop && <RankWebNav />}
    <div className="rank-page rank-detail">
      <header className="rank-header">
        {!desktop && <div className="rank-header__bar">
          <Link className="rank-header__brand kh-display" to={backTo}>
            ← 랭킹
          </Link>
          <AppInstallMenu /><ThemeToggle />
        </div>}
        {desktop && <Link className="rank-detail__back" to={backTo}>← 랭킹 목록</Link>}
        <h1 className="rank-header__title kh-display">{data?.title ?? '랭킹'}</h1>
        {data?.subtitle && <p className="rank-header__subtitle">{data.subtitle}</p>}
        {captured && <span className="rank-captured kh-mono">{captured}</span>}
      </header>

      <main className="rank-main" aria-busy={isFetching}>
        {isLoading && <p className="rank-state" role="status">랭킹을 불러오는 중…</p>}
        {isError && <div className="rank-detail__error">
          <p className="rank-state kh-status-error" role="alert">랭킹을 불러오지 못했습니다.</p>
          <button type="button" className="kh-button-ghost" disabled={isFetching} onClick={() => void refetch()}>
            {isFetching ? '다시 불러오는 중…' : '다시 불러오기'}
          </button>
        </div>}
        {data && data.entries.length === 0 && (
          <p className="rank-state">아직 집계된 순위가 없습니다.</p>
        )}

        {data && data.entries.length > 0 && (
          <>
          <section className="rank-detail__search" aria-label="랭킹 안에서 검색">
            <label htmlFor="rank-entry-search">이름·주소 검색</label>
            <div className="rank-detail__search-controls">
              <input id="rank-entry-search" type="search" ref={inputRef} value={searchText}
                onChange={event => setSearch({ slug, value: event.target.value })}
                onKeyDown={event => { if (event.key === 'Escape' && !event.nativeEvent.isComposing) { event.preventDefault(); clearSearch(); } }}
                aria-describedby="rank-entry-help rank-entry-count" placeholder="이름이나 도로명 주소" />
              {searchText && <button type="button" className="kh-button-ghost" onClick={clearSearch}>검색 지우기</button>}
            </div>
            <p id="rank-entry-help">검색해도 원래 순위와 정렬을 유지합니다.</p>
            <p id="rank-entry-count" role="status">전체 {data.entries.length.toLocaleString()}곳 중 {entries.length.toLocaleString()}곳</p>
          </section>
          {entries.length === 0 && <p className="rank-state">검색 결과가 없습니다. 다른 이름이나 주소로 검색해 주세요.</p>}
          <ol className="rank-list" aria-label="랭킹 결과">
            {entries.map((entry) => (
              <EntryRow key={entry.subjectKey} entry={entry} unit={data.unit} />
            ))}
          </ol>
          </>
        )}
      </main>

      <Footer>
        <p>{data?.sourceLabel ? `출처: ${data.sourceLabel}` : RANK_GAS_SOURCE}</p>
      </Footer>
    </div>
    </>
  );
}
