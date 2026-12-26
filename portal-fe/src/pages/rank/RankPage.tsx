import RankWebNav from './RankWebNav';
import { useCafeDesktop } from './useCafeDesktop';
import AppInstallMenu from '../../components/shell/AppInstallMenu';
import { useMemo, useRef } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { fetchCafeBrands, fetchGasAreas, fetchRankingBoards } from '../../api/rankingApi';
import Footer from '../../components/Footer';
import ThemeToggle from '../../components/ThemeToggle';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import { RANK_COVERAGE_NOTE, RANK_GAS_SOURCE, rankHubMeta } from '../../seo/copy.mjs';
import { useSeo } from '../../seo/useSeo';
import { cafeDrinkImages } from './cafeDrinkImages';
import { capturedLabel, formatPrice } from './rankView';
import './RankPage.css';

// ADR-0081 랭킹 리더보드 — rank.<domain> 이 정규 주소 (place/deal/blog 과 같은 host 인식 루트 라우팅).
//
// 지역 목록은 **보드가 있는 곳만** 온다. 고를 수 있는 것과 데이터가 있는 것이 어긋나면
// 고르자마자 빈 화면이 되고, 그건 서비스가 고장난 것처럼 보인다.

export default function RankPage() {
  useHeritageSurface();
  const desktop = useCafeDesktop();
  useSeo(rankHubMeta());

  const [searchParams, setSearchParams] = useSearchParams();
  const requestedScope = searchParams.get('scope') ?? '';
  const regionSelect = useRef<HTMLSelectElement>(null);

  const areas = useQuery({
    queryKey: ['ranking', 'gas', 'areas'],
    queryFn: fetchGasAreas,
    staleTime: 30 * 60 * 1000,
  });

  const scope = areas.data?.some((area) => area.code === requestedScope) ? requestedScope : '';
  const scopeReady = !requestedScope || areas.isSuccess;
  const invalidScope = !!requestedScope && areas.isSuccess && !scope;
  function setScope(value: string) {
    setSearchParams((previous) => {
      const next = new URLSearchParams(previous);
      if (value) next.set('scope', value);
      else next.delete('scope');
      return next;
    });
  }

  const boards = useQuery({
    queryKey: ['ranking', 'boards', scope],
    enabled: scopeReady,
    queryFn: () => fetchRankingBoards(scope || undefined),
    staleTime: 5 * 60 * 1000,
  });

  const cafeBrands = useQuery({ queryKey: ['cafe', 'brands'], queryFn: fetchCafeBrands, staleTime: 5 * 60 * 1000 });

  const shown = useMemo(() => scopeReady ? boards.data ?? [] : [], [boards.data, scopeReady]);
  const captured = capturedLabel(shown.find((b) => b.capturedAt)?.capturedAt ?? null);
  const resultsFetching = scopeReady ? boards.isFetching : areas.isFetching;
  const resultsLoading = scopeReady ? boards.isLoading : areas.isFetching;

  return (
    <>
    {desktop && <RankWebNav />}
    <div className="rank-page rank-hub">
      <header className="rank-header">
        {!desktop && <div className="rank-header__bar">
          <a className="rank-header__brand kh-display" href="https://1989v.com">
            1989v
          </a>
          <AppInstallMenu /><ThemeToggle />
        </div>}
        <h1 className="rank-header__title kh-display">
          <span className="kh-display-accent">랭킹</span> 리더보드
        </h1>
        <p className="rank-header__subtitle">
          오늘 진행 중인 행사를 찾고, 프롬프트 동료 리뷰와 카페 성분, 지역별 주유소를 비교합니다.
        </p>
      </header>

      <main className="rank-main">
        <section aria-labelledby="rank-services-title">
          <h2 id="rank-services-title" className="rank-hub__heading">다른 서비스 둘러보기</h2>
        <div className="rank-grid">
          <Link className="rank-card kh-card" to="/events">
            <span className="rank-card__scope">오늘의 행사</span>
            <h2 className="rank-card__title">오늘 뭐하지?</h2>
            <p className="rank-card__desc">지역별로 오늘 진행 중인 축제·공연·전시를 찾아보세요.</p>
          </Link>
          <Link className="rank-card kh-card" to="/prompts">
            <span className="rank-card__scope">업무 도구</span>
            <h2 className="rank-card__title">분야별 프롬프트 동료 리뷰</h2>
            <p className="rank-card__desc">분야·업무별 예시로 시작하고, 직접 쓰던 프롬프트와 동료 리뷰를 나눠요.</p>
          </Link>
          <Link className="rank-card rank-card--cafe kh-card" to="/cafe">
            <img className="rank-card__art" src={cafeDrinkImages['cafe-latte']} alt="" width={96} height={96} decoding="async" />
            <span className="rank-card__scope kh-caps">{cafeBrands.data?.length ? `카페 ${cafeBrands.data.length}곳` : '카페'}</span>
            <h2 className="rank-card__title">카페 성분 비교</h2>
            <p className="rank-card__desc">음료별 카페인·당류·칼로리</p>
          </Link>
        </div>
        </section>
        <section className="rank-hub__gas" aria-labelledby="rank-gas-title">
          <h2 id="rank-gas-title" className="rank-hub__heading">지역별 주유소 랭킹</h2>
          <p className="rank-state">지역을 고르고 주유소 가격을 비교해 보세요.</p>
          {(areas.data?.length ?? 0) > 0 && <div className="rank-toolbar">
            <label className="rank-field">
              <span className="kh-section-label">지역</span>
              <select ref={regionSelect} className="rank-select" value={scope}
                onChange={(event) => setScope(event.target.value)} aria-controls="rank-gas-results">
                <option value="">전체</option>
                {(areas.data ?? []).map((area) => <option key={area.code} value={area.code}>{area.name}</option>)}
              </select>
            </label>
            {scope && <button type="button" className="kh-button" onClick={() => {
              setScope('');
              regionSelect.current?.focus();
            }}>전체 지역 보기</button>}
            {captured && <span className="rank-captured kh-mono">{captured}</span>}
          </div>}
          {areas.isError && <div role="alert">
            <p className="rank-state">지역 목록을 불러오지 못했습니다.</p>
            <button className="kh-button" onClick={() => void areas.refetch()} disabled={areas.isFetching}>지역 다시 불러오기</button>
          </div>}
          {invalidScope && <p className="rank-state" role="status">선택한 지역을 찾을 수 없어 전체 지역을 보여 드립니다.</p>}
          <div id="rank-gas-results" aria-busy={resultsFetching}>
          {resultsLoading && <p className="rank-state" role="status">주유소 랭킹을 불러오는 중…</p>}
          {scopeReady && boards.isError && <div role="alert">
            <p className="rank-state kh-status-error">주유소 랭킹을 불러오지 못했습니다.</p>
            <button className="kh-button" onClick={() => void boards.refetch()} disabled={boards.isFetching}>다시 불러오기</button>
          </div>}
          {scopeReady && boards.isSuccess && <p className="rank-hub__summary" role="status">
            {scope ? areas.data?.find((area) => area.code === scope)?.name : '전체 지역'} · 랭킹 {shown.length}개
          </p>}
          {scopeReady && boards.isSuccess && shown.length === 0 && <p className="rank-state">
            {scope ? '이 지역에 집계된 주유소 랭킹이 없습니다. 다른 지역을 선택해 주세요.' : '아직 집계된 주유소 랭킹이 없습니다.'}
          </p>}
          <div className="rank-grid">
          {shown.map((board) => (
            <Link key={board.slug} className="rank-card kh-card" to={`/boards/${board.slug}`} state={{ rankScope: scope }}>
              <span className="rank-card__scope kh-caps">{board.scopeName}</span>
              <h3 className="rank-card__title">{board.title}</h3>
              {board.topName && (
                <p className="rank-card__top">
                  <span className="rank-card__medal kh-mono">1</span>
                  <span className="rank-card__topname">{board.topName}</span>
                  <span className="rank-card__price kh-mono">
                    {formatPrice(board.topScore)}
                    <em>{board.unit}</em>
                  </span>
                </p>
              )}
              <span className="rank-card__count kh-mono">{board.entryCount}곳</span>
            </Link>
          ))}
        </div>
          </div>
        </section>
      </main>

      {/* 주유소 범위·출처 안내는 주유소 보드가 있을 때만 — 없는데 보이면 화면에 없는 데이터를 설명한다 */}
      <Footer>
        {shown.length > 0 && <>
          <p>{RANK_COVERAGE_NOTE}</p>
          <p>{RANK_GAS_SOURCE}</p>
        </>}
      </Footer>
    </div>
    </>
  );
}
