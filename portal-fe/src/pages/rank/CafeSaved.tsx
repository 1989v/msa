import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowLeft, Heart } from "lucide-react";
import { useQueries, useQueryClient } from "@tanstack/react-query";
import { fetchCafeDrink, type CafeDrink } from "../../api/rankingApi";
import { useCafeFavorites } from "./cafeFavorites";
import CafeCompactRows from "./CafeCompactRows";

import "./CafeSavedSearch.css";

const pageSize = 12;
const searchBatchSize = 6;
export default function CafeSaved() {
  const { saved, toggle } = useCafeFavorites();
  const client = useQueryClient();
  const [search, setSearch] = useState("");
  const term = search.trim().toLocaleLowerCase();
  const searching = term.length > 0;
  const [requestedPage, setPage] = useState(0);
  // Browsing observes only one page. Searching observes all keys, but the
  // effect below fills their shared cache six requests at a time.
  const browsePages = Math.max(1, Math.ceil(saved.length / pageSize));
  const browsePage = Math.min(requestedPage, browsePages - 1);
  const lookupKeys = searching ? saved : saved.slice(browsePage * pageSize, (browsePage + 1) * pageSize);
  const results = useQueries({
    queries: lookupKeys.map((drinkKey) => ({
      queryKey: ["cafe", "drink", drinkKey],
      queryFn: ({ signal }: { signal: AbortSignal }) => fetchCafeDrink(drinkKey, signal),
      enabled: !searching,
      retry: false,
      staleTime: 60000,
    })),
  });
  useEffect(() => {
    if (!searching) return;
    let stopped = false;
    async function loadSaved() {
      for (let offset = 0; offset < saved.length && !stopped; offset += searchBatchSize) {
        await Promise.allSettled(saved.slice(offset, offset + searchBatchSize).map(drinkKey =>
          client.fetchQuery({
            queryKey: ["cafe", "drink", drinkKey],
            queryFn: ({ signal }) => fetchCafeDrink(drinkKey, signal),
            retry: false,
            staleTime: 60000,
          }),
        ));
      }
    }
    void loadSaved();
    return () => { stopped = true; };
  }, [client, saved, searching]);
  const loaded = results.flatMap(result => result.data ? [result.data] : []);
  const matching = searching ? loaded.filter(drink =>
    [drink.menuName, drink.drinkName, drink.brandName].some(name => name?.toLocaleLowerCase().includes(term)),
  ) : loaded;
  const pages = searching ? Math.max(1, Math.ceil(matching.length / pageSize)) : browsePages;
  const page = Math.min(requestedPage, pages - 1);
  const pending = results.some(result => result.isPending || result.isFetching);
  const hasErrors = results.some(result => result.isError);
  // Wait for the full search before clamping: later batches can add pages.
  if (requestedPage !== page && (!searching || !pending)) setPage(page);
  const drinks = searching ? matching.slice(page * pageSize, (page + 1) * pageSize) : matching;
  return (
    <section className="cafe-saved" aria-label="찜한 음료">
      <header className="cafe-toolbar">
        <Link className="cafe-icon-button" to="/cafe" aria-label="카페 홈으로">
          <ArrowLeft size={22} />
        </Link>
        <h1>찜한 음료</h1>
      </header>
      <p className="cafe-note">
        찜은 이 기기에만 저장됩니다. 저장소를 사용할 수 없으면 현재 세션 동안
        유지됩니다. 페이지를 이동하며 비교 담기를 눌러 최대 4개를 함께 비교할 수 있습니다.
      </p>
      {saved.length > 0 && (
        <div className="cafe-saved-search">
          <label htmlFor="cafe-saved-search">찜한 음료 검색</label>
          <div className="cafe-saved-search-controls">
            <input id="cafe-saved-search" type="search" value={search}
              placeholder="음료명 또는 브랜드명"
              onChange={event => { setSearch(event.target.value); setPage(0); }} />
            {search && <button type="button" onClick={() => { setSearch(""); setPage(0); }}>검색 지우기</button>}
          </div>
        </div>
      )}
      {!saved.length ? (
        <div className="cafe-empty-state">
          <Heart size={40} />
          <h2>마음에 드는 음료를 모아보세요</h2>
          <p>비교 카드의 하트를 누르면 여기에 보여요.</p>
          <Link className="cafe-primary-button" to="/cafe?view=compare">
            음료 찾아보기
          </Link>
        </div>
      ) : (
        <>
          {pending && (
            <p role="status">찜한 음료를 불러오는 중…</p>
          )}
          {results.map(
            (result, index) =>
              result.isError && (
                <div key={lookupKeys[index]} role="alert">
                  <p>
                    {lookupKeys[index]} 음료를 불러오지 못했습니다. 삭제되었거나
                    일시적으로 조회할 수 없습니다.
                  </p>
                  <button
                    aria-label={`${lookupKeys[index]} 다시 시도`}
                    onClick={() => void result.refetch()}
                  >
                    다시 시도
                  </button>
                  <button
                    aria-label={`${lookupKeys[index]} 찜 해제`}
                    onClick={() => toggle(lookupKeys[index])}
                  >
                    이 기기에서 찜 해제
                  </button>
                </div>
              ),
          )}
          {searching && !pending && !hasErrors && matching.length === 0 && (
            <div className="cafe-empty-state" role="status">
              <h2>검색 결과가 없습니다</h2>
              <p>다른 음료명이나 브랜드명으로 검색해 주세요.</p>
            </div>
          )}
          <CafeCompactRows
            scope="찜한 음료 · 현재 페이지에서 불러온 레시피만 비교"
            total={drinks.length}
            rows={drinks}
            basis="serving"
            entries={drinks.map((drink: CafeDrink) => ({
              brandSlug: drink.drinkKey,
              brandName: drink.brandName,
              drink,
            }))}
          />
          <nav className="cafe-pagination" aria-label="찜한 음료 페이지">
            <button disabled={page === 0} onClick={() => setPage(page - 1)}>
              이전
            </button>
            <span>
              {page + 1} / {pages} 페이지
            </span>
            <button
              disabled={page + 1 === pages}
              onClick={() => setPage(page + 1)}
            >
              다음
            </button>
          </nav>
        </>
      )}
    </section>
  );
}
