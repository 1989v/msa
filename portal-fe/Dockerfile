FROM node:24-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json ./
COPY vendor ./vendor
# 락파일을 **쓴다**. 지우고 `npm install` 을 돌리면 캐럿 범위(`^19.2.4`)를 매 빌드마다
# 다시 풀어, 레포가 한 글자도 안 바뀌어도 업스트림이 새 버전을 내는 순간 빌드가 깨진다.
# 실제로 react 19.3.0 이 게시되자 `@react-three/fiber` 의 peer 상한(`<19.3`)에 걸려
# 이미지 빌드가 통째로 멈췄다 (2026-09-09). 그때 레포의 락파일은 19.2.4 로 이미
# 정확히 고정돼 있었다 — 지우지만 않았으면 아무 일도 없었다.
#
# `npm ci` 는 CI 의 테스트 게이트(`ci.yml`)와 같은 명령이라 두 곳의 해석이 갈리지 않는다.
RUN npm ci --no-audit --no-fund
COPY . .
# Proven new slugs from the old/new pinned games revisions; local builds default to no bootstrap.
ARG GAME_FIRST_PUBLICATIONS="[]"
ENV GAME_FIRST_PUBLICATIONS=$GAME_FIRST_PUBLICATIONS
# OAuth client_id 는 브라우저에 노출되는 공개값이지만 값은 레포에 두지 않고 CI 가 넘긴다.
# 미주입이면 빈 문자열이 되어 로그인 버튼이 동작하지 않는다.
ARG VITE_GOOGLE_CLIENT_ID=""
ENV VITE_GOOGLE_CLIENT_ID=$VITE_GOOGLE_CLIENT_ID
# 카카오도 같은 공개값이다. 이 줄이 없어 지금까지 client_id 가 빈 문자열로 빌드됐고
# 카카오 로그인이 KOE101(앱 관리자 설정 오류)로 막혀 있었다 — 컨테이너 빌드 전체에서.
ARG VITE_KAKAO_CLIENT_ID=""
ENV VITE_KAKAO_CLIENT_ID=$VITE_KAKAO_CLIENT_ID
# portal-fe = MSA root 진입점. ingress 가 / catch-all 로 받고,
# /api/* 는 별도 ingress rule 이 gateway 로 라우팅.
# axios baseURL = "" → relative path 로 같은 origin 의 /api/... 호출.
ENV VITE_API_URL=""
# 타입체크를 켠다. 진짜 게이트는 CI(frontend-gate)이고 여기는 마지막 방어선이다 —
# 이미지가 타입 깨진 코드로 구워지는 것을 막는다.
#
# 예전에 ForceGraph3D.tsx 오류 때문에 껐다가 그대로 남아 있었고, 그 사이 import 하나가
# 빠진 채 배포까지 갔다(2026-08-28 플레이 버튼). 그 오류는 이미 사라졌다 — 껐던 이유는
# 시간이 지나면 없어지지만 꺼진 게이트는 남는다.
#
# `--noEmit` 이 아니라 `-b` 인 이유: tsconfig.json 이 `files: []` 인 솔루션 파일이라
# `tsc --noEmit` 은 0개 파일을 검사하고 통과한다 — 위에 적은 사고를 그대로 다시 통과시켰다.
#
# 프리렌더는 공개 게임 API 를 읽어 SEO 정적 페이지를 찍는다 — 실패해도 빌드는 통과한다.
#
# 렌더는 tsc 보다 먼저 — 생성물(src/pages/tech/generated/)은 커밋하지 않아 없으면 tsc 가 TS2307 로 선다.
# 빌드 매니페스트(dist/.vite)는 프리렌더가 청크 이름을 읽는 데만 쓴다 — 서빙물에 남기지 않는다.
RUN node scripts/render-content.mjs && npx tsc -b --force && npx vite build --base / && node scripts/check-support-bundle.mjs
# 빌드 커밋은 화면 코드를 다 만든 뒤에 선언한다 — ARG 는 선언 이후 줄에만 보인다. 코드에 들어가면 안 고친 파일까지
# 배포마다 이름이 바뀐다(ADR-0122). 프리렌더가 index.html 을 틀로 쓰므로 그 앞에서 찍는다.
ARG GIT_SHA="dev"
RUN sed -i "s#\(<meta name=\"build-commit\" content=\"\)dev\"#\1${GIT_SHA}\"#" dist/index.html \
 && grep -q "<meta name=\"build-commit\" content=\"${GIT_SHA}\"" dist/index.html \
 && node scripts/spa-routes.mjs && node scripts/prerender-seo.mjs && rm -rf dist/.vite
# 게임 JS minify — 서빙물에서 원문 가독성 제거 (소스맵 미발행). 인라인 스크립트 HTML 게임은
# 55종 일괄 회귀 위험 대비 이득이 작아 제외 — 수익 티어(다중 파일) 게임과 공용 lib 만.
# Unity 산출물(Build/)은 제외한다 — 엔진이 낸 코드라 이미 최소화돼 있고, 5MB 짜리를
# 다시 파싱하면 이미지 빌드만 길어진다. .gz 는 애초에 -name '*.js' 에 안 걸린다.
RUN find dist/games -name '*.js' -type f -not -path '*/Build/*' | while read f; do \
      node_modules/.bin/esbuild "$f" --minify --charset=utf8 --outfile="$f" --allow-overwrite --log-level=error || exit 1; \
    done
# 공용 lib 참조에 빌드 지문을 찍는다. 게임 자산은 파일명에 해시가 없어 URL 이 고정인데,
# Cloudflare 가 오리진의 no-cache 를 자기 Browser Cache TTL(4h)로 덮어써서 배포해도
# 기존 방문자는 최대 4시간 동안 구버전 lib 를 계속 썼다. 게임 HTML 은 no-cache 가 지켜지므로
# (cf-cache-status: DYNAMIC) 참조 URL 만 바뀌면 그 즉시 새 파일을 받는다.
# 이미 ?v=N 이 손으로 붙어 있는 참조가 섞여 있으므로(keys/platform/rank) 먼저 그것부터 갈아친다.
RUN find dist/games -name '*.html' -type f -exec \
      sed -i -e "s#\(\.\./lib/[a-z0-9_.-]*\)?v=[^\"]*\"#\1?v=${GIT_SHA}\"#g" \
             -e "s#\(\.\./lib/[a-z0-9_-]*\.js\)\"#\1?v=${GIT_SHA}\"#g" \
             -e "s#\(\.\./lib/[a-z0-9_-]*\.css\)\"#\1?v=${GIT_SHA}\"#g" {} + \
 && grep -q 'lib/touch\.js?v=' dist/games/overworld-quest/index.html
# 산출물 HTML 주석 제거 — 반드시 마지막이다. index.html 주석은 미니파이 대상이 아니라
# 내부 설계 메모가 그대로 배포된다. 프리렌더의 seo 마커 교체와 위 sed 가 끝난 뒤 돈다.
RUN node scripts/strip-html-comments.mjs
# 직전 이미지의 해시 자산을 최근 릴리스 몇 개 몫만 합친다 — 배포 순간 옛 파일이 사라지면 5분 캐시된 셸,
# 롤링 중 섞인 파드, 배포 전에 열어 둔 탭이 404 를 받는다. CI 가 직전 이미지에서 .prev-release/ 로 풀어 둔다
# (없으면 이번 것만 남긴다). 목록은 서빙 루트 밖에 둔다.
RUN node scripts/retain-assets.mjs .prev-release dist/assets dist-releases "${GIT_SHA}" && node scripts/check-support-bundle.mjs
# 합쳐진 자산 전부에 br 사본을 만든다. 직전 릴리스 몫은 그 이미지의 사본을 가져다 쓴다(없으면 새로 압축한다).
RUN node --test scripts/precompress-assets.test.mjs && node scripts/precompress-assets.mjs dist/assets .prev-release/assets

# 안 바뀌는 큰 파일을 묶음별로 떼어 화면만 바뀐 빌드가 같은 레이어를 다시 쓰게 한다 (ADR-0122).
# dist 를 고치는 단계는 모두 이 앞에 둔다.
RUN node --test scripts/split-static-layers.test.mjs && node scripts/split-static-layers.mjs dist /static-layers dist-releases

FROM nginx:1.27-alpine
COPY --from=builder /static-layers/diorama-regional /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-00 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-01 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-02 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-03 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-04 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-05 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-06 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-07 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-08 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-09 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-10 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-11 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-12 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-13 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-14 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-15 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-16 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-17 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-18 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-19 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-20 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-21 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-22 /usr/share/nginx/html
COPY --from=builder /static-layers/diorama-packs-23 /usr/share/nginx/html
COPY --from=builder /static-layers/dioramas /usr/share/nginx/html
COPY --from=builder /static-layers/place-osm /usr/share/nginx/html
COPY --from=builder /static-layers/travel-national /usr/share/nginx/html
COPY --from=builder /static-layers/games-archer-keep /usr/share/nginx/html
COPY --from=builder /static-layers/games-arena-real /usr/share/nginx/html
COPY --from=builder /static-layers/games-deep-night /usr/share/nginx/html
COPY --from=builder /static-layers/games-duel-defense /usr/share/nginx/html
COPY --from=builder /static-layers/games-infinity-step /usr/share/nginx/html
COPY --from=builder /static-layers/games-ranger-outpost /usr/share/nginx/html
COPY --from=builder /static-layers/games-sheath-watch /usr/share/nginx/html
COPY --from=builder /static-layers/games-sword-and-talisman /usr/share/nginx/html
COPY --from=builder /static-layers/games-twin-banner-defense /usr/share/nginx/html
COPY --from=builder /static-layers/games-rest-0 /usr/share/nginx/html
COPY --from=builder /static-layers/games-rest-1 /usr/share/nginx/html
COPY --from=builder /static-layers/games-rest-2 /usr/share/nginx/html
COPY --from=builder /static-layers/games-rest-3 /usr/share/nginx/html
COPY --from=builder /static-layers/games-rest-4 /usr/share/nginx/html
COPY --from=builder /static-layers/games-rest-5 /usr/share/nginx/html
COPY --from=builder /static-layers/games-code /usr/share/nginx/html
COPY --from=builder /static-layers/fonts /usr/share/nginx/html
COPY --from=builder /static-layers/place-visit /usr/share/nginx/html
COPY --from=builder /static-layers/destination-stories /usr/share/nginx/html
COPY --from=builder /static-layers/place-courses /usr/share/nginx/html
COPY --from=builder /static-layers/images /usr/share/nginx/html
COPY --from=builder /static-layers/assets-media /usr/share/nginx/html
COPY --from=builder /static-layers/assets-release-0 /usr/share/nginx/html
COPY --from=builder /static-layers/assets-release-1 /usr/share/nginx/html
COPY --from=builder /static-layers/assets-release-2 /usr/share/nginx/html
COPY --from=builder /static-layers/assets-release-3 /usr/share/nginx/html
COPY --from=builder /static-layers/assets-release-4 /usr/share/nginx/html
COPY --from=builder /static-layers/assets-release-5 /usr/share/nginx/html
COPY --from=builder /static-layers/assets-release-6 /usr/share/nginx/html
COPY --from=builder /static-layers/assets-release-7 /usr/share/nginx/html
COPY --from=builder /static-layers/assets-release-8 /usr/share/nginx/html
COPY --from=builder /static-layers/assets-release-9 /usr/share/nginx/html
COPY --from=builder /app/dist /usr/share/nginx/html
COPY --from=builder /app/dist-releases /usr/share/nginx/asset-releases
# 설정은 템플릿으로 넣는다. 관광지 서버 렌더 프록시는 search 이름을 요청 때 풀어서 resolver
# 주소가 필요한데, 클러스터 DNS 주소는 클러스터마다 달라 기동 때 /etc/resolv.conf 에서 읽는다
# (이미지 엔트리포인트의 15-local-resolvers → 20-envsubst). 치환 대상은 그 변수 하나로 좁힌다 —
# 안 좁히면 환경 변수와 이름이 겹치는 nginx 변수까지 바뀐다.
ENV NGINX_ENTRYPOINT_LOCAL_RESOLVERS=1 \
    NGINX_ENVSUBST_FILTER=NGINX_LOCAL_RESOLVERS
COPY nginx.conf /etc/nginx/templates/default.conf.template
# IndexNow 키 파일 — 키가 32자 소문자 hex 일 때만 conf.d/indexnow/ 에 location 조각을 쓴다(20-envsubst 보다 먼저).
# 실행 비트가 없으면 엔트리포인트가 오류 없이 건너뛰어 키 파일만 조용히 빠지므로 권한을 COPY 에서 정한다.
COPY --chmod=0755 docker-entrypoint.d/15-indexnow-key.sh /docker-entrypoint.d/
RUN mkdir -p /etc/nginx/conf.d/indexnow
EXPOSE 80
