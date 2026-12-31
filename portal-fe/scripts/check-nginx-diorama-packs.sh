#!/bin/sh
# Serves the model packs with the real nginx.conf and checks what a browser would receive.
# usage: scripts/check-nginx-diorama-packs.sh   (needs docker)
set -eu
cd "$(dirname "$0")/.."
name=$(basename "$(ls public/dioramas/packs/base-*.dio.bin | head -1)"); ground=$(basename "$(ls public/dioramas/packs/ground-*.avif | head -1)")
out=$(mktemp -d); mkdir "$out/seo"; echo 'map $uri $spa_route_allowed { default 1; }' > "$out/seo/spa-routes.conf"
id=$(docker run -d -p 127.0.0.1::80 -e NGINX_ENTRYPOINT_LOCAL_RESOLVERS=1 -e NGINX_ENVSUBST_FILTER=NGINX_LOCAL_RESOLVERS \
  -v "${NGINX_CONF:-$PWD/nginx.conf}:/etc/nginx/templates/default.conf.template:ro" -v "$out/seo:/usr/share/nginx/html/seo:ro" -v "$PWD/public/dioramas:/usr/share/nginx/html/dioramas:ro" nginx:1.27-alpine)
trap 'docker rm -f "$id" >/dev/null' EXIT
sleep 2; port=$(docker port "$id" 80/tcp | head -1 | sed 's/.*://'); url="http://127.0.0.1:$port/dioramas/packs"
head_of() { curl -s -D - -o "$2" -H 'Accept-Encoding: gzip, br' "$1" | tr -d '\r'; }
h=$(head_of "$url/$name" "$out/a")
echo "$h" | grep -qi '^HTTP/1.1 200' && echo "$h" | grep -qix 'content-encoding: br' && echo "$h" | grep -qi 'immutable' || { echo "FAIL headers: $h"; exit 1; }
cmp "$out/a" "public/dioramas/packs/$name" || { echo 'FAIL: bytes were recompressed'; exit 1; }
node -e 'const fs=require("fs");fs.writeFileSync(process.argv[2],require("zlib").brotliDecompressSync(fs.readFileSync(process.argv[1])))' "$out/a" "$out/b"; [ "$(head -c 4 "$out/b")" = DIO4 ] || { echo 'FAIL: does not inflate to a pack'; exit 1; }
head_of "$url/$ground" "$out/c" | grep -qi '^content-type: image/avif' || { echo 'FAIL: ground type'; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' "$url/base-none.000000000000.dio.bin")" = 404 ] || { echo 'FAIL: missing pack is not 404'; exit 1; }
[ "$(curl -s -o /dev/null -w '%{http_code}' "$url/anything.txt")" = 404 ] || { echo 'FAIL: unknown name is not 404'; exit 1; }
echo "PASS $name: $(wc -c < "$out/a" | tr -d ' ') bytes sent as stored, $(wc -c < "$out/b" | tr -d ' ') after inflating"
