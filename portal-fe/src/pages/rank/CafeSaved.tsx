import { useState } from "react";
import { Link } from "react-router-dom";
import { ArrowLeft, Heart } from "lucide-react";
import { useQueries } from "@tanstack/react-query";
import { fetchCafeDrink, type CafeDrink } from "../../api/rankingApi";
import { useCafeFavorites } from "./cafeFavorites";
import CafeCompactRows from "./CafeCompactRows";

const pageSize = 12;
export default function CafeSaved() {
  const { saved, toggle } = useCafeFavorites();
  const [requestedPage, setPage] = useState(0);
  const pages = Math.max(1, Math.ceil(saved.length / pageSize));
  const page = Math.min(requestedPage, pages - 1);
  if (page !== requestedPage) setPage(page);
  const visible = saved.slice(page * pageSize, (page + 1) * pageSize);
  const results = useQueries({
    queries: visible.map((drinkKey) => ({
      queryKey: ["cafe", "drink", drinkKey],
      queryFn: ({ signal }: { signal: AbortSignal }) =>
        fetchCafeDrink(drinkKey, signal),
      retry: false,
      staleTime: 60000,
    })),
  });
  const drinks = results.flatMap((result) =>
    result.data ? [result.data] : [],
  );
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
          {results.some((result) => result.isPending) && (
            <p role="status">찜한 음료를 불러오는 중…</p>
          )}
          {results.map(
            (result, index) =>
              result.isError && (
                <div key={visible[index]} role="alert">
                  <p>
                    {visible[index]} 음료를 불러오지 못했습니다. 삭제되었거나
                    일시적으로 조회할 수 없습니다.
                  </p>
                  <button
                    aria-label={`${visible[index]} 다시 시도`}
                    onClick={() => void result.refetch()}
                  >
                    다시 시도
                  </button>
                  <button
                    aria-label={`${visible[index]} 찜 해제`}
                    onClick={() => toggle(visible[index])}
                  >
                    이 기기에서 찜 해제
                  </button>
                </div>
              ),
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
