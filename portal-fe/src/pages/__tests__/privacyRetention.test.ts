import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';

/**
 * ADR-0092 SR-9.4 · T53 — **방침에 적은 숫자와 코드 상수가 같아야 한다.**
 *
 * 두 값이 언어 경계 반대편에 있다(방침은 TS 화면, 상수는 Kotlin). 함께 import 할 수 없어서
 * 손쉬운 구현이 「테스트에 365 를 적어 양쪽과 비교」가 되고, 그 순간 검사가 자기 근거를
 * 만든다. 그래서 **두 파일을 텍스트로 읽어 뽑은 값끼리** 비교한다.
 */
const REPO = resolve(__dirname, '../../../..');

/**
 * 보존기간 상수는 도메인마다 자기 러너에 있다 (ADR-0093 폴드 정리 이후) — 한 파일이 아니라
 * 러너 목록을 훑는다. 새 원장이 생기면 여기에 그 러너를 더한다. 광고는 정리 작업 대신 Redis
 * TTL 이 지우므로 그 상수가 있는 키 정의 파일을 둔다.
 */
const RETENTION_RUNNERS = [
  'ranking/feature/src/main/kotlin/com/kgd/ranking/application/admin/service/RankingAdminService.kt',
  'code-dictionary/feature/src/main/kotlin/com/kgd/codedictionary/infrastructure/retention/RetentionRunner.kt',
  'game/feature/src/main/kotlin/com/kgd/game/infrastructure/retention/GameRetentionRunner.kt',
  'ads/feature/src/main/kotlin/com/kgd/ads/infrastructure/redis/AdsRedisKeys.kt',
  'blog/feature/src/main/kotlin/com/kgd/blog/infrastructure/retention/BlogRetentionRunner.kt',
  'place/feature/src/main/kotlin/com/kgd/place/infrastructure/retention/PlaceRetentionRunner.kt',
];

/** 상수 값. 단위는 이름 끝(`_DAYS`·`_HOURS`)이 말한다 — [retentionUnit] 이 방침의 단위 낱말로 바꾼다. */
function retentionFromCode(constName: string): number {
  for (const rel of RETENTION_RUNNERS) {
    const src = readFileSync(resolve(REPO, rel), 'utf-8');
    const m = src.match(new RegExp(`const val ${constName} = (\\d+)L`));
    if (m) return Number(m[1]);
  }
  throw new Error(`${constName} 를 못 찾았다 — 상수 이름이 바뀌었거나 러너가 옮겨졌으면 이 검사도 함께 고쳐야 한다`);
}

function retentionUnit(constName: string): string {
  if (constName.endsWith('_DAYS')) return '일';
  if (constName.endsWith('_HOURS')) return '시간';
  throw new Error(`${constName} 의 단위를 모른다 — 이름이 _DAYS 나 _HOURS 로 끝나야 방침 문구와 맞춰 볼 수 있다`);
}

const privacyText = () => readFileSync(resolve(REPO, 'portal-fe/src/pages/PrivacyPage.tsx'), 'utf-8');

/**
 * 방침 §6 에서 보존기간을 읽는다 — `label` 뒤 가장 가까운 `<strong>N일|N년</strong>` 을 일수로.
 * 기대값을 테스트에 적지 않고 방침이 말하는 숫자를 그대로 코드 상수와 맞춘다.
 * §2 표에도 같은 낱말이 나오므로 §6 제목 뒤에서만 찾는다.
 */
function retentionDaysFromPolicy(label: string): number {
  const text = privacyText();
  const section = text.indexOf('보관과 파기');
  expect(section, '방침에 §6 보관과 파기가 없다').toBeGreaterThan(0);
  const at = text.indexOf(label, section);
  expect(at, `방침에 「${label}」 문구가 없다`).toBeGreaterThan(0);
  const m = text.slice(at, at + 160).match(/<strong>(\d+)(일|년)<\/strong>/);
  if (!m) throw new Error(`「${label}」 뒤에 보존기간이 없다`);
  return m[2] === '년' ? Number(m[1]) * 365 : Number(m[1]);
}

const friendGroupSection = () => {
  const text = privacyText();
  const at = text.indexOf('친구 그룹(별칭)');
  expect(at, '방침에 친구 그룹 항목이 없다').toBeGreaterThan(0);
  return text.slice(at, at + 800);
};

describe('보존기간 — 방침과 코드가 같은 숫자를 말한다', () => {
  it('랭킹 관리자 감사는 같은 정책으로 1년 정리된다', () => {
    expect(retentionFromCode('AUDIT_RETENTION_DAYS')).toBe(retentionDaysFromPolicy('랭킹 관리자 교정 감사'));
  });
  it('친구 그룹: 코드 상수가 1년이고 방침도 1년이라고 적는다', () => {
    expect(retentionFromCode('FRIEND_GROUP_RETENTION_DAYS')).toBe(365);
    const section = friendGroupSection();
    expect(section, '방침이 보존기간을 안 적는다').toMatch(/1년/);
    expect(section, '「마지막 사용」 기준임을 안 밝힌다').toMatch(/마지막으로 사용한 날/);
  });

  it('친구 그룹: 옵트인·즉시 파기·탈퇴 파기·실명 가능성을 모두 밝힌다', () => {
    const section = friendGroupSection();
    expect(section, '옵트인 조건').toMatch(/계정 저장을 켠 경우에만/);
    expect(section, '끄면 즉시 파기').toMatch(/끄면 그 즉시 파기/);
    expect(section, '탈퇴 시 파기').toMatch(/탈퇴할 때도 함께 파기/);
    expect(section, '실명 가능성 고지').toMatch(/실명이 들어올 수 있으므로/);
  });

  it('이력서 열람 기록: 기존 값도 여전히 맞다 — 한 항목만 보는 검사가 아니다', () => {
    expect(retentionFromCode('RESUME_ACCESS_RETENTION_DAYS')).toBe(365);
    expect(privacyText()).toMatch(/이력서 열람 기록[\s\S]{0,140}1년/);
  });

  it('단축 주소 클릭 원장: 도메인 셋의 상수가 방침의 글·게임·관광지 기간과 같다', () => {
    const policy = retentionDaysFromPolicy('글·게임·관광지 단축 주소는');
    for (const name of [
      'GAME_SHORT_LINK_CLICK_RETENTION_DAYS',
      'BLOG_SHORT_LINK_CLICK_RETENTION_DAYS',
      'ATTRACTION_SHORT_LINK_CLICK_RETENTION_DAYS',
    ]) {
      expect(retentionFromCode(name), name).toBe(policy);
    }
  });

  it('이력서 단축 주소 클릭 원장: 상수가 방침의 기간과 같다', () => {
    expect(retentionFromCode('RESUME_SHORT_LINK_CLICK_RETENTION_DAYS')).toBe(
      retentionDaysFromPolicy('이력서 단축 주소는'),
    );
  });
});

describe('광고 — 빈도 제한 식별자 보관 시간', () => {
  const section = () => {
    const text = privacyText();
    const at = text.indexOf('광고 빈도 제한용 방문자 식별자');
    expect(at, '방침 6항에 광고 빈도 제한 항목이 없다').toBeGreaterThan(0);
    return text.slice(at, at + 600);
  };

  it('Redis 빈도 키 TTL 상수와 방침이 같은 시간을 말한다', () => {
    const constName = 'VISITOR_FREQUENCY_TTL_HOURS';
    const value = retentionFromCode(constName);
    expect(section()).toContain(`최대 ${value}${retentionUnit(constName)}`);
  });

  it('이벤트 원장 보관기간과 행태 타기팅 없음을 함께 밝힌다', () => {
    const text = section();
    expect(text, '광고 이벤트 원장 보관기간').toMatch(/이벤트 원장은[\s\S]{0,40}90일/);
    expect(text, '행태 타기팅 없음').toMatch(/행태 타기팅은 하지 않습니다/);
  });
});

describe('판매자 정보 — 반려 신청 파기 기한', () => {
  it('도메인 상수(Seller.REJECTED_PII_RETENTION)와 방침이 같은 일수를 말한다', () => {
    const src = readFileSync(
      resolve(REPO, 'seller/domain/src/main/kotlin/com/kgd/seller/domain/seller/model/Seller.kt'),
      'utf-8',
    );
    const m = src.match(/REJECTED_PII_RETENTION: Duration = Duration\.ofDays\((\d+)\)/);
    expect(m, 'REJECTED_PII_RETENTION 을 못 찾았다 — 이름이나 모양이 바뀌면 이 검사도 고친다').not.toBeNull();
    const days = Number(m![1]);

    const text = privacyText();
    const at = text.indexOf('<strong>판매자 정보</strong>');
    expect(at, '방침 6항에 판매자 정보 항목이 없다').toBeGreaterThan(0);
    expect(text.slice(at, at + 400)).toContain(`반려일로부터 ${days}일`);
  });
});

describe('정산 기록 — 보존기간', () => {
  it('도메인 상수(SettlementStatement.RECORD_RETENTION)와 방침 6항이 같은 햇수를 말한다', () => {
    const src = readFileSync(
      resolve(REPO, 'settlement/domain/src/main/kotlin/com/kgd/settlement/domain/statement/model/SettlementStatement.kt'),
      'utf-8',
    );
    const m = src.match(/RECORD_RETENTION: Period = Period\.ofYears\((\d+)\)/);
    expect(m, 'RECORD_RETENTION 을 못 찾았다 — 이름이나 모양이 바뀌면 이 검사도 고친다').not.toBeNull();
    const years = Number(m![1]);

    const text = privacyText();
    const at = text.indexOf('<strong>정산 기록</strong>');
    expect(at, '방침 6항에 정산 기록 항목이 없다').toBeGreaterThan(0);
    expect(text.slice(at, at + 200)).toContain(`<strong>${years}년</strong>`);
  });
});

describe('검색어 — 수집 항목과 보관기간', () => {
  it('2항에 검색어 행이 있고, 원장 TTL 과 같은 일수·좌표 미저장을 밝힌다', () => {
    const sql = readFileSync(
      resolve(REPO, 'analytics/app/src/main/resources/clickhouse/analytics/V005__events_two_axis.sql'),
      'utf-8',
    );
    const m = sql.match(/TTL toDateTime\(timestamp\) \+ INTERVAL (\d+) DAY/);
    expect(m, '이벤트 원장 TTL 을 못 찾았다 — 표 정의가 옮겨졌으면 이 검사도 고친다').not.toBeNull();
    const days = Number(m![1]);

    const text = privacyText();
    const at = text.indexOf('<td>통합 검색 · 관광지 검색</td>');
    expect(at, '방침 2항에 검색어 행이 없다').toBeGreaterThan(0);
    const row = text.slice(at, text.indexOf('</tr>', at));
    expect(row, '보관 일수').toContain(`${days}일`);
    expect(row, '좌표 미저장').toMatch(/좌표는 저장하지\s+않습니다/);
  });
});

describe('place 첫 방문 유입', () => {
  it('2항에 place 유입 행이 있고, 원장 TTL 과 같은 일수·도메인 수준만 남긴다는 것을 밝힌다', () => {
    const sql = readFileSync(
      resolve(REPO, 'analytics/app/src/main/resources/clickhouse/analytics/V005__events_two_axis.sql'),
      'utf-8',
    );
    const m = sql.match(/TTL toDateTime\(timestamp\) \+ INTERVAL (\d+) DAY/);
    expect(m, '이벤트 원장 TTL 을 못 찾았다 — 표 정의가 옮겨졌으면 이 검사도 고친다').not.toBeNull();
    const days = Number(m![1]);

    const text = privacyText();
    const at = text.indexOf('place 방문을 시작할 때');
    expect(at, '방침 2항에 place 유입 행이 없다').toBeGreaterThan(0);
    const row = text.slice(at, text.indexOf('</tr>', at));
    expect(row, '도메인 수준').toContain('직전 사이트의 도메인');
    expect(row, '보관 일수').toContain(`${days}일`);
  });

  it('접속 로그 문단에 로봇 요청은 시간당 건수로만 남긴다는 문장이 있다', () => {
    const text = privacyText();
    const at = text.indexOf('서버 접속 로그는 별도 저장소에');
    expect(at, '접속 로그 문단이 없다').toBeGreaterThan(0);
    const para = text.slice(at, text.indexOf('</p>', at));
    expect(para).toContain('검색엔진·AI 수집 로봇');
    expect(para).toContain('시간당 건수로만');
  });
});

it('documents intentional trip sharing and market-only open maps', () => {
  const text = privacyText();
  expect(text).toContain('내 여행 일정은 이 브라우저의 localStorage');
  expect(text).toContain('현재 GPS 위치, 저장된 장소 좌표, 프로필, 세션과 추적 식별자는 공유 내용에 넣지 않습니다');
  expect(text).toContain('Share trip sends a link containing only public place IDs, languages and visit order');
  expect(text).toContain('전통시장 전용 지도에는 사용하지 않음');
  expect(text).toContain('전통시장 전용 지도에 사용합니다');
});

describe('선택형 여행 기록 — 실제 저장·동의·내보내기와 일치한다', () => {
  const recordSection = () => {
    const text = privacyText();
    const at = text.indexOf('<h3>여행 기록(선택 기능)</h3>');
    expect(at).toBeGreaterThan(0);
    return text.slice(at, text.indexOf('<p>쿠키는', at));
  };

  it('탭 동의 만료와 기기 기록 상한·보관 기간을 코드 상수와 맞춘다', () => {
    const session = readFileSync(resolve(REPO, 'portal-fe/src/pages/place/travel-records/recordSession.ts'), 'utf8');
    const records = readFileSync(resolve(REPO, 'portal-fe/src/pages/place/travel-records/records.ts'), 'utf8');
    const hours = Number(session.match(/RECORD_OPT_IN_MS\s*=\s*(\d+)\s*\*\s*3600000/)![1]);
    const days = Number(records.match(/RECORD_RETENTION_MS\s*=\s*(\d+)\s*\*\s*86400000/)![1]);
    const limit = Number(records.match(/RECORD_LIMIT\s*=\s*(\d+)/)![1]);
    expect(recordSection()).toContain(`같은 탭에서 최대 ${hours}시간`);
    const text = privacyText();
    const retention = text.slice(text.indexOf('<strong>여행 기록</strong>'));
    expect(retention).toContain(`<strong>${limit}건</strong>`);
    expect(retention).toMatch(new RegExp(`<strong>${days}일</strong> 지난 기록은 다음 조회 때 정리`));
    expect(retention).toContain('브라우저가 닫혀 있는 동안 정확히 7일 후에 삭제되는 것은 아닙니다');
  });

  it('기본 꺼짐·화면이 보일 때만 확인·이후 권한 조건과 로컬 필드를 밝힌다', () => {
    const text = recordSection().replace(/\s+/g, ' ');
    expect(text).toContain('기본으로 꺼져 있습니다');
    expect(text).toContain('동의 만료 시각만 sessionStorage');
    expect(text).toContain('상세가 화면에 보이는 동안 장소마다 위치를 한 번');
    expect(text).toContain('위치 권한이 이미 허용된 경우에만');
    expect(text).toContain('백그라운드에서 이동을 계속 추적하지 않습니다');
    expect(text).toContain('공개 식별자, 표시 이름, 공개 좌표와 확인 시각만 localStorage');
    expect(text).toContain('실제 기기 좌표와 정확도는 보관하거나 서버로 보내지 않습니다');
    expect(text).toContain('방문 여부나 체류 시간을 확정하지 않으며');
    expect(text).toContain('분석 이벤트나 여행 일정 공유 링크에 넣지 않습니다');
  });

  it('중지·즉시 삭제·다운로드 사본 및 Google 지도 전달 범위를 구분한다', () => {
    const text = privacyText().replace(/\s+/g, ' ');
    expect(text).toContain('개별 삭제와 전체 삭제는 즉시 적용됩니다');
    expect(text).toContain('중지·삭제 뒤 늦게 도착한 위치 응답도 저장하지 않습니다');
    expect(text).toContain('이미 남은 기록은 중지만으로 지워지지 않으므로');
    expect(text).toContain('내려받은 파일은 별도 사본');
    expect(text).toContain('자동 삭제되지 않습니다. 파일은 이용자가 따로 삭제');
    expect(text).toContain('링크 보기·복사·파일 저장만으로 Google에 접속하지 않습니다');
    expect(text).toContain('Google 지도 링크를 직접 열면 선택한 공개 장소 좌표가 Google에 전달');
    expect(text).toContain('링크에는 실제 기기 좌표나 확인 시각을 넣지 않으며');
    expect(text).toContain('2026-12-30 변경: 방문 도장과 위치 확인 기록의 구분');
    // 시행일을 올리면 그날 무엇이 바뀌었는지도 함께 적는다.
    const effective = privacyText().match(/EFFECTIVE_DATE = '([^']+)'/)![1];
    expect(text).toContain(`${effective} 변경: `);
  });
});

it('distinguishes manual stamps and ephemeral photo/report exports',()=>{
 const text=privacyText();expect(text).toContain('방문 도장(수동 기록)');expect(text).toContain('7일 정리');expect(text).toContain('JPEG·PNG·WebP');expect(text).toContain('인쇄·PDF');expect(text).toContain('메타데이터');expect(text).toContain('현장 모드에서 이미 허용된 권한으로 한 번 더 확인');expect(text).toContain('동의 만료 시각은 늘어나지 않습니다');
});

/**
 * 카페 화면 이용 기록 — 방침에 적은 범위와 보내는 코드가 같아야 한다.
 * 보내는 함수가 받는 값이 곧 원장에 남을 수 있는 값이라, 그 서명을 코드에서 읽어 방침의 문장과 나란히 둔다.
 */
it('카페 화면 이용 기록은 방침에 적은 입력·값만 쓴다', () => {
  const text = privacyText().replace(/\s+/g, ' ');
  expect(text).toContain('카페 음료 비교에서 화면을 누르거나 키를 누른 뒤');
  expect(text).toContain('연 화면의 종류, 상세에서 연 음료와 브랜드 목록의 브랜드(공개 식별자), 검색했을 때의 결과 개수, 비교 담기·찜을 눌렀다는 사실 + 방문자 번호');
  expect(text).toContain('검색어, 위치와 고른 지역, 어떤 음료를 담거나 찜했는지는 남기지 않습니다');
  expect(text).toContain('입력 없이 열기만 한 방문은 남기지 않습니다');
  const code = readFileSync(resolve(REPO, 'portal-fe/src/pages/rank/cafeTracking.ts'), 'utf-8');
  // 방침이 말하는 입력은 누르기와 키다. 스크롤이나 마우스 이동으로 넓히면 방침도 함께 고친다.
  expect(code.match(/const INPUTS = \[([^\]]+)\]/)![1].replace(/['\s]/g, '').split(',').sort()).toEqual(['keydown', 'pointerdown', 'touchstart']);
  // 검색어나 음료를 받는 인자가 생기면 방침과 어긋난다.
  expect([...code.matchAll(/export function (trackCafe\w+)\(([^)]*)\)/g)].map(found => `${found[1]}(${found[2]})`)).toEqual([
    "trackCafeScreen(screen: CafeScreen, ref = '')",
    'trackCafeSearch(results: number)',
    "trackCafeUse(feature: 'compare' | 'favorite')",
  ]);
});
