# CLAUDE.md — Commerce Platform (MSA)

**On conflict**: CLAUDE.md wins over plugin/skill defaults.

---

## Commands

```bash
# 최초 1회 — git 훅 활성화 (클론 직후에는 훅이 하나도 안 깔려 있다)
scripts/install-hooks.sh                                # .githooks/ 를 core.hooksPath 로

# Build
./gradlew build                                         # 전체 빌드
./gradlew :{host}:app:build                             # 파드 단위 빌드 — account·atlas·commerce·content·engagement·sideapp, 독립 앱은 auth·analytics·search
./gradlew :{service}:feature:build                      # 접힌 도메인 하나만 빌드
./gradlew :{service}:domain:test                        # 도메인 테스트 (Spring context 없음)
./gradlew jibBuildTar                                   # JVM 서비스 이미지 tar 생성 (Phase 2)

# Local deployment (k3d / k3s-lite)
kubectl apply -k k8s/overlays/k3s-lite                  # 인프라 + 서비스 + overlay 일괄
scripts/image-import.sh --all                           # jibBuildTar 산출물(JVM)을 k3d/kind로 로드
scripts/image-import.sh --fe                            # FE 5종 docker build + 클러스터 로드
scripts/image-import.sh --all-images                    # 위 둘을 한 방에 (jib + FE)

# Production deployment (managed K8s)
# 선행: Operator/Helm 설치 + SealedSecret 3종 (k8s/infra/prod/sealed-secrets/README.md)
kubectl apply -k k8s/infra/prod                         # Operator CR + DB/계정 init Job
kubectl apply -k k8s/overlays/prod-k8s                  # 서비스 + HPA + PDB + TLS + DB 비밀번호 주입
```

예전 `docker compose` 구성은 `backup/docker-compose-snapshot` 브랜치에만 있다.

---

## Architecture (Clean Architecture + MSA)

- 의존성 방향: 항상 안쪽 (Domain ← Application ← Infrastructure/Presentation)
- Domain 레이어: 프레임워크 의존 금지
- 서비스 간 DB 공유 금지, cross-reference 금지 (API 호출만)
- 구조 변경 시 ADR 필수 → `docs/adr/`
- 상세 → `docs/architecture/00.clean-architecture.md`

---

## Key Conventions (상세는 docs/ 참조)

- **서비스 공통 기준 (화면·기능을 정할 때 먼저 대조)**: 서비스를 새로 만들거나 개편할 때 첫 질문은 **「사용자가 왜 내일도 이 사이트에 들어와야 하는가」** 다. 접근성(들어오자마자 바로 이용)·재방문(매일 새로운 재미와 발견)·체류 경험(짧게 이용해도 만족)·모바일(이동 중에도 편리)·수익화(콘텐츠와 조화를 이루는 광고)·지속성(운영자가 관리하기 쉬운 구조) 여섯 기준의 답을 스펙 첫 절에 적는다. **서비스마다 방문 이유는 달라야 한다** — 게임은 직접 플레이하는 재미, 관광은 새로운 장소를 발견하는 재미. 답하지 못한 기준은 「아직 없다」고 적는다 → `docs/product/service-principles.md`
- **모듈 구조 & 패키지** → `docs/architecture/module-structure.md`
- **레이어 구조 표준 (ADR-0083)**: UseCase **인터페이스** + Outbound Port(`application/{entity}/port`) + Adapter(`infrastructure`), **디렉토리 == 패키지**, application 은 infrastructure 를 import 하지 않는다 → `docs/conventions/package-structure.md`. 견본은 `inventory/feature`. **폴드(`:feature`)는 배포 형태이지 레이어 면제가 아니다** — 가장 최근 세 도메인(blog·deal·ranking)이 JpaRepository 를 서비스에 직접 주입한 채 리뷰를 통과했다. 정리 순서는 `docs/plans/2026-08-26-layer-structure-alignment.md`
- **신규 도메인 체크리스트**: ADR → **파드 배분** → 모듈 골격 → 레이어 → 호스트 폴드 3곳+1줄 → 스키마 → 메시징 → 외부 호출 → 노출 → 테스트 → 문서 → 검증 4줄 → `docs/standards/new-domain-checklist.md`.
  **새 도메인은 새 파드를 만들지 않는다** — 성격 축(커머스·노출·총람·사람·실험·사이드앱)으로 기존 호스트 하나에 `:feature` 로 접는다 (ADR-0093 §1). 새 `:app` 은 빌드 게이트 `verifyPodTopology` 가 막고, 통과시키려면 승인 목록과 ADR 을 함께 고쳐야 한다
- **테스트**: Kotest BehaviorSpec + MockK → `docs/standards/test-rules.md`
- **Kafka 토픽** → `docs/architecture/kafka-convention.md`
- **API 응답 포맷**: `ApiResponse<T>` → `docs/architecture/api-response.md`
- **Common 기능 로드**: Auto-Configuration (`kgd.common.*`) → `docs/architecture/common-features.md`
- **코드 생성 컨벤션**: 네이밍, DI 방향, 도메인 패턴 → `docs/conventions/code-convention.md`
- **Kotlin 코드 스타일 & 리팩터링**: 관용구, null/불변, 애너테이션 순서, 코드 스멜 렌즈, behavior-preserving 정리 → `docs/conventions/kotlin-style.md`
- **설계 판정 원칙**: KISS·YAGNI·DRY·Rule of Three·조기 최적화 금지·Occam 동점 처리, 그리고
  **최소 수정(Minimal Diff)이 기본값** → `docs/conventions/kotlin-style.md` §1·§1.1.
  **보이스카우트 규칙은 "발견 → 보고"까지다** — 태스크와 무관한 스멜은 고치지 말고 무엇을·왜 고쳐야
  하는지 보고하고 **진행 여부를 묻는다**. 승인 없이 손대면 diff 가 두 이유를 섞어 되돌릴 수 없다
  (예외: 안 고치면 작업이 성립하지 않는 것 — 컴파일 실패·게이트 위반)
- **JPA 영속성 컨벤션**: enum STRING, FK-as-ID / 연관관계 정책, Flyway+validate, Querydsl 조회 → `docs/conventions/jpa-persistence.md`
- **멱등성 패턴**: Kafka Consumer 중복 처리 방어 → `docs/conventions/idempotent-consumer.md` (실천 가이드, ADR-0012/0029)
- **장애 대비 전략**: CircuitBreaker, DLQ, Rate Limiting, CQRS → `docs/adr/ADR-0015-resilience-strategy.md`
- **백업/복구**: **운영(oci-arm)은 `k8s/base/db-backup/` 의 MySQL 논리 백업이 전부다** — 매일 03:00 UTC mysqldump + zstd(복구에는 덤프와 임베딩 파일 둘이 필요하다), 보관 7일, RPO 24시간. `local-path` 라 백업 PVC 가 데이터와 같은 디스크에 놓이므로 **덤프 후 OCI Object Storage(`msa-db-backup`)로 한 부 더 올린다** — PAR 쓰기 전용 + `Content-MD5` 서버 대조(2026-09-13~). 버킷 사본은 수명 주기 규칙이 2일 뒤 지운다 — **무료 10 GiB·월을 이미지 저장소(OCIR)와 합산해 쓰므로** 규칙이 빠지면 덤프가 쌓여 과금된다(규칙 유무는 `oci os object-lifecycle-policy get` 으로 본다). 이미지 쪽은 CI 정리 단계가 8 GiB 를 넘으면 잡을 실패시켜 알린다(`ocir-prune.py --budget-gib`). **PAR 만료 2027-09-13** 이고 만료되면 업로드가 404 로 죽으므로 Job 이 실패하게 해 뒀다 — 만료를 방치하면 로컬 사본만 쌓이면서 오프노드가 있다고 믿게 된다. 단일 AD 리전이라 **리전 손실은 여전히 못 막는다**. 복구 시 `--default-character-set=utf8mb4` 필수 (빼면 한글이 깨진 채 행 수만 맞는다) → `k8s/base/db-backup/README.md`. XtraBackup + Binlog PITR(RPO ~0)는 `docker/backup/` · `k8s/infra/prod/backup/` 에 있는 **설계안이고 운영에 배선돼 있지 않다** — 2026-09-12 확인
- **K8s 전환**: 배포 모드 이원화, Eureka 제거, Jib → `docs/adr/ADR-0019-k8s-migration.md`
- **외부 데이터 연동 3규칙**: ① 원천 필드는 **전부** 적재 — 지금 안 써도 컬럼으로 남긴다(원천 호출은 일일 한도 자원이라 다시 받으려면 그 한도를 또 쓴다) ② 가공은 원천을 덮지 않고 **파생 컬럼**으로 ③ 전체 동기화 경로의 필드 목록도 함께 갱신(안 하면 다음 배치가 새 컬럼을 지운다) → `docs/architecture/data-sources.md` §0
- **원천 데이터 대장 (외부 데이터를 붙이면 필수 갱신)**: 출처·라이선스·키 필요 여부·받는 방법 → `docs/architecture/data-sources.md`. 출처표시 의무가 있는 것(GeoNames CC BY 4.0, TourAPI 공공누리, 참가격 KOGL 제1유형)이 섞여 있어 **코드에만 있고 대장에 없으면 없는 것으로 친다**
- **블로그 글 작성**: 문체는 정보 전달 기준 — 산문 물음표·1인칭·수사 도입어 금지, 한 문장 100자·한 문단 3문장 이하 → `docs/conventions/blog-writing.md`. **결론 요약 표를 첫 h2 앞에 두고, 판올림 이력·시도와 실패·의사결정 서술은 본문에서 뺀다** — 그건 릴리스 노트·커밋·ADR 의 몫이고, 옵시디언 노트를 그대로 옮기면 딸려 온다(F7·F8 이 잡는다). 작성부터 DB 반영까지는 **`blog-post` 스킬**이 순서를 갖고 있다. **본문 원본이 DB 라 빌드가 못 잡는다** — 발행 전 `scripts/lint-blog-post.py draft.md` 가 유일한 게이트고, 한글은 hex(`CONVERT(0x… USING utf8mb4)`)로 넣는다(리터럴은 조용히 이중 인코딩)
- **블로그 다이어그램**: ` ```mermaid ` 펜스로 쓰면 `fencesvg` 가 그린다(5종: flowchart·sequence·ER·state·class, `%% caption:` 필수). 손으로 그릴 때는 본문에 **인라인 SVG**, 캡션은 그 밖의 마크다운 한 줄 → `docs/conventions/blog-diagram.md` (스킬 `/blog-diagram`, 판단 기준은 내장 `artifact-diagramming`). **이미지 파일로 넣지 않는다** — 사이트 테마가 쿠키 토글이라 `<img>` 안의 SVG 는 OS 설정만 따라가 토글과 어긋난다. SVG 안에 **빈 줄을 두면 안 된다**(CommonMark 가 거기서 HTML 블록을 끊어 뒷부분이 문단으로 파싱되고 속성이 sanitize 에 날아간다). `<style>`·`<use>` 는 지워지므로 색은 `currentColor` + 토큰 하나로 쓴다
- **FE 디자인 가드레일**: AI slop 방지, 타이포/색상/레이아웃/모션/접근성 → `docs/conventions/frontend-design.md`
- **화면 문구**: 사람이 읽는 한국어(버튼·빈 상태·오류·aria-label·SEO·DB 전시 문구)는 쓰기 전에 그 버튼·상태가 하는 일을 코드에서 확인하고 방문자의 말로 쓴다 — 직역(skin→표피)·작업 용어(판·병풍)·구현 설명을 화면에 내보내지 않는다 → `docs/conventions/ui-copy.md`. **`node portal-fe/scripts/lint-ui-copy.mjs` 가 게이트**고 vitest(`uiCopy.test.ts`)가 CI 에서 막는다. 게이트는 문자열만 본다 — 「누르면 일어나는 일과 문구가 같은가」는 규약의 표와 동작 테스트 몫이다. 서브에이전트·Codex 에 화면 작업을 맡길 때는 이 경로를 지시문에 넣는다(그쪽은 `ko-humanizer` 스킬을 못 탄다)
- **뽑기 장치 (2026-12-06 개정)**: "뽑기"(무작위 하나)는 서비스마다 장치가 다르다 — 관광은 주사위 보드, 게임은 캡슐 기계, 쇼핑은 선물 상자(`components/draw`), 블로그는 카드 디스펜서. 게임·쇼핑·블로그는 지금 건 목록에서 뽑고, **관광은 주사위를 두 번 굴린다** — 전국 시도 판에서 지역을 정하고, 그 지역의 관광지 판에서 한 곳을 정한다. **둘째 판의 칸은 뒤집어 둔다**(`faceDown`) — 놓인 곳이 미리 보이면 굴리기 전에 결과를 다 본 셈이 된다. 쇼핑·블로그는 첫 화면에 패널로 펼쳐 두고(`DrawPanel`·`PickPanel`), **관광과 게임은 첫 화면을 차지하지 않게 줄여 둔다** — 관광 허브는 목록 맨 위에 접어 둔 한 줄(`PlaceDrawFold`, 누르면 그 자리에 보드가 펼쳐진다), 게임은 홈(`/`)에서도 목록(`/games`)에서도 인기·추천 줄 아래 낮은 띠(`compact`)다. **메인은 뽑기 단추 셋(관광지·게임·글)을 한 줄에 두고, 누른 것의 장치를 바로 아래에 펼친다** — 시트를 열지 않고, 목록도 누를 때 부른다(2026-12-07 메인 시안). **상품 뽑기는 메인에 두지 않는다** — 경품에 당첨된 것처럼 읽힌다(쇼핑 화면에는 있다). **장치와 풍경의 색은 그림 색(`--art-*`)만 쓰고 정경마다 값을 따로 둔다** — 놀이 색을 어두운 바탕에 섞으면 검붉게 가라앉는다. **그림은 운영자가 준 시안에서 잘라 쓰거나 새로 그린다** — 캡슐 기계·게임 홈의 그림·메인의 히어로 풍경(밝은 정경)과 뽑기 단추 그림은 시안의 그림이고(`portal-fe/src/assets/art/`), 칸에 실제 이름이 놓이는 주사위 보드와 선물 상자는 코드로 그린다. 다른 보드게임의 이름·칸 이름·말·캐릭터·판 그림은 가져오지 않는다. **장치는 결과를 먼저 정하고 그 값을 그린다** — 화면에 선 칸·나온 캡슐과 열리는 항목이 갈리면 `components/draw/__tests__` 가 실패한다. 새 장치도 셈은 `drawLogic.ts` 에 두고 화면이 따로 고르지 않는다. **카드 디스펜서**는 회전판에 옆으로 꽂힌 카드 중 정면 것이 일어나는 장치로, npm 패키지 **`card-dispenser`**(의존성 0, 소스는 별도 레포 `1989v/card-dispenser`), 판 위 배치는 `components/dispenser`. 장치를 고치려면 그 레포에서 고쳐 게시하고 여기 버전을 올린다 — 사본을 만들지 않는다. **터치 기기에서 스크롤은 판을 돌리지 않는다**(판은 멈춰 있고 뽑기가 돌린다) → 장치 문서는 `github.com/1989v/card-dispenser` (패키지 README), 홈 개편 → `docs/specs/2026-09-03-home-showcase-card-dispenser.md`
- **온라인 대전 로비 표준**: 사람과 붙는 게임의 방·대기실·공유는 게임마다 설계하지 않는다 — 빠른 대전·코드 방·공개 방 목록·코드 입장·초대 링크 다섯 진입로가 한 대기실로, 방장 시작/30초 자동, 문구까지 고정 → `docs/standards/online-versus-lobby.md`. 기준선은 아레나이고 문서가 아레나보다 앞서면 아레나가 따라간다. 클린룸 세션에는 `game-standard.md` 와 이 문서를 함께 넘긴다
- **DESIGN.md 표준**: FE 코드 작성 / UI 화면 생성 전 root `DESIGN.md` 의 토큰을 먼저 참조한다. hex 직접 입력 금지. 상세 표준 → `docs/standards/design-md.md`, 인스턴스 → `DESIGN.md`
- **FE 화면 검증**: 색 대비·테마·기기 설정 분기는 tsc/build 가 못 잡는다. `눈으로 봤다` 대신 **CDP 로 잰 값**을 남긴다 — 독립 프로필 헤드리스 크롬 + `Emulation.setEmulatedMedia` 로 기기×사이트 4조합. chrome-devtools MCP 가 막혀도 **락 파일을 지우지 않는다**(프로필이 깨져 알럿이 반복된다) → `docs/standards/fe-visual-verification.md`
- **브랜드 면 디자인 작업**: `/`·`/portfolio`·`resume`·`/shop`·`place`·`/games` 를 손대기 전 **`docs/design/k-heritage.html` 을 먼저 연다**. 재료·표면·활자·여백·형태·상태·프리미티브가 **살아 있는 견본**으로 있고 원본 시안 13장이 함께 있다. DESIGN.md §12 는 규칙 요약이고, 무엇이 어떻게 보이는지는 이 문서가 원본이다. 규칙을 바꿨으면 이 문서도 같이 고친다 — 문서가 코드와 어긋나면 다음 사람이 되돌린다.
- **관광지 디오라마 (필수)**: 새로 만들거나 고칠 때 먼저 읽는다. 하한선은 경복궁 근정전이고, 부분 이름 표시점·용량·완료 조건이 정해져 있다. 모형은 미리 굽고 압축본만 저장·서빙한다 → `docs/standards/diorama-guide.md` (결정 `docs/adr/ADR-0123-prebuilt-tour-dioramas.md`, 남은 일 `docs/plans/2026-12-30-tour-diorama-rebuild.md`)
- **@Transactional 규칙**: 외부 IO 분리, 중첩 txn 예외 금지, 클래스 레벨 주의 → `docs/conventions/transactional-usage.md`
- **로깅 규칙**: kotlin-logging 필수, 람다 형식, error 레벨 규칙 → `docs/conventions/logging.md`
- **Entity 수정 규칙**: 전체 동기화 vs 부분 수정 분리, 캡슐화 → `docs/conventions/entity-mutation.md`
- **문서-소스 추적**: `doc_map.py` / `doc_scan.py`, `docs/doc-index.json` 정책, `docs/doc-index.lock.json` 검증 → `docs/standards/doc-index-tracking.md`
- **Latency Budget**: latency 를 설계 입력으로 강제 + Tier 1 P99 SLA + 측정 표준 → `docs/adr/ADR-0025-latency-budget.md` (실천: `docs/conventions/latency-budget.md`)
- **docs 분류 정책**: ADR vs Conventions vs Standards 의 정의 / 판단 기준 / 분해 원칙 / redirect 표준 → `docs/adr/ADR-0026-docs-taxonomy.md`
- **이력서 사이트**: `resume.1989v.com` — DB(마크다운) 서빙 + 공개 토글 + 제출처별 토큰 게이트 + 열람 기록 → `docs/adr/ADR-0064-resume-site-gated-serving.md`. **본문은 레포가 아니라 DB가 원본**이고 어드민에서 편집한다 (공개 레포에 이력서 원문을 두면 게이트가 무의미해진다). 초기 데이터만 이력서 볼트에서 가져왔고, 이후 볼트와 사이트는 독립적으로 갱신된다
- **새 서브도메인 서비스 체크리스트**: 서비스를 `x.1989v.com` 으로 올릴 때 —
  ① ingress host 블록(`k8s/overlays/oci-arm/ingresses/`) ② `App.tsx` host 분기 + apex 리다이렉트
  ③ 프리렌더 `_hosts/$host` 키(ADR-0062) ④ **`portal-fe/src/shell/serviceHref.ts` 의 `SUBDOMAIN_ORIGIN` 에 한 줄**.
  ④ 를 빠뜨리면 메인 타일이 apex 경로를 걸고 클릭 후 JS 로만 넘어간다 — 도착은 하므로 눈에 안 띄지만
  hover·링크복사·새 탭·크롤러가 전부 apex 에 머문다 (ADR-0066 개정 2026-08-20).
  Origin 인증서는 `*.1989v.com` 와일드카드라 **재발급 불요**. DNS 는 proxied(orange) 필수 (ADR-0061)
- **블로그**: `blog.1989v.com` — 계층 카테고리 + 다중 저자 + 상호작용 → `docs/adr/ADR-0072-blog-platform.md`.
  **작성 권한은 전역 Role enum 이 아니라 `blog_profile` 행이 갖는다** — 역할 하나로는 핸들·표시명을 담지 못하고,
  권한 진실이 JWT 와 두 군데로 갈리면 정지 처분이 토큰 만료 전까지 먹지 않는다. 좋아요·평점은 익명 허용,
  댓글만 로그인. 조회수는 Redis 가 아니라 `blog_post_view` 원장(하루 1표) — 부수로 일별 추이가 남는다
- **배포 안전장치**: Argo 동기화가 20분 넘게 `Running` 이면 워치독 CronJob 이 작업을 끊는다 + `ApplyOutOfSyncOnly` 로 변경분만 적용 → `docs/adr/ADR-0073-deploy-pipeline-guardrails.md`.
  **워치독은 Argo 가 배포하지 않는다** — 막힌 것을 푸는 물건을 막힌 것이 배포하면 같이 막힌다.
  `k8s/argocd/install.sh` 가 직접 apply 하므로, 워치독을 고치면 install.sh 를 다시 돌려야 반영된다
- **하네스 변경 원장**: CLAUDE.md·memory·훅·스킬을 바꾸면 `docs/changelog/harness-changelog.md` 에 한 줄. **채택뿐 아니라 기각·되돌림·보류도 행을 갖는다** — 안 적으면 같은 제안이 몇 달 뒤 다시 올라오고 그때는 왜 안 받았는지 아무도 모른다. **되돌릴 때 옛 규칙의 이유를 지우지 않는다**(규칙은 되돌아가도 지식은 남긴다). 실제로 2026-09-07 에 넣은 라우팅 규칙이 하루 만에 hns 0.16.0 과 충돌해 철회됐다
- **에이전트 훅·지식베이스**: `.claude/hooks/hns/` 훅 6종 — 세션 복구 · 컴팩션 보존 · **커밋 범위 노출**(스테이지된 서브모듈 포인터가 뒤로 가면 차단, 나머지는 알림) · **커밋 전 바뀐 모듈 컴파일**(실패 시 거부) · 편집 후 린트(이 레포는 `HNS_LINT_CMD=""` 라 무동작) · 완료 주장 증거 게이트(tier `enforce`, `.claude/hns-hooks.env`). 게이트가 막으면 컴파일을 고친다. 레포 밖 결정·함정은 `HNS_KB_PATH`(옵시디언 `1989v` 볼트)를 `hns:kb` 가 읽기 전용으로 조회한다 → `docs/adr/ADR-0091-agent-harness-hooks-kb.md`
- **혜택 링크 허브**: `deal.1989v.com` — 카테고리별 혜택 링크 큐레이션 + 자체 리다이렉터 + 오퍼 검색 → `docs/adr/ADR-0069-deal-affiliate-hub.md`. **규제 업권(의료·금융)은 카테고리 행 자체를 만들지 않는다**(의료법 27조·금소법). 제휴 링크는 `AFFILIATE`/`PLAIN` 로 갈라 고지를 제휴에만 붙이고, `target_url` 은 **원본 무변조**로 302 한다 — 파라미터를 손대면 약관 위반이고 트래킹 쿠키가 깨진다. **2026-08-24 색인 개방** — thin affiliate 방어는 색인 차단이 아니라 `rel="sponsored nofollow"` + `/go/` 크롤 차단 + 검색 가능한 카탈로그가 한다. **URL 은 허브 하나뿐이다** — 오퍼 9건에서 분류·오퍼별 주소를 쪼개면 doorway page 가 되어 열려는 색인을 깎는다. 검색은 화면 상태라 주소를 만들지 않고, OpenSearch 가 아니라 저장소 질의다(응답 모양을 목록과 맞춰 뒀으니 커지면 구현만 바꾼다)
- **랭킹 리더보드**: `rank.1989v.com` — 무엇이든 줄세우는 공통 엔진 + 도메인별 수집기 → `docs/adr/ADR-0081-ranking-leaderboard-platform.md`.
  **순위는 현재값이 아니라 스냅샷 원장**이다 — 등락("지난주 대비 ↑3")이 재방문의 거의 유일한
  동기인데 덮어쓰면 만들 수 없다. 공통은 "줄 세운 결과"까지만 알고 도메인 이질성은 `payload` JSON 이
  흡수한다(정규 컬럼으로 펴면 nullable 30개가 된다). **유가 원천은 오피넷 직접** — 포털의 한국석유공사
  항목은 `API 유형: LINK` 라 포털 키로는 못 부른다(`serviceKey` 아니라 `code`). 현재 수집은 최저가
  TOP20 이라 **아는 것은 시군구별 상위 20곳**이고, 화면이 이 범위를 밝힌다. **좌표는 KATEC 으로 올 때가
  있어** 그대로 저장하면 값은 그럴듯한 채로 지도 핀만 어긋나고, 이미 위경도인 걸 또 변환하면
  한반도 밖으로 날아간다. **사용자 요청 경로에 외부 호출이 없다** — 수집은 CronJob 이 하고
  길안내는 구글맵 링크(키·쿼터 없음)로 넘긴다. 경로 API 를 직접 부르면 출발지가 전국에 흩어져
  캐시가 듣지 않고 호출 수가 사용자 수를 따라간다
- **광고 수익화 (AdSense)**: 지면 4곳(블로그 글 끝·게임 목록 끝·관광지 상세 끝·혜택 목록 바깥)에 `AdSlot` — **자동 광고는 콘솔에서 끈 채로 둔다** → `docs/adr/ADR-0076-adsense-monetization.md`. `copy.mjs` 의 `ADSENSE_CLIENT` 한 줄이 로더·지면·`ads.txt` 셋을 동시에 켜고 끈다(빈 값 = 광고 없음이 정상 상태). **`/ads.txt` 는 nginx 명시 route 가 없으면 SPA 폴백이 index.html 을 내보내고, 그 응답은 '유효한 판매자 0줄'로 읽혀 도메인 전체 입찰이 끊긴다.** resume 는 제외 (ADR-0064 와 같은 기준)
- **로그인 진입점**: **apex `/login` 한 곳**, 토큰은 `.1989v.com` 도메인 쿠키 → `docs/adr/ADR-0079-single-login-origin.md`. **토큰 쿠키는 HttpOnly — auth 가 내리고 게이트웨이가 읽는다. FE · 게임은 토큰을 보지도 헤더로 보내지도 않고, 로그인 여부는 표시 쿠키 `portal_user_id` 로 본다. 쿠키로 인증된 쓰기는 게이트웨이가 Origin 이 우리 도메인일 때만 받는다** → `docs/adr/ADR-0101-httponly-session-cookies.md`. 서브도메인에서 로그인을 그리면 OAuth 콜백이 그 호스트로 잡혀 `redirect_uri_mismatch` 가 난다(2026-08-22 game 호스트 실제 사고). **제공자 콘솔에 등록할 redirect_uri 는 `https://1989v.com/oauth/callback` 하나뿐**. `localStorage` 로 되돌리면 서브도메인 세션 공유가 깨져 로그인 화면도 다시 갈라야 한다.
  **토큰을 읽는 곳을 늘리지 않는다** — 게임은 `portal-fe/public/games/lib/auth.js` 하나로 읽는다.
  게임마다 따로 읽으면 토큰 저장 방식이 바뀔 때 그 게임만 빠져, 로그인 사용자가 오류 없이 게스트로 처리된다
- **회원 식별 최소화**: 소셜에서 **이메일·실명을 받지 않는다**(스코프 `openid` 뿐), 제공자 `sub` 은 auth 가 HMAC 으로 가려 member 로 넘긴다 → `docs/adr/ADR-0078-identity-minimization.md`. **`AUTH_SUBJECT_HASH_KEY` 가 없으면 auth 가 기동하지 않고, 키를 잃으면 전 회원 로그인 불가**(해시 재생성 불가) — 백업 대상. 어드민 부트스트랩은 제거됐고 역할은 `member_roles` 행에만 있다(복구 절차: `auth/CLAUDE.md`)
- **원장 보존기간**: 조회·클릭 90일 / 이력서 열람 365일, 주 1회 `retention` CronJob 이 정리 → `docs/adr/ADR-0077-ledger-retention.md`. **방침(`/privacy` §6)에 적은 숫자와 상수가 같아야 한다** — 한쪽만 고치면 개인정보처리방침이 거짓이 된다. `deal-linkcheck` 에 얹지 않는 이유는 그것이 외부 `:443` egress 가 열린 유일한 배치라서다
- **아키텍처 드릴다운 (tech, 검색 · 추천 · 주문 · 광고 · 상품)**: 검색 · 추천 · 주문/결제 · 광고 · 상품/재고 기법이나 운영 상태를 바꾸면 온톨로지 `code-dictionary/feature/src/main/resources/ontology/{search,recommendation,commerce-order,ads,commerce-catalog}.yaml` 의 `applied`(적용 상태·서술·값)와 `flows_to` 를 같이 고치고 `DrillExportSpec` 으로 다시 내보낸다 — 그림은 온톨로지에서 규칙으로 그려지고 화면 쪽에 노드를 적지 않는다. 도메인별 드리프트 테스트가 `facts[].key` 를 코드와 대조한다. 도메인 목록은 `portal-fe/src/pages/tech/drillPages.mjs` 한 곳. 공개면은 `/tech/search` · `/tech/recommendation` · `/tech/order` · `/tech/ads` · `/tech/catalog` → `docs/adr/ADR-0108-tech-concept-drilldown.md`, `docs/architecture/search-overview.md`
- **SEO / AEO / 검색 유입**: 빌드타임 프리렌더(호스트별), 언어(`/en`)·장르(`/games/genre/*`)·관광지(`/attractions/:id`) URL 승격, 호스트별 robots/sitemap/llms.txt, 구조화 데이터 → `docs/adr/ADR-0062-seo-and-organic-discovery.md`. 카피 SSOT 는 `portal-fe/src/seo/copy.mjs` — 타이틀/설명 문구는 여기서만 고친다. **호스트로 갈리는 경로(`/`, `/en`)는 프리렌더도 반드시 `_hosts/$host` 키를 써야 한다** (경로만 보면 다른 서비스 페이지가 샌다). **SPA 셸(`index.html`)에 canonical·og:url 같은 고정 주소를 두지 않는다** — 그 블록은 프리렌더가 없는 폴백에서만 나가므로 적힌 값은 항상 틀린다(2026-08-24: apex 를 적어 둔 탓에 관광지 5만 URL 이 「대체 페이지」 판정). 모르는 것은 비워 둔다

---

## Agent Behavior

- 리스크 분류 & 검증 루프 → `docs/standards/agent-behavior.md`
- 구현 후 리뷰 → `docs/standards/agent-behavior.md`
- 문서 동기화 → `docs/standards/agent-behavior.md`
- 탐색 우선, 증거 기반 → `docs/standards/agent-behavior.md`
- 컴팩션 복구 → `docs/standards/agent-behavior.md`
- ADR 검토 후 구현, 충돌 시 중단 후 확인 요청
- **OCI 클러스터는 `ssh msa-oci 'sudo k3s kubectl …'` 로만 — 로컬 `kubectl` 금지.** 이 맥의 기본 kube 컨텍스트는 회사 운영 EKS 라 로컬 kubectl 은 개인 클러스터가 아니라 회사 운영을 부른다. 서브에이전트·Codex 에 OCI 작업을 넘길 때 프롬프트에 이 줄을 그대로 넣는다 — 서브에이전트는 메모리를 읽지 않아, 메모리 4곳에 있던 규칙을 건너뛰고 회사 EKS 에 시크릿 읽기를 보낸 적이 있다(2026-10-02)

---

## Skill Routing Priority

작업 요청 시 (예: "새 기능 만들어줘", "이거 어떻게 동작해?", "구조 알려줘", "서비스 구현"):

1. **`/hns:start` 통합 진입점 우선** — 요청 분석 → 질의 응답 or 피처 파이프라인 자동 라우팅
   - 코드베이스 질의: 탐색/분석/설명으로 바로 처리
   - 피처 개발: shape → write → review → tasks → implement → validate 파이프라인
   - 모호한 요청: 코드베이스 탐색 후 판단, 필요시 피처 파이프라인 전환 제안
   - 서브에이전트는 서로 독립된 큰 일일 때만 쓴다. 호출 몇 번으로 끝나는 일은 직접 한다
2. **hns 단독** — 단일 기능
3. **superpowers 보조** — hns 부적합 시(아이디어 탐색, 비개발 논의)

> 이 규칙은 superpowers Skill Priority보다 우선합니다.

**생산물 위치 규칙**: superpowers 스킬의 기본 출력 경로(`docs/superpowers/specs/`)를 사용하지 않는다. 모든 생산물은 프로젝트 docs/ 구조에 맞게 배치:
- PRD / Spec → `docs/specs/`
- Plan → `docs/plans/`
- ADR → `docs/adr/`

---

## Navigation

| 영역 | 경로 |
|------|------|
| 배포 (K8s · GitOps) | `k8s/CLAUDE.md` — 실제로 터진 배포 함정 집약 |
| 게임 제작 | `docs/standards/game-standard.md` — 새로 만들거나 크게 고칠 때 이것부터. 시작 전 여섯 줄, 통과 조건 13개, 올리는 순서. 실제 화면 검사는 `node scripts/check-game.mjs <슬러그>`, 배포 뒤에는 `--live` |
| 게임 제작 (클린룸 키트) | `docs/standards/game-forge/` — **레포 밖 빈 폴더**에서 프롬프트 한 번으로 상한 없이. `new.sh` 가 폴더·프롬프트를 만들고, Stop 훅이 18축 게이트 미통과면 세션을 안 끝낸다. 끝나면 `check-game.mjs` 를 한 번 더 돌린다 |
| 게임 제작 (유니티) | `docs/standards/unity-game-pipeline.md` — **「웹게임 유니티 베이스 OO 구축」은 §8**: 프레임워크 `unity/packages/com.kgd.webgame` 위에, 견본 `_src/nine-bells` 를 베껴서. **골격 무리 + 큰 3D 맵이 둘 다 필요할 때만** |
| 3D 게임·관광지 디오라마 재질·소품 | [Fab 에셋 선정과 표면 제작](docs/standards/fab-assets.md)을 읽는다. 웨더링·요철 기법 용어는 3장 |
| Architecture docs | `docs/architecture/` |
| ADRs (플랫폼) | `docs/adr/` |
| Feature specs | `docs/specs/` |
| Conventions | `docs/conventions/` |
| Standards | `docs/standards/` |
| Product context | `docs/product/` |
| Study notes (백엔드 시니어 학습 노트) | `study/` — entry: `study/CLAUDE.md`, master index: `study/docs/00-INDEX.md`, ADR 후보: `study/docs/00-ADR-CANDIDATES.md` |

### 서비스별 문서

각 서비스 디렉토리에 `CLAUDE.md` + `docs/`가 있다. 서비스 작업 시 자동 로드됨.

| 서비스 | CLAUDE.md | 비고 |
|--------|-----------|------|
| product | `product/CLAUDE.md` | 카탈로그 SSOT, 상품은 판매자 소유(쓰기 = ACTIVE 판매자·어드민), 이벤트는 아웃박스. `:product:feature` 로 commerce:app 에 폴드 (ADR-0093/0099) |
| order | `order/CLAUDE.md` | 장바구니·주문서(금액은 서버) + **주문 사가 코디네이터**(재고 → 혜택 → 결제 피벗 → 확정 → 이행, 명령 토픽 오케스트레이션) + 클레임·구매 확정. `:order:feature` 로 commerce:app 에 폴드 (ADR-0058/0099) |
| search | `search/CLAUDE.md` | OpenSearch 인덱싱, 4개 모듈 |
| gateway | `gateway/CLAUDE.md` | 인증 필터, Rate Limiting, K8s DNS 라우팅 |
| common | `common/CLAUDE.md` | 공유 라이브러리 |
| analytics | `analytics/CLAUDE.md` | 이벤트 수집, 스코어 산출 (Kafka Streams + ClickHouse) |
| experiment | `experiment/CLAUDE.md` | A/B 테스트 플랫폼. `:experiment:feature` 로 **engagement:app 에 폴드** (ADR-0093) |
| member | `member/CLAUDE.md` | 회원 식별, 프로필 관리 (최소 개인정보) |
| wishlist | `wishlist/CLAUDE.md` | 찜하기 — 다형 대상(상품·게임·관광지·블로그 글), 로그인 전용, opaque targetKey (ADR-0074). 관광지는 **여행 묶음**으로 모은다 — `collection_id IS NULL` 이 미분류이고 '기본' 묶음 행을 만들지 않는다 (ADR-0080) |
| quant | `quant/CLAUDE.md` | `:quant:feature` 로 sideapp:app 에 폴드 (ADR-0093). 통합 트레이딩 플랫폼 — sealed Strategy(Tranche/Signal/Hybrid) + 차트 분석 + 입문자 지표 학습 CMS + Phase 3 실매매 (ADR-0033/0036/0037, Phase 3 코어 구현 완료, 거래소 어댑터 4종 wire-up 후 Beta) |
| auth | `auth/CLAUDE.md` | OAuth 인증, RBAC (ROLE_USER/SELLER/ADMIN) — 서비스 코드 존재 |
| gifticon | `gifticon/CLAUDE.md` | `:gifticon:feature` 로 sideapp:app 에 폴드 (ADR-0093). 기프티콘 보관·공유·만료 알림. **별도 레포 서브모듈**(`1989v/msa-gifticon`) — 서브모듈 먼저 푸시 후 본체 |
| code-dictionary | `code-dictionary/CLAUDE.md` | IT 개념 사전, OpenSearch 검색, 트리맵/그래프 시각화, 어드민 CRUD + 포트폴리오 카드. FE 는 portal-fe `/tech`. `:code-dictionary:feature` 로 **atlas:app 에 폴드** (ADR-0093) |
| game | `game/CLAUDE.md` | 게임 플랫폼 — 카탈로그(태그/큐레이션/평점) + 플레이 세션 + **개선 제안**(상태 있는 공개 피드백, ADR-0087). 광고는 ads 가 흡수(ADR-0098). `:game:domain`+`:game:feature` 라이브러리로 content:app 에 폴드(전용 `game_db`, ADR-0093), FE 는 portal-fe `/games/*` (ADR-0059) |
| inventory | `inventory/CLAUDE.md` | 재고 예약/차감/복구 — **재고 SSOT** (ADR-0013). commerce:app 폴드. **레이어 표준 견본** (ADR-0083) |
| fulfillment | `fulfillment/CLAUDE.md` | 출고 상태 머신 (FulfillmentOrder), 주문 사가의 이행 참여자(`fulfillment.command.*`). commerce:app 폴드 |
| warehouse | `warehouse/CLAUDE.md` | 창고 마스터. commerce:app 폴드. Kafka 없음 |
| seller | `seller/CLAUDE.md` | 마켓플레이스 판매자 — 입점·승인·정지·수수료율·정산 계좌(AES-GCM, 키 `SELLER_ACCOUNT_ENC_KEY` 없으면 commerce 기동 실패). 판매자 권한은 JWT 가 아니라 **판매자 행 ACTIVE** 로 판정. commerce:app 폴드, `seller_db` (ADR-0099) |
| payment | `payment/CLAUDE.md` | 결제 — 모의 PG(운영 기본)·토스 어댑터(`payment.pg=toss`), UNKNOWN 재조회, PG 대사. 카드 정보를 다루지 않는다. commerce:app 폴드, `payment_db` (ADR-0099) |
| promotion | `promotion/CLAUDE.md` | 쿠폰·포인트 원장 + 주문별 혜택 보류(TCC, 30분). commerce:app 폴드, `promotion_db` (ADR-0099) |
| settlement | `settlement/CLAUDE.md` | 복식부기 원장(추가만) + 판매자 정산서·모의 지급. 발행 토픽 없음. commerce:app 폴드, `settlement_db` (ADR-0099) |
| chatbot | `chatbot/CLAUDE.md` | `:chatbot:feature` 로 sideapp:app 에 폴드 (ADR-0093). 대화형 AI — Anthropic SDK 직접 + 채널 추상화(WebSocket/Slack) + 문서 지식원 (ADR-0052) |
| recommendation | `recommendation/CLAUDE.md` | 추천 — 룰 기반 CB · Item-Item CF · Thompson 밴딧 · ANN 사이드카 (ADR-0044~0049). analytics 의 ClickHouse 를 **읽기만**. `:recommendation:feature` 로 **engagement:app 에 폴드** (ADR-0093) — ANN 사이드카는 별도 파드 유지 |
| ads | `ads/CLAUDE.md` | 광고 네트워크 — 회원 광고주가 가상 크레딧으로 집행하는 디스플레이 광고, 문맥 1차 경매 + 가시 노출·클릭 검증 + 복식부기 원장 정산. game ads 를 흡수한다. `:ads:feature` 로 **engagement:app 에 폴드**, 스키마 `ads_db`, 시크릿 `ads-token` 이 없으면 engagement 가 못 뜬다 (ADR-0098) |
| commerce | `commerce/CLAUDE.md` | **폴드 호스트** — 자기 도메인 없이 order·inventory·fulfillment·warehouse·product·deal·seller·payment·promotion·settlement 를 한 JVM 으로 (ADR-0058/0093/0099). 도메인별 datasource/EMF/TM |
| account | — | **폴드 호스트** (ADR-0093) — member·wishlist. 사람에 관한 데이터 |
| engagement | — | **폴드 호스트** (ADR-0093) — recommendation·experiment·ads |
| sideapp | — | **폴드 호스트** (ADR-0093) — quant·chatbot·gifticon. 어느 축에도 안 붙는 사이드앱 |
| content | — | **폴드 호스트** (ADR-0093) — place·game·ranking·blog. 공개 콘텐츠 |
| atlas | — | **폴드 호스트** (ADR-0093) — code-dictionary |
| admin | `admin/CLAUDE.md` | 백오피스 (**FE 전용** — 어드민 API 는 각 서비스가 `/api/v1/admin/**` 로 제공) |
| place | `place/CLAUDE.md` | 행정 지리 계층(대륙/국가/광역/도시) + POI + **관광지(Attraction) SSOT**, OpenSearch geo_distance 근처검색. 오픈데이터(GeoNames/상가정보/TourAPI) 적재 (ADR-0056/0065). 수집은 `place/ingest` CronJob 이 매일 자동 (ADR-0070) — 외부 :443 을 부르는 유일한 place 계열 파드. 운영 활성 (2026-08-09) |
| blog | `blog/CLAUDE.md` | 블로그 플랫폼 — 계층 카테고리(3단) + 다중 저자(등록제) + 댓글·평점·좋아요·조회수 + 글 상세 서버 meta 주입. `:blog:domain`+`:blog:feature` 라이브러리로 content:app 에 폴드(전용 `blog_db`, ADR-0093), FE 는 portal-fe `blog.1989v.com` (ADR-0072) |
| ranking | `ranking/CLAUDE.md` | 랭킹 리더보드 — 무엇이든 줄세워 보여주는 곳. P1 은 주유소 유가(시군구 × 유종 최저가 TOP20, 오피넷) + 각 주유소 **구글맵 길찾기 링크**. `:ranking:domain`+`:ranking:feature` 라이브러리로 content:app 에 폴드(전용 `ranking_db`, ADR-0093), 수집은 `ranking/ingest` CronJob, FE 는 portal-fe `rank.1989v.com` (ADR-0081) |
| deal | `deal/CLAUDE.md` | 혜택 링크 허브 — 카테고리별 제휴/일반 혜택 링크 큐레이션 + `/go/{slug}` 리다이렉터 + 클릭 계측. `:deal:domain`+`:deal:feature` 라이브러리로 commerce:app 에 폴드(전용 `deal_db`, ADR-0093 ②), FE 는 portal-fe `deal.1989v.com` (ADR-0069) |

> charting 은 ADR-0036 P2-T20 에서 quant 로 통합 + Hard remove 완료 (2026-05-02). 서비스 특화 ADR 은 해당 서비스의 `docs/adr/`에 위치.

### Frontend 진입 구조 (2026-05-05 portal-fe 도입)

| Path | FE | 비고 |
|------|----|------|
| `/` (root catch-all) | `portal-fe` | **서비스 런처** (ADR-0066, 2026-12-07 개정) — 히어로(소개 + 통합 검색창 + 추천 검색어) + 주요 서비스 카드(DB `display_service`, 운영 중만 격자 · 오픈 예정은 한 줄) + 뽑기 단추 셋(관광지·게임·글 — 누르면 그 장치가 아래에 펼쳐진다) + 공개 API 통계 줄 + 최근 프로젝트 & 오픈소스 + 경력(재직 막대) + 구조(서비스 연결도 + 시스템 코어 캔버스) + About |
| `game.1989v.com` | `portal-fe` | 게임 (ADR-0059, 2026-12-07 개정) — 같은 번들·호스트 분기. **루트(`/`, `/en`)는 게임 홈**(소개 + 검색 + 인기 여섯 + 캡슐 뽑기 낮은 띠 + 오늘의 게임 한 줄(한국 날짜로 정해진다 — `todaysGame`, 사람이 채우지 않는다) + 장르 + 신작 + 이 기기의 최근 플레이 + 내려갈수록 이어지는 전체 목록 — 인기순(최근 세 달의 플레이·찜·평점, `sort=popular`)으로 시작하고 정렬·장르 칩이 붙는다)이고, **`/games` 는 정렬·장르·태그로 전체를 훑는 목록**이다. `/history` 는 이 기기의 플레이 기록(localStorage, noindex). 모바일 탭은 홈·게임 찾기·랜덤 게임·내 게임·기록 |
| `/tech` | `portal-fe` | 코드딕셔너리 — 트리맵/그래프/히트맵/검색 + 서비스 카탈로그. 옛 `/` 내용이 그대로 옮겨왔다 (lazy chunk) |
| `/tech/search` · `/tech/recommendation` · `/tech/order` · `/tech/ads` · `/tech/catalog` | `portal-fe` | 검색 · 추천 · 주문/결제 · 광고 · 상품/재고 아키텍처 드릴다운 — 분야 일반 파이프라인 그림에서 단계를 눌러 좁혀 들어가며 개념 · 적용 상태 · 코드를 본다(ADR-0108). 원본은 온톨로지, 내보낸 `portal-fe/src/content/drill/<domain>.json` 을 빌드가 읽고 프리렌더에도 실린다 |
| `place.1989v.com` | `portal-fe` | K-관광/지리 탐색 (ADR-0065) — TourAPI 관광지 국문(`/`)·영문(`/en`) + 구글맵. game 과 같은 host 인식 루트 라우팅, apex `/place` 는 서브도메인으로 리다이렉트. 데이터: place SSOT → search attractions 인덱스 |
| `resume.1989v.com` | `portal-fe` | 이력서 — 같은 번들·같은 Service, 호스트로 분기. 공개 여부는 DB 설정 + 제출처별 토큰 게이트 (ADR-0064). 색인 대상 아님 |
| `deal.1989v.com` | `portal-fe` | 혜택 링크 허브 — 같은 번들·호스트 분기. `/go/{slug}` 는 gateway(아웃바운드 리다이렉터, `noindex` 유지). **색인 대상** (2026-08-24 개방) — 색인되는 주소는 허브 `/` 하나뿐이고 검색은 `?q=` 조차 만들지 않는다 (ADR-0069 개정) |
| `blog.1989v.com` | `portal-fe` | 블로그 — 같은 번들·호스트 분기. **글 상세(`/posts/:slug`)와 작성자 공간(`/authors/:handle`)은 gateway 가 받아 백엔드가 meta 를 주입한 HTML 을 낸다** (ADR-0072 §6) — 발행 즉시 정확한 공유 카드·색인. 색인 대상 (resume 과 반대) |
| `rank.1989v.com` | `portal-fe` | 랭킹 리더보드 — 같은 번들·호스트 분기. 지역별 최저가 주유소 + 길찾기 링크. **색인 대상** — 집계와 등락이 자체 콘텐츠다 (ADR-0081) |
| `/admin/*` | `admin-fe` | 백오피스 |
| `/quant/*` | `quant-fe` | 트레이딩 (Phase 3) |
| `/gifticon/*` | `gifticon-fe` | 기프티콘 |
| `/agent-viewer/*` | `agent-viewer-fe` | AI 에이전트 viewer |
| `/api/v1/*`, `/sse/*`, `/ws/*`, `/actuator/*` | `gateway` | 백엔드 API (REST + SSE + WebSocket + actuator) |

ingress-nginx 의 longer-prefix-first 매칭 → sub-FE prefix 가 portal-fe 의 root catch-all 보다 우선. gateway 는 `/api`/`/sse`/`/ws`/`/actuator` specific path 만 받는다.

### 도구 / 별도 레포

플랫폼 서비스가 아닌 사이드 레포지토리. msa 본 레포에 직접 빌드/배포되지 않으며, 개발 도구 또는 보조 앱.

| 레포 | 형태 | 위치 | 설명 |
|------|------|------|------|
| `ai` | submodule (`1989v/ai`) | `ai/` (msa 내부) | Claude Code 플러그인 모노레포 — 플러그인 목록은 `ai/CLAUDE.md` |
| `muxbar` | sibling repo (`1989v/muxbar`) | `~/IdeaProjects/muxbar` | macOS menu bar 네이티브 앱 — tmux 세션 관리 + caffeinate 토글 (Swift 5.9+, macOS 13+) |

---

## Local Dev (K8s, k3d 기준)

- Profile: `SPRING_PROFILES_ACTIVE=kubernetes` (Deployment에 주입됨)
- 클러스터 기동 및 ingress 설치: `k8s/infra/local/ingress-nginx/README.md`
- 전체 인프라 + 앱 기동:
  ```bash
  kubectl apply -k k8s/overlays/k3s-lite
  scripts/image-import.sh --all     # 빌드한 이미지 tar 주입
  ```
- 인프라 최소 세트: MySQL/Redis/Kafka/OpenSearch/ClickHouse 단일 인스턴스 (k8s/infra/local/)
- Redis는 standalone으로 배포된다. 클러스터 모드가 기본인 앱은 `k8s/overlays/k3s-lite/patches/` 의 `redis-standalone-*.yaml` · `sideapp-local.yaml` 이 `SPRING_APPLICATION_JSON`으로 standalone 전환한다

## Deployment Modes (ADR-0019)

| Mode | 대상 | Overlay | Infra |
|---|---|---|---|
| `k3s-lite` | 로컬 k3d / 에지 단일노드 | `k8s/overlays/k3s-lite/` | `k8s/infra/local/` (plain StatefulSet) |
| `oci-arm` | OCI Ampere A1 free tier (arm64) | `k8s/overlays/oci-arm/` | `k8s/infra/local/` (k3s-lite 상속, nip.io + cert-manager) |
| `prod-k8s` | managed K8s (EKS/GKE/AKS) | `k8s/overlays/prod-k8s/` | `k8s/infra/prod/` (Operator 기반) |

## Backup & Disaster Recovery

- 운영(`oci-arm`) 백업은 `k8s/base/db-backup/` 의 MySQL 논리 백업 하나다 — 보관·복구 절차는 `k8s/base/db-backup/README.md`
- `docker/backup/`(XtraBackup + binlog 스크립트)와 `k8s/infra/prod/backup/`(CronJob 래퍼)는 `prod-k8s` 용 설계안이고 운영에 배선돼 있지 않다
