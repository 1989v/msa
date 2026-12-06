import { useMemo, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { SIGHT_CATEGORIES, searchAttractions, type AdministrativeRegion, type Attraction } from '../../api/placeApi';
import DrawPanel from '../../components/draw/DrawPanel';
import { attractionCard, attractionGroup, attractionIcon } from '../../components/draw/drawCards';
import { placeArt } from '../../components/draw/boardArt';
import { WIDE_BOARD } from '../../components/draw/drawLogic';
import FavoriteButton from '../../components/favorite/FavoriteButton';
import type { FavoriteTracking } from '../../components/favorite/useFavorites';
import { shortRegionName } from './placeView';

/**
 * 관광 주사위 보드 — 두 번 굴린다. 관광 허브의 목록 맨 위와 메인의 관광 섹션이 같이 쓴다.
 *
 * 처음에는 전국 시도가 놓인 판에서 갈 지역을 정하고, 그 지역의 관광지가 놓인 판에서 한 곳을 정한다.
 * 둘째 판의 칸은 뒤집어 둔다 — 놓인 곳이 미리 보이면 굴리기 전에 결과를 다 본 셈이 된다.
 * 허브의 검색 조건과는 따로 돈다. 어느 지역이 걸려도 뽑을 곳이 있도록 관광 분류 전체에서 뽑는다.
 *
 * 후보 조회를 이 컴포넌트 안에 둔다. 허브가 직접 부르면 후보가 도착할 때 목록 카드가 전부 다시 그려져
 * 카드마다 재고 있던 노출(머무름 1초) 타이머가 처음부터 다시 돈다.
 */
export default function PlaceDrawBoard({
  regions,
  error = false,
  lang,
  categoryLabel,
  tracking,
  onBeforeLogin,
  onOpen,
}: {
  /** 전국 시도 — 허브가 지역 고르기에 쓰는 목록 그대로. 아직 받는 중이면 null */
  regions: AdministrativeRegion[] | null;
  /** 시도 목록을 받지 못했다 */
  error?: boolean;
  lang: 'ko' | 'en';
  categoryLabel: (category: string) => string;
  /** 결과의 찜 버튼이 남기는 계측 — 어느 화면에서 눌렀는지 */
  tracking?: FavoriteTracking;
  onBeforeLogin?: () => void;
  onOpen: (attraction: Attraction) => void;
}) {
  const ko = lang === 'ko';
  const [region, setRegion] = useState<AdministrativeRegion | null>(null);
  // 지역을 다시 정하러 돌아왔는가 — 돌아왔을 때만 굴리는 버튼에 포커스를 준다
  const [returned, setReturned] = useState(false);
  // 관광지가 한 곳도 없는 시도는 판에 놓지 않는다 — 걸려도 뽑을 것이 없다
  const sidos = useMemo(
    () => (regions === null ? null : regions.filter((r) => r.attractionCount == null || r.attractionCount > 0)),
    [regions],
  );

  // 걸린 지역의 후보 — 그 지역 관광지 가운데 무작위 한 쪽(60곳). 첫 쪽만 쓰면 늘 같은 60곳에서만 뽑힌다
  const pool = useQuery({
    queryKey: ['place-draw', lang, region?.code],
    enabled: region !== null,
    queryFn: () => {
      const pages = Math.max(1, Math.ceil((region?.attractionCount ?? 0) / 60));
      return searchAttractions({
        lang,
        sidoCode: region!.code,
        category: SIGHT_CATEGORIES.join(','),
        page: Math.floor(Math.random() * pages),
        size: 60,
      });
    },
    staleTime: Infinity,
  });

  const nameOf = (r: AdministrativeRegion) => (!ko && r.nameEn) || r.name;
  const count = pool.data?.attractions.length ?? 0;
  const total = pool.data?.totalElements ?? region?.attractionCount ?? 0;

  return (
    <div className="place-draw">
      {region === null ? (
        <DrawPanel<AdministrativeRegion>
          key="region"
          device="board"
          lang={lang}
          autoFocus={returned}
          board={{ shape: WIDE_BOARD, repeat: false }}
          label={ko ? '전국 여행지 뽑기 — 지역 정하기' : 'Pick a place — choose a region'}
          headline={ko ? '주사위를 굴려 갈 지역부터 정해 보세요' : 'Roll the dice to pick a region first'}
          items={sidos}
          error={error}
          describe={(r) => ({
            title: nameOf(r),
            meta: r.attractionCount != null ? (ko ? `관광지 ${r.attractionCount.toLocaleString()}곳` : `${r.attractionCount.toLocaleString()} places`) : '',
            image: null,
            badge: ko ? '지역' : 'Region',
          })}
          cellName={(r) => (ko ? shortRegionName(r.name) : nameOf(r).replace(/-do$/, ''))}
          group={(r) => r.code}
          cellIcon={() => placeArt(null)}
          caption={[ko ? '전국' : 'Nationwide', ko ? `시도 ${sidos?.length ?? 0}곳` : `${sidos?.length ?? 0} regions`]}
          goLabel={ko ? '이 지역에서 뽑기' : 'Pick a place here'}
          againLabel={ko ? '다른 지역 뽑기' : 'Pick another region'}
          onGo={setRegion}
        />
      ) : (
        <DrawPanel<Attraction>
          key={region.code}
          device="board"
          lang={lang}
          autoFocus
          board={{ faceDown: true }}
          back={{
            label: ko ? '지역 다시 정하기' : 'Change region',
            onClick: () => {
              setReturned(true);
              setRegion(null);
            },
          }}
          label={ko ? `${nameOf(region)} 여행지 뽑기` : `Pick a place in ${nameOf(region)}`}
          headline={ko ? `${nameOf(region)}에서 갈 곳을 정해 보세요` : `Roll again to pick a place in ${nameOf(region)}`}
          items={pool.data ? pool.data.attractions : null}
          error={pool.isError}
          describe={(a) => attractionCard(a, a.category ? categoryLabel(a.category) : null)}
          group={attractionGroup}
          cellIcon={attractionIcon}
          caption={[
            nameOf(region),
            ko ? `${total.toLocaleString()}곳 중 ${count}곳` : `${count} of ${total.toLocaleString()}`,
          ]}
          goLabel={ko ? '이곳 보기' : 'Open'}
          againLabel={ko ? '다른 곳 뽑기' : 'Pick another'}
          aside={(a) => (
            <FavoriteButton
              type="ATTRACTION"
              targetKey={a.id}
              lang={lang}
              tracking={tracking}
              onBeforeLogin={onBeforeLogin}
            />
          )}
          onGo={onOpen}
        />
      )}
    </div>
  );
}
