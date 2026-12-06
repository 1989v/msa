#!/usr/bin/env node
/**
 * 화면 문구 게이트 — 규약은 docs/conventions/ui-copy.md.
 *
 * 판정 근거: 소스를 구문 분석해 얻은 문자열 · 템플릿 · JSX 본문 가운데 한글이 든 것.
 * 주석은 구문 분석에서 빠지고, 개발자가 읽는 오류(throw · console)는 호출 위치로 가려낸다.
 * 테스트(src/__tests__/uiCopy.test.ts)가 같은 함수를 불러 위반 0건을 요구하므로 CI 의 프런트 게이트가 함께 막는다.
 *
 *   node scripts/lint-ui-copy.mjs            # src 전체
 *   node scripts/lint-ui-copy.mjs <파일…>     # 고른 파일만
 *
 * 예외는 그 줄이나 바로 윗줄에 `// ui-copy-ok(<규칙>): <이유>` 로 단다. 규칙 이름은 출력의 대괄호 안과 같다.
 */
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import ts from 'typescript';
import { BANNED_TERMS, DETACHED_PARTICLE, SPACED_PARTICLE, UNRESOLVED_PARTICLE, plainEndingIn } from './ui-copy-rules.mjs';

const HANGUL = /[가-힣]/;
const SOURCE = /\.(tsx|ts|mjs)$/;
const SKIP_PATH = /(__tests__|\/test\/|\/generated\/|\.test\.|\.d\.ts$)/;
const WAIVER = /\/\/\s*ui-copy-ok\(([^)]+)\):\s*\S/g;
/** 템플릿의 `${…}` 자리 — 변수 뒤에 붙은 조사가 보이도록 자리만 남긴다 */
const SLOT = '{}';

function scriptKind(file) {
  if (file.endsWith('.tsx')) return ts.ScriptKind.TSX;
  return file.endsWith('.ts') ? ts.ScriptKind.TS : ts.ScriptKind.JS;
}

/** 개발자가 읽는 문자열인가 — console · Error · throw 안쪽 */
function isDeveloperOnly(node) {
  for (let up = node.parent; up; up = up.parent) {
    if (ts.isThrowStatement(up)) return true;
    if (ts.isNewExpression(up) && /Error$/.test(up.expression.getText())) return true;
    if (ts.isCallExpression(up) && /^(?:console\.\w+|fail)$/.test(up.expression.getText())) return true;
    if (ts.isJsxElement(up) || ts.isJsxSelfClosingElement(up) || ts.isFunctionLike(up)) return false;
  }
  return false;
}

/**
 * 소스에서 사람이 읽을 수 있는 문자열을 뽑는다.
 * 반환: { text, line, start, end, developerOnly, detachedParticle } — start · end 는 소스 안의 위치,
 * developerOnly 는 console · Error 안쪽, detachedParticle 은 요소 · 변수 뒤에 한 칸 띄우고 조사로 시작하는 JSX 본문이다.
 */
export function stringsOf(source, file = 'inline.tsx') {
  const tree = ts.createSourceFile(file, source, ts.ScriptTarget.Latest, true, scriptKind(file));
  const found = [];
  const lineOf = (node) => tree.getLineAndCharacterOfPosition(node.getStart(tree)).line + 1;
  const push = (node, text, detachedParticle = false) => {
    if (!HANGUL.test(text)) return;
    found.push({
      text: text.replace(/\s+/g, ' ').trim(),
      line: lineOf(node),
      start: node.getStart(tree),
      end: node.getEnd(),
      developerOnly: isDeveloperOnly(node),
      detachedParticle,
    });
  };
  const visit = (node) => {
    if (ts.isImportDeclaration(node) || ts.isExportDeclaration(node)) return;
    if (ts.isStringLiteralLike(node)) push(node, node.text);
    else if (ts.isTemplateExpression(node)) {
      push(node, node.head.text + node.templateSpans.map((span) => SLOT + span.literal.text).join(''));
    } else if (ts.isJsxText(node)) {
      const siblings = node.parent.children ?? [];
      const before = siblings[siblings.indexOf(node) - 1];
      push(node, node.text, Boolean(before) && !ts.isJsxText(before) && DETACHED_PARTICLE.test(node.text));
    }
    ts.forEachChild(node, visit);
  };
  visit(tree);
  return found;
}

/** 문자열 하나의 위반 목록 — 규칙 이름과 걸린 부분, 고치는 방향 */
export function violationsOf(text) {
  const found = [];
  for (const term of BANNED_TERMS) {
    const hit = term.re.exec(text);
    if (hit) found.push({ rule: '금지표현', hit: hit[0], hint: `${term.why} → ${term.use}` });
  }
  const particle = UNRESOLVED_PARTICLE.exec(text);
  if (particle) found.push({ rule: '조사', hit: particle[0], hint: '값에 맞는 조사를 고르거나 조사가 필요 없는 문장으로 바꾼다' });
  const spaced = SPACED_PARTICLE.exec(text);
  if (spaced) found.push({ rule: '조사', hit: spaced[0], hint: '따옴표 뒤 조사는 붙여 쓰거나 조사가 필요 없는 문장으로 바꾼다' });
  const plain = plainEndingIn(text);
  if (plain) found.push({ rule: '말투', hit: plain, hint: '화면 문장은 「~습니다」로 맺는다' });
  return found;
}

/**
 * 예외가 걸린 줄 → 규칙 이름들. 코드 뒤에 붙은 주석은 그 줄에, 주석만 있는 줄은 다음 줄에 걸린다.
 * 문자열 안에 적힌 것은 예외로 치지 않는다.
 */
function waiversOf(source, strings) {
  const lineStarts = [0];
  for (let i = 0; i < source.length; i++) if (source[i] === '\n') lineStarts.push(i + 1);
  const waived = new Map();
  for (const match of source.matchAll(WAIVER)) {
    if (strings.some((s) => match.index >= s.start && match.index < s.end)) continue;
    const line = lineStarts.findLastIndex((start) => start <= match.index) + 1;
    const standsAlone = source.slice(lineStarts[line - 1], match.index).trim() === '';
    const target = standsAlone ? line + 1 : line;
    waived.set(target, (waived.get(target) ?? new Set()).add(match[1].trim()));
  }
  return waived;
}

export function lintSource(source, file = 'inline.tsx') {
  const all = stringsOf(source, file);
  const strings = all.filter((s) => !s.developerOnly);
  const waived = waiversOf(source, all);
  const isWaived = (line, rule) => waived.get(line)?.has(rule) ?? false;
  return strings.flatMap((s) =>
    [...violationsOf(s.text), ...(s.detachedParticle ? [{ rule: '조사', hit: s.text.slice(0, 6), hint: '요소 뒤의 조사는 붙여 쓰거나 조사가 필요 없는 문장으로 바꾼다' }] : [])]
      .filter((v) => !isWaived(s.line, v.rule))
      .map((v) => ({ file, line: s.line, ...v, text: s.text.slice(0, 140) })),
  );
}

function sourcesUnder(dir) {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) return sourcesUnder(path);
    return SOURCE.test(path) && !SKIP_PATH.test(path) ? [path] : [];
  });
}

export function lintUiCopy(root, files = sourcesUnder(root)) {
  return files.flatMap((path) => lintSource(readFileSync(path, 'utf8'), relative(root, path)));
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const root = resolve(dirname(fileURLToPath(import.meta.url)), '../src');
  const picked = process.argv.slice(2).map((p) => resolve(p));
  const found = lintUiCopy(root, picked.length ? picked : undefined);
  for (const v of found) console.log(`${v.file}:${v.line}: [${v.rule}] 「${v.hit}」 ${v.hint}\n    ${v.text}`);
  console.log(found.length ? `\n화면 문구 위반 ${found.length}건 — docs/conventions/ui-copy.md` : '화면 문구 위반 없음');
  process.exit(found.length ? 1 : 0);
}
