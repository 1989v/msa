import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { chmodSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

/*
 * 임시 저장소에서 실제 스크립트를 돌린다. `gh` 만 대역이다 — 준비한 API 응답(JSON)을 순서대로 읽어
 * 스크립트가 넘긴 `--jq` 식을 진짜 jq 로 적용하고, 받은 인자를 남긴다.
 */
const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '../..');

function repo() {
  const dir = mkdtempSync(join(tmpdir(), 'deploy-gate-'));
  const git = (...args) => execFileSync('git', ['-C', dir, ...args], { encoding: 'utf8' }).trim();
  git('init', '-q', '-b', 'main');
  git('config', 'user.name', 't'); git('config', 'user.email', 't@example.com');
  const commit = (message, file) => {
    mkdirSync(dirname(join(dir, file)), { recursive: true });
    writeFileSync(join(dir, file), message);
    git('add', '-A'); git('commit', '-q', '-m', message);
    return git('rev-parse', 'HEAD');
  };
  return { dir, git, commit };
}

function run(script, dir, replies, env = {}) {
  const bin = mkdtempSync(join(tmpdir(), 'fake-gh-'));
  writeFileSync(join(bin, 'replies.json'), JSON.stringify(replies));
  writeFileSync(join(bin, 'args.log'), '');
  writeFileSync(join(bin, 'gh'), `#!/usr/bin/env node
const fs = require('fs'), { spawnSync } = require('child_process');
const args = process.argv.slice(2);
fs.appendFileSync(${JSON.stringify(join(bin, 'args.log'))}, args.join(' ') + '\\n');
const file = ${JSON.stringify(join(bin, 'replies.json'))};
const left = JSON.parse(fs.readFileSync(file, 'utf8'));
const reply = left.length > 1 ? left.shift() : left[0];
fs.writeFileSync(file, JSON.stringify(left));
if (reply === 'down') { console.error('HTTP 502'); process.exit(1); }
const out = spawnSync('jq', ['-r', args[args.indexOf('--jq') + 1]], { input: JSON.stringify(reply), encoding: 'utf8' });
process.stdout.write(out.stdout); process.stderr.write(out.stderr); process.exit(out.status);
`);
  chmodSync(join(bin, 'gh'), 0o755);
  const done = spawnSync('bash', [join(here, script)], {
    cwd: dir, encoding: 'utf8',
    env: { ...process.env, PATH: `${bin}:${process.env.PATH}`, GITHUB_REPOSITORY: 'o/r', GATE_INTERVAL_SEC: '1', GATE_LIMIT_SEC: '2', ...env },
  });
  return { ...done, calls: readFileSync(join(bin, 'args.log'), 'utf8').trim().split('\n').filter(Boolean) };
}
const runs = (sha) => ({ workflow_runs: sha ? [{ head_sha: sha }] : [] });
const checks = (...list) => ({ check_runs: list.map(([status, conclusion, started_at = '2026-01-01T00:00:00Z']) => ({ status, conclusion, started_at })) });

test('a blocked push stays in the comparison range of the next deployment', () => {
  const { dir, git, commit } = repo();
  const deployed = commit('deployed', 'a');
  commit('blocked: backend and screen', 'content/x');
  commit('fix the screen test', 'portal-fe/y');
  const { status, stdout } = run('publish-base.sh', dir, [runs(deployed)]);
  assert.equal(status, 0);
  assert.equal(stdout.trim(), deployed);
  assert.deepEqual(git('diff', '--name-only', stdout.trim(), 'HEAD').split('\n'), ['content/x', 'portal-fe/y']);
});

test('rerunning an old publication after a newer one succeeded is refused', () => {
  const { dir, git, commit } = repo();
  const old = commit('old', 'a');
  const newer = commit('newer', 'b');
  git('checkout', '-q', old);
  const { status, stdout, stderr } = run('publish-base.sh', dir, [runs(newer)]);
  assert.equal(status, 1);
  assert.equal(stdout, '');
  assert.match(stderr, /이미 배포됐다/);
});

test('an unknown range stops instead of guessing', () => {
  const { dir, commit } = repo();
  commit('only', 'a');
  assert.equal(run('publish-base.sh', dir, [runs(null)]).status, 1);
  assert.notEqual(run('publish-base.sh', dir, ['down']).status, 0);
});

test('only a passed screen check lets the deployment continue', () => {
  const { dir, commit } = repo();
  commit('screen', 'portal-fe/y');
  assert.equal(run('await-frontend-gate.sh', dir, [checks(['completed', 'success'])]).status, 0);
  for (const conclusion of ['failure', 'cancelled', 'timed_out', 'skipped', 'neutral', 'action_required']) {
    const { status, stderr } = run('await-frontend-gate.sh', dir, [checks(['completed', conclusion])]);
    assert.equal(status, 1, conclusion);
    assert.match(stderr, new RegExp(conclusion));
  }
});

test('it waits for a running check, survives an API error and gives up at the limit', () => {
  const { dir, commit } = repo();
  commit('screen', 'portal-fe/y');
  const passed = run('await-frontend-gate.sh', dir, ['down', checks(['in_progress', null]), checks(['completed', 'success'])]);
  assert.equal(passed.status, 0);
  assert.equal(passed.calls.length, 3);
  assert.equal(run('await-frontend-gate.sh', dir, [checks()]).status, 1);
  assert.equal(run('await-frontend-gate.sh', dir, [checks(['queued', null])]).status, 1);
});

test('the latest attempt decides', () => {
  const { dir, commit } = repo();
  commit('screen', 'portal-fe/y');
  const first = ['completed', 'failure', '2026-01-01T00:00:00Z'];
  const again = ['completed', 'success', '2026-01-01T01:00:00Z'];
  assert.equal(run('await-frontend-gate.sh', dir, [checks(again, first)]).status, 0);
});

test('a tag bump commit uses the result of the commit below it', () => {
  const { dir, commit } = repo();
  const screen = commit('screen', 'portal-fe/y');
  commit('ci: bump 1 service image tag(s) to abc [skip ci]', 'k8s/tags');
  commit('ci: bump 2 service image tag(s) to def [skip ci]', 'k8s/tags');
  const { status, calls } = run('await-frontend-gate.sh', dir, [checks(['completed', 'success'])]);
  assert.equal(status, 0);
  assert.match(calls[0], new RegExp(`commits/${screen}/check-runs`));
});

test('the workflows still provide what the gate reads', () => {
  const ci = readFileSync(join(root, '.github/workflows/ci.yml'), 'utf8');
  const images = readFileSync(join(root, '.github/workflows/images.yml'), 'utf8');
  const name = readFileSync(join(here, 'await-frontend-gate.sh'), 'utf8').match(/^CHECK="([^"]+)"/m)[1];
  assert.match(ci, new RegExp(`frontend-gate:\\n    name: ${name.replace('+', '\\+')}\\n`));
  // main 의 앞 커밋 검사가 새 푸시에 취소되지 않는다
  assert.match(ci, /group: ci-\$\{\{ github\.event_name == 'pull_request' && github\.ref \|\| github\.sha \}\}/);
  const at = (text) => { assert.ok(images.includes(text), text); return images.indexOf(text); };
  assert.ok(at('run: scripts/ci/await-frontend-gate.sh') < at('- name: Update oci-arm manifest image tags'));
  assert.ok(at('scripts/ci/publish-base.sh') < at('- name: Classify first public game declarations'));
  assert.equal(images.split('steps.base.outputs.sha || github.event.before').length - 1, 2);
});

test('the previous portal-fe tag is the one deployed now, without the quotes YAML puts on number-like commits', () => {
  const workflow = readFileSync(join(root, '.github/workflows/images.yml'), 'utf8');
  const read = workflow.match(/^ *git fetch --quiet origin main\n *PREV_TAG=\$\(.+\)$/m)?.[0];
  assert.ok(read, 'images.yml 에서 직전 태그를 읽는 줄을 찾지 못했다');
  const manifest = 'k8s/overlays/oci-arm/kustomization.yaml';
  const entry = (name, tag) => `  - name: commerce/${name}\n    newName: r/${name}\n    newTag: ${tag}\n`;
  const images = (tag) => `images:\n${entry('place', '"1111111"')}${entry('portal-fe', tag)}${entry('search', '2222222')}`;
  for (const [written, tag] of [['5a1f215', '5a1f215'], ['"5435760"', '5435760'], ['"48079e9"', '48079e9']]) {
    const { dir, git, commit } = repo();
    const pushed = commit(images('0ld0ld0'), manifest);
    commit(images(written), manifest); // 이 커밋이 올라온 뒤 앞 배포가 태그를 올렸다
    git('checkout', '-q', '--detach', pushed);
    git('remote', 'add', 'origin', dir);
    assert.equal(execFileSync('bash', ['-euo', 'pipefail', '-c', `${read}\necho "$PREV_TAG"`], { cwd: dir, encoding: 'utf8' }).trim(), tag);
  }
});
