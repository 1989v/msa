import { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { searchAttractions, type Attraction, type AttractionQuery } from '../../api/placeApi';
import DrawPanel from '../../components/draw/DrawPanel';
import { attractionCard, attractionGroup, attractionIcon } from '../../components/draw/drawCards';
import FavoriteButton from '../../components/favorite/FavoriteButton';

/**
 * 허브 목록 맨 위의 주사위 보드 — 지금 조건의 결과에서 한 곳을 뽑는다.
 *
 * 후보 조회를 이 컴포넌트 안에 둔다. 허브가 직접 부르면 후보가 도착할 때 목록 카드가 전부 다시 그려져
 * 카드마다 재고 있던 노출(머무름 1초) 타이머가 처음부터 다시 돈다.
 */
export default function PlaceDrawBoard({
  query,
  total,
  lang,
  categoryLabel,
  screenRef,
  viewId,
  onBeforeLogin,
  onOpen,
}: {
  /** 허브가 목록을 부르는 조건 그대로 */
  query: AttractionQuery;
  /** 그 조건의 전체 건수 — 목록이 오기 전에는 0 */
  total: number;
  lang: 'ko' | 'en';
  categoryLabel: (category: string) => string;
  screenRef: string;
  viewId: string;
  onBeforeLogin: () => void;
  onOpen: (attraction: Attraction) => void;
}) {
  // 후보 — 지금 조건의 결과 가운데 무작위 한 쪽(60곳). 첫 쪽만 쓰면 늘 같은 60곳에서만 뽑히므로 쪽을 먼저 고른다.
  // 쪽을 고르려면 전체 건수가 필요해 목록이 온 뒤에 부르고, 같은 조건에서는 다시 부르지 않는다
  // (목록을 더 내려 받아도 판은 그대로다).
  const drawQuery = useMemo(() => ({ ...query, page: 0 }), [query]);
  const draw = useQuery({
    queryKey: ['place-draw', drawQuery],
    enabled: total > 0,
    queryFn: () => {
      const pages = Math.max(1, Math.ceil(total / 60));
      return searchAttractions({ ...drawQuery, page: Math.floor(Math.random() * pages), size: 60 });
    },
    staleTime: Infinity,
  });

  if (total === 0 && !draw.data) return null;
  const count = draw.data?.attractions.length ?? 0;

  return (
    <div className="place-draw">
      <DrawPanel<Attraction>
        device="board"
        lang={lang}
        label={lang === 'ko' ? '조건에 맞는 관광지 뽑기' : 'Pick one from these'}
        headline={lang === 'ko' ? '주사위를 굴려 여행지를 정해 보세요' : 'Roll the dice to pick a place'}
        items={draw.data ? draw.data.attractions : null}
        error={draw.isError}
        describe={(a) => attractionCard(a, a.category ? categoryLabel(a.category) : null)}
        group={attractionGroup}
        cellIcon={attractionIcon}
        caption={[
          lang === 'ko' ? '지금 조건' : 'Current filters',
          lang === 'ko' ? `${total.toLocaleString()}곳 중 ${count}곳` : `${count} of ${total.toLocaleString()}`,
        ]}
        goLabel={lang === 'ko' ? '이곳 보기' : 'Open'}
        againLabel={lang === 'ko' ? '다른 곳 뽑기' : 'Pick another'}
        aside={(a) => (
          <FavoriteButton
            type="ATTRACTION"
            targetKey={a.id}
            lang={lang}
            tracking={{ screenType: 'PLACE_HUB', screenRef, viewId }}
            onBeforeLogin={onBeforeLogin}
          />
        )}
        onGo={onOpen}
      />
    </div>
  );
}
