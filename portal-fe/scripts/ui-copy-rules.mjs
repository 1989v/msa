/**
 * 화면 문구 게이트의 규칙 원본. 규약은 docs/conventions/ui-copy.md 에 있고,
 * 여기에는 문자열만 보고 참·거짓이 갈리는 것만 둔다. 「누르면 일어나는 일과 문구가 같은가」 처럼
 * 동작을 알아야 하는 것은 규약 문서와 동작 테스트의 몫이다.
 *
 * 금지 표현 항목: re(찾는 것) · why(왜 어색한가) · use(대신 쓸 말)
 */

/** 영어 낱말을 뜻이 아니라 글자대로 옮긴 말 */
const CALQUES = [
  { re: /표피/, why: '직역(skin)', use: '모양·테마' },
  { re: /배관/, why: '직역(plumbing)', use: '실제로 처리하는 일을 쓴다' },
  { re: /한 홉/, why: '직역(hop)', use: '직접 연결된' },
  { re: /가로지름/, why: '직역(cross-cutting)', use: '그 밖의 관계' },
  { re: /진입점/, why: '직역(entry point)', use: '서비스·바로가기' },
  { re: /런처/, why: '직역(launcher)', use: '서비스 둘러보기' },
  { re: /아틀라스/, why: '직역(atlas)', use: 'IT 개념 사전·개념 지도' },
  { re: /빠른 (?:실행|작업)|바로 하기/, why: '직역(quick actions)', use: '바로가기' },
  { re: /금액 분해/, why: '직역(breakdown)', use: '금액 내역' },
];

/** 만든 사람만 아는 말 — 장치 이름, 구현 설명, 개발 은어 */
const INSIDER = [
  { re: /판에 꽂|꽂혀 있|꽂을 것|판이 비어|판이 돌[고아며면]|판을 돌[려리]|돌려 채/, why: '뽑기 장치의 내부 용어', use: '카드·뽑기로 쓴다' },
  { re: /병풍/, why: '화면 구성에 붙인 내부 이름', use: '분야 이름을 그대로 쓴다' },
  { re: /레포(?!츠)/, why: '개발 은어', use: '소스 코드·GitHub 저장소' },
  { re: /페이지네이션/, why: '부품 이름', use: '페이지 이동' },
  { re: /(?<!메탈)슬러그/, why: '개발 용어', use: '글 주소' },
  { re: /응답값|API 응답|meta 를/, why: '구현 설명', use: '방문자가 얻는 것을 쓴다' },
  { re: /상한 도달|후보 상한/, why: '검색기 내부 용어', use: '일부만 표시합니다' },
];

/** 혼잣말은 버튼 이름이 못 된다 — 누르면 일어나는 일을 쓴다 */
const MONOLOGUE = [
  { re: /뭐 하지|아무 글이나|아무거나|아무 데나/, why: '혼잣말', use: '「게임 뽑기」처럼 대상 + 뽑기' },
];

export const BANNED_TERMS = [...CALQUES, ...INSIDER, ...MONOLOGUE];

/** 값에 따라 갈리는 조사를 고르지 않고 둘 다 내보낸 것 */
export const UNRESOLVED_PARTICLE = /[이을은와]\([가를는과]\)|\([이을은와으]\)[가를는과로]|으로\(로\)|로\(으로\)/;

/** 따옴표를 닫고 한 칸 띄운 뒤 붙인 조사 — 「‘우산’ 에」 「‘게임’ 에서는」 */
export const SPACED_PARTICLE = /[’'」”"]\s+(?:에서|에게|으로|에|을|를|이|가|은|는|의|로|와|과)(?:는|도|만)?(?=[\s.,?!]|$)/;

/**
 * 요소나 변수 뒤에서 한 칸 띄우고 조사로 시작하는 JSX 본문 — 「<b>‘우산’</b> 에는」.
 * 줄을 바꿔 쓴 본문의 앞 공백은 JSX 가 지우므로 같은 줄의 공백만 본다. 「이」 는 관형사와 겹쳐 뺀다.
 */
export const DETACHED_PARTICLE = /^[^\S\n]+(?:에서|에게|으로|에|을|를|가|은|는|의|로|와|과)(?:는|도|만)?(?=[\s.,?!]|$)/;

const HANGUL_BASE = 0xac00;
/** 받침 ㄴ(4) · ㅆ(20) 뒤의 「다」 는 「한다 · 본다 · 했다 · 있다」 꼴이다 */
const PLAIN_FINALS = new Set([4, 20]);
/** 받침으로는 못 가르는 형용사·보조용언 줄기 */
const PLAIN_STEMS = new Set(['없', '같', '많', '좋', '싶', '않', '맞', '높', '낮', '깊', '짧']);

/**
 * 해라체 종결을 찾는다 — 화면 문장은 합쇼체(「~습니다」)로 통일한다.
 * 문장 끝(마침표 앞이나 문자열 끝)의 「다」 바로 앞 글자를 본다: 「한다」 「없다」 는 걸리고
 * 「습니다」 「젤다」 「바다」 와 문장 중간의 「모았다 놓으면」 은 지나간다.
 */
export function plainEndingIn(text) {
  for (const match of text.matchAll(/([가-힣])다(?=[.!](?:\s|$)|\s*$)/g)) {
    const stem = match[1];
    const final = (stem.charCodeAt(0) - HANGUL_BASE) % 28;
    if (PLAIN_FINALS.has(final) || PLAIN_STEMS.has(stem)) return match[0];
  }
  return null;
}
