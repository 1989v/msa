#!/usr/bin/env bash
# 해시 자산(JS·CSS)의 미리 구운 br 사본 계약을 실제 nginx 로 확인한다.
#
# portal-fe/nginx.conf 를 이미지와 같은 방식(템플릿 + 기동 때 resolver 치환)으로 nginx:1.27-alpine 에 올리고,
# scripts/precompress-assets.mjs 가 만든 사본을 그대로 쓴다. 판정은 nginx 가 내놓은 헤더와,
# 받은 본문을 **응답이 말한 방식대로 풀어** 원본과 맞춰 본 결과로 한다.
#
#   ① br 을 받는 요청 → Content-Encoding: br, 풀면 원본과 같다, 종류는 JS·CSS 그대로, 캐시 헤더 유지, Vary 한 벌
#   ② gzip 만 받는 요청 → gzip, 풀면 원본과 같다 · 압축을 받지 않는 요청 → 원본 그대로
#   ③ 사본이 없는 파일 → br 을 받는 요청에도 원본(gzip)으로 돌아간다 — 404 아님
#   ④ 사본 주소(.br)를 직접 부르면 404 · `br;q=0` 은 br 로 주지 않는다
#   ⑤ JS·CSS 가 아닌 자산과 없는 파일은 전과 같다
#
# 회귀 주입은 설정 사본을 NGINX_CONF 로 넘겨서 한다 — 예: `.js.br` 블록의 `gzip off;` 를 지우면 ① 이 빨간불.
# 도커가 없으면 검사하지 못했다는 뜻으로 2 로 끝난다(통과로 세지 않는다).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NGINX_CONF="${NGINX_CONF:-$ROOT/nginx.conf}"
NGINX_IMAGE="${NGINX_IMAGE:-nginx:1.27-alpine}"

if ! docker info >/dev/null 2>&1; then
  echo "SKIP: 도커 데몬이 없어 nginx 계약을 검사하지 못했다" >&2
  exit 2
fi

ID="assetbr-$$-$RANDOM"
WORK="$(mktemp -d)"
cleanup() {
  docker rm -f "$ID" >/dev/null 2>&1 || true
  rm -rf "$WORK"
}
trap cleanup EXIT

mkdir -p "$WORK/html/assets" "$WORK/html/seo"
echo "<html><body>SPA-SHELL-MARKER</body></html>" >"$WORK/html/index.html"
# 설정이 include 하는 경로 허용 목록은 이미지와 같은 생성기로 만든다.
node --input-type=module -e '
  import { readFileSync, writeFileSync } from "node:fs";
  import { extractRoutes, nginxRouteMap, NOT_FOUND_HTML } from "'"$ROOT"'/scripts/spa-routes.mjs";
  writeFileSync(process.argv[1] + "/seo/spa-routes.conf", nginxRouteMap(extractRoutes(readFileSync("'"$ROOT"'/src/App.tsx", "utf8"))));
  writeFileSync(process.argv[1] + "/404.html", NOT_FOUND_HTML);
' "$WORK/html"
# 원본 둘은 **사본도** gzip_min_length(1024)를 넘게 만든다 — 사본이 그보다 작으면 nginx 가 gzip 을 걸지 않아
# 「사본을 한 번 더 압축한다」는 회귀가 보이지 않는다. 그래서 잘 줄지 않는 글자열을 섞는다.
# 그 밖에 사본 없이 둘 파일 하나, JS·CSS 가 아닌 자산 하나.
node -e '
  const { writeFileSync } = require("node:fs");
  const { createHash } = require("node:crypto");
  const dir = process.argv[1] + "/assets/";
  const noise = (seed) => Array.from({ length: 160 }, (_, i) => createHash("sha256").update(seed + i).digest("hex")).join("\n");
  writeFileSync(dir + "app-abc123.js", "export const drink = () => \"카페 음료 비교\";\n/*" + noise("js") + "*/\n");
  writeFileSync(dir + "app-abc123.css", ".cafe-card{display:grid;gap:8px}\n/*" + noise("css") + "*/\n");
  writeFileSync(dir + "plain-abc123.js", "export const plain = () => \"사본 없는 파일\";\n".repeat(120));
  writeFileSync(dir + "photo-abc123.svg", "<svg xmlns=\"http://www.w3.org/2000/svg\">" + "<g/>".repeat(400) + "</svg>");
' "$WORK/html"
node "$ROOT/scripts/precompress-assets.mjs" "$WORK/html/assets" >/dev/null
rm "$WORK/html/assets/plain-abc123.js.br"
for copy in app-abc123.js.br app-abc123.css.br; do
  if [ "$(wc -c <"$WORK/html/assets/$copy" | tr -d ' ')" -le 1024 ]; then echo "FAIL 검사 자료의 사본 $copy 가 1024B 이하라 이중 압축을 가를 수 없다" >&2; exit 1; fi
done
cp "$NGINX_CONF" "$WORK/default.conf.template"
chmod -R a+rwX "$WORK"

docker run -d --name "$ID" -p 127.0.0.1::80 \
  -e NGINX_ENTRYPOINT_LOCAL_RESOLVERS=1 -e NGINX_ENVSUBST_FILTER=NGINX_LOCAL_RESOLVERS \
  -v "$WORK/default.conf.template:/etc/nginx/templates/default.conf.template:ro" \
  -v "$WORK/html:/usr/share/nginx/html:ro" "$NGINX_IMAGE" >/dev/null

PORT="$(docker port "$ID" 80/tcp | head -1 | sed 's/.*://')"
BASE="http://127.0.0.1:$PORT"
UP=0
for _ in $(seq 1 50); do
  if curl -s -o /dev/null "$BASE/"; then UP=1; break; fi
  sleep 0.2
done
if [ "$UP" -ne 1 ]; then
  echo "FAIL nginx 가 뜨지 않았다:" >&2
  docker logs "$ID" 2>&1 | tail -5 >&2
  exit 1
fi

FAIL=0
pass() { echo "  ok   $1"; }
fail() { echo "  FAIL $1" >&2; FAIL=1; }
check() { if [ "$2" = "$3" ]; then pass "$1"; else fail "$1 — 기대 [$3] 실제 [$2]"; fi; }

# 본문은 받은 바이트 그대로 둔다(curl 이 풀지 않게 --compressed 를 쓰지 않는다). 상태 코드만 돌려준다.
fetch() { # path accept-encoding
  curl -s -o "$WORK/body" -D "$WORK/headers" -w '%{http_code}' -H "Host: rank.1989v.com" -H "Accept-Encoding: $2" "$BASE$1"
}
header_values() { grep -i "^$1:" "$WORK/headers" | sed 's/^[^:]*:[[:space:]]*//' | tr -d '\r' | paste -sd'|' -; }
# 응답이 말한 Content-Encoding 대로 풀어 원본과 같은지 본다.
decoded_equals() { # original-file
  node -e '
    const { readFileSync } = require("node:fs");
    const zlib = require("node:zlib");
    const [body, original, encoding] = process.argv.slice(1);
    const raw = readFileSync(body);
    const decode = { br: zlib.brotliDecompressSync, gzip: zlib.gunzipSync, "": (b) => b }[encoding];
    let out;
    try { out = decode(raw); } catch { process.stdout.write("풀리지 않음"); process.exit(0); }
    process.stdout.write(out.equals(readFileSync(original)) ? "같음" : "다름");
  ' "$WORK/body" "$1" "$(header_values Content-Encoding)"
}

echo "nginx 해시 자산 br 사본 계약 — $(basename "$NGINX_CONF")"

for pair in "app-abc123.js application/javascript" "app-abc123.css text/css"; do
  file="${pair% *}"; type="${pair#* }"
  echo "① br 을 받는 요청 — $file"
  check "상태 200" "$(fetch "/assets/$file" "gzip, deflate, br, zstd")" 200
  check "Content-Encoding br" "$(header_values Content-Encoding)" br
  check "풀면 원본과 같다" "$(decoded_equals "$WORK/html/assets/$file")" 같음
  check "Content-Type" "$(header_values Content-Type)" "$type"
  check "Cache-Control" "$(header_values Cache-Control)" "max-age=31536000|public, immutable"
  check "Vary 한 벌" "$(header_values Vary)" "Accept-Encoding"
  check "보낸 크기 = 사본 크기" "$(wc -c <"$WORK/body" | tr -d ' ')" "$(wc -c <"$WORK/html/assets/$file.br" | tr -d ' ')"

  echo "② gzip 만 받거나 압축을 받지 않는 요청 — $file"
  check "gzip: 상태 200" "$(fetch "/assets/$file" "gzip")" 200
  check "gzip: Content-Encoding gzip" "$(header_values Content-Encoding)" gzip
  check "gzip: 풀면 원본과 같다" "$(decoded_equals "$WORK/html/assets/$file")" 같음
  check "gzip: Content-Type" "$(header_values Content-Type)" "$type"
  check "gzip: Vary 한 벌" "$(header_values Vary)" "Accept-Encoding"
  check "identity: 상태 200" "$(fetch "/assets/$file" "identity")" 200
  check "identity: Content-Encoding 없음" "$(header_values Content-Encoding)" ""
  check "identity: 원본 그대로" "$(decoded_equals "$WORK/html/assets/$file")" 같음
  check "identity: Vary 한 벌" "$(header_values Vary)" "Accept-Encoding"
done

echo "③ 사본이 없는 파일"
check "상태 200" "$(fetch "/assets/plain-abc123.js" "br, gzip")" 200
check "원본을 gzip 으로" "$(header_values Content-Encoding)" gzip
check "풀면 원본과 같다" "$(decoded_equals "$WORK/html/assets/plain-abc123.js")" 같음
check "Content-Type" "$(header_values Content-Type)" "application/javascript"
check "Cache-Control" "$(header_values Cache-Control)" "max-age=31536000|public, immutable"
check "br 만 받는 요청에는 원본 그대로" "$(fetch "/assets/plain-abc123.js" "br"; echo ":$(header_values Content-Encoding):$(decoded_equals "$WORK/html/assets/plain-abc123.js")")" "200::같음"

echo "④ 사본 주소 직접 요청 · br 거절"
check ".js.br 직접 요청 404" "$(fetch "/assets/app-abc123.js.br" "br")" 404
check ".css.br 직접 요청 404" "$(fetch "/assets/app-abc123.css.br" "br")" 404
check "br;q=0 상태 200" "$(fetch "/assets/app-abc123.js" "br;q=0, gzip")" 200
check "br;q=0 은 gzip 으로" "$(header_values Content-Encoding)" gzip
check "br 로 시작하지만 다른 이름(brotli-x)은 br 아님" "$(fetch "/assets/app-abc123.js" "brx, gzip" >/dev/null; header_values Content-Encoding)" gzip

echo "⑤ 다른 자산 · 없는 파일"
check "svg 상태 200" "$(fetch "/assets/photo-abc123.svg" "br, gzip")" 200
check "svg 는 전과 같이 gzip" "$(header_values Content-Encoding)" gzip
check "svg Cache-Control" "$(header_values Cache-Control)" "max-age=31536000|public, immutable"
check "없는 JS 404" "$(fetch "/assets/missing-abc123.js" "br, gzip")" 404
check "없는 JS (br 없음) 404" "$(fetch "/assets/missing-abc123.js" "gzip")" 404

if [ "$FAIL" -ne 0 ]; then
  echo "FAILED" >&2
  exit 1
fi
echo "PASSED"
