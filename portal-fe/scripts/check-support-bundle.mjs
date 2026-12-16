import { readdir, readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

// ADR-0063: operator support code must never ship from the public portal.
const assets = resolve(fileURLToPath(new URL('../dist/assets/', import.meta.url)));
const files = (await readdir(assets)).filter(file => /\.(js|css)$/.test(file));
if (!files.some(file => file.startsWith('SupportPage-') && file.endsWith('.js'))) {
  throw new Error('Missing production support chunk');
}
const forbidden = /\/api\/v1\/admin\/support|AccountPermissions|GrantControls|ReplyControls|support-admin|support-permissions|계정별 권한|자동 수정 검토 허용|답변 공개하기|운영자 검토/;
for (const file of files) {
  if (forbidden.test(await readFile(resolve(assets, file), 'utf8'))) {
    throw new Error(`Administrator support code in public production asset: ${file}`);
  }
}
console.log(`[support-bundle] ${files.length} production assets checked; no administrator support code`);
