// @vitest-environment node
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { lintSource, lintUiCopy, violationsOf } from '../../scripts/lint-ui-copy.mjs';

/*
 * 화면 문구 게이트(docs/conventions/ui-copy.md).
 * 앞의 묶음은 규칙이 실제로 무는지와 올바른 글을 물지 않는지를 고정하고,
 * 뒤의 묶음은 같은 함수로 src 전체를 훑어 위반 0건을 요구한다.
 */

const SRC = fileURLToPath(new URL('..', import.meta.url));
const rulesOf = (text: string) => violationsOf(text).map((v: { rule: string }) => v.rule);

describe('화면 문구 게이트 — 규칙', () => {
  it.each([
    ['민지이(가) 쓴 글 3편', '조사'],
    ['물(은)는 셀프입니다', '조사'],
    ['{}(으)로 검색한 결과입니다', '조사'],
    ['{}으로(로) 이동합니다', '조사'],
    ['‘우산’ 에 해당하는 혜택이 없습니다', '조사'],
    ['‘게임’ 에서는 찾지 못했습니다', '조사'],
    ['같은 장치에 아케이드 표피를 끼우면', '금지표현'],
    ['데모지만 배관은 진짜고', '금지표현'],
    ['매장 상한 도달곳', '금지표현'],
    ['아무거나 담기', '금지표현'],
    ['이 관광지 바로 하기', '금지표현'],
    ['개념을 찾지 못했다.', '말투'],
    ['맞는 개념이 없다', '말투'],
    ['눌러서 한 단계 더 연다', '말투'],
  ])('「%s」 는 %s 규칙에 걸린다', (text, rule) => {
    expect(rulesOf(text)).toContain(rule);
  });

  it.each([
    '민지의 글 3편',
    '‘우산’ 검색 결과가 없습니다.',
    '개념을 찾을 수 없습니다.',
    '메탈슬러그',
    '젤다.',
    '바다',
    '레포츠',
    '판을 돌파하세요',
    '힘을 모았다 놓으면 도약합니다.',
    '상품 뽑기',
    '저장했습니다',
  ])('「%s」 는 지나간다', (text) => {
    expect(rulesOf(text)).toEqual([]);
  });

  it('주석과 개발자용 오류는 보지 않고, 문자열 속 // 뒤는 끝까지 본다', () => {
    const source = [
      '// 판에 꽂혀 있다 — 주석은 화면에 나가지 않는다',
      "console.warn('찾지 못했다');",
      "throw new Error('루트가 없다');",
      "const note = 'https://1989v.com // 아케이드 표피';",
    ].join('\n');
    expect(lintSource(source, 'sample.ts').map((v: { line: number; rule: string }) => [v.line, v.rule])).toEqual([[4, '금지표현']]);
  });

  it('여러 줄에 걸친 JSX 본문도 한 문자열로 본다', () => {
    const source = 'const Empty = () => (\n  <p className="atlas-muted">\n    맞는 개념이 없다\n  </p>\n);';
    expect(lintSource(source, 'sample.tsx').map((v: { line: number; rule: string }) => [v.line, v.rule])).toEqual([[3, '말투']]);
  });

  it('요소나 변수 뒤에서 띄어 쓴 조사를 잡고, 낱말로 시작하는 본문은 지나간다', () => {
    const source = [
      'const A = () => <p><b>‘우산’</b> 에는 혜택이 없습니다</p>;',
      'const B = ({ n }: { n: number }) => <p>{n} 을 골랐습니다</p>;',
      'const C = ({ name }: { name: string }) => <p>{name} 가까운 역</p>;',
    ].join('\n');
    expect(lintSource(source, 'sample.tsx').map((v: { line: number; rule: string }) => [v.line, v.rule])).toEqual([
      [1, '조사'],
      [2, '조사'],
    ]);
  });

  it('개발자용 문자열 안에 적힌 예외 표시는 같은 줄의 화면 문구를 풀어 주지 않는다', () => {
    const source = "console.log('// ui-copy-ok(말투): 예문'); const shown = '개념을 찾지 못했다.';";
    expect(lintSource(source, 'sample.ts').map((v: { rule: string }) => v.rule)).toEqual(['말투']);
  });

  it('예외는 규칙 이름이 맞는 그 줄에만 걸리고, 문자열 안에 적은 것은 치지 않는다', () => {
    const source = [
      "const sample = '분수를 비교한다.'; // ui-copy-ok(말투): 수업 상황을 보여 주는 입력 예문",
      "const fake = '// ui-copy-ok(말투): 찾지 못했다.';",
      '// ui-copy-ok(금지표현): 게임 이름',
      "const title = '아무거나 뽑기 대작전';",
      "const wrongRule = '맞는 개념이 없다'; // ui-copy-ok(금지표현): 규칙 이름이 다르다",
    ].join('\n');
    expect(lintSource(source, 'sample.ts').map((v: { line: number; rule: string }) => [v.line, v.rule])).toEqual([
      [2, '말투'],
      [5, '말투'],
    ]);
  });
});

describe('화면 문구 게이트 — src', () => {
  it('위반이 없다', () => {
    const found = lintUiCopy(SRC).map((v: { file: string; line: number; rule: string; hit: string }) => `${v.file}:${v.line} [${v.rule}] ${v.hit}`);
    expect(found).toEqual([]);
  });
});
