<!-- source: k8s/overlays/oci-arm/kustomization.yaml -->

# 배포 (K8s · GitOps)

1989v.com 은 **OCI Ampere A1 단일 노드 k3s** 위에서 돈다 (무료 티어). 배포는 Argo CD 가
`k8s/overlays/oci-arm` 을 watch 하는 GitOps 이고, 이미지 태그는 CI 가 커밋백한다.

이 문서는 **여기서 실제로 터진 것**만 모은다. 구조 결정은 ADR 에 있다 —
ADR-0019(K8s 전환) · ADR-0061(엣지 하드닝) · ADR-0073(배포 파이프라인 가드레일).

## 지형

| 항목 | 값 |
|---|---|
| 접근 | `ssh msa-oci` → `sudo k3s kubectl`. **로컬 kubeconfig 에 OCI 컨텍스트가 없다** (회사 EKS·k3d 뿐) |
| 운영 DB | `~/.local/bin/oci-mysql <db> "SELECT ..."` (로컬 전용 CLI, 레포에 없음) |
| GitOps | Argo CD — `argocd.1989v.com`. watch 대상은 `k8s/overlays/oci-arm` |
| 이미지 | OCIR `ap-chuncheon-1.ocir.io/axyooxbyk5yv` |
| 배포 모드 | `k3s-lite`(로컬 k3d) · `oci-arm`(운영) · `prod-k8s`(매니지드, 미사용) |

## Commands

```bash
kubectl apply -k k8s/overlays/k3s-lite                  # 로컬 전체
kubectl apply -k k8s/overlays/prod-k8s                  # 매니지드 (참고)
kubectl kustomize k8s/overlays/oci-arm | head           # 렌더 확인 (CI 가 하는 것과 같은 검사)
k8s/argocd/install.sh                                   # Argo + 워치독 (Argo 가 배포하지 않는 것들)
```

## Key Rules — 실제로 터진 것

- **최상위 제약은 무료 티어다.** 용량이 부족하면 증설이 아니라 **동시성 축소**로 푼다.
  4 OCPU 단일 노드에 수십 서비스가 있고, 이 제약이 아래 함정 절반의 원인이다

- **`rebuild_all` 을 쓰지 마라 — 단일 노드에서 동시 롤아웃은 폭주한다.**
  2026-08-09 전면 장애, 2026-08-21 재발 실측: `bump 15 service image tag(s)` 한 방에 19
  Deployment 가 동시 재기동 → `k3s-server` 192% + Argo controller 92% 로 3/4 코어 점유, idle 0%.
  **이때 터지는 건 롤아웃이 아니라 무관한 배치다** — CoreDNS 가 CPU 를 못 받아 개요 CronJob·
  attraction-reindex 가 `UnknownHostException` 으로 죽는다. **CoreDNS 파드는 Ready 라 헬스로 안 잡힌다.**
  배치가 DNS 로 죽으면 CoreDNS 가 아니라 `kubectl top node` 와 Argo sync 상태를 먼저 본다.
  누락 서비스는 지정 재빌드: `gh workflow run images.yml --ref main -f services="gateway portal-fe"`

- **디스크를 먹는 두 가지는 서로 다른 곳이 지운다 — 한쪽만 켜 두면 다른 쪽이 무한히 쌓인다.**
  ① OCIR 태그는 CI 의 `scripts/ocir-prune.py --keep 2` 가 지우고, 태그된 저장량이 7 GiB 를 넘으면
  잡을 실패시킨다(원격 — 무료 10 GiB·월은 DB 백업 버킷과 합산이다). 지운 뒤 회수를 기다리는 몫까지 더한
  8.8 GiB 한도는 일일 감사가 본다 → ADR-0122. ② **노드의 containerd
  이미지는 kubelet 이미지 GC 가 지운다(로컬).** ②의 기본 임계값 85%는 디스크가 82%에 머무는 동안
  **영영 안 돈다** — 그래서 미사용 이미지 176개(`portal-fe` 만 112개)가 쌓여 35GB 를 먹었다.
  `oci-bootstrap.sh` 가 `--kubelet-arg=image-gc-high-threshold=70`(low 55)로 깐다.
  **확인은 유닛 파일이 아니라 런타임 값**: `kubectl get --raw /api/v1/nodes/<node>/proxy/configz`

- **k3s 의 `state.db` 는 스스로 줄지 않는다 — `kine-guard.timer` 가 없으면 무한히 큰다.**
  k3s 는 etcd 대신 kine(SQLite)을 쓰고, 오브젝트가 바뀔 때마다 **행을 append** 한다. 리스 갱신만
  하루 4만 행이다. kine 의 컴팩션이 진척되지 않으면(`compact_rev_key = 0`) 그대로 쌓인다 —
  2026-09-07 실측 **711만 행 · 26.4GB**, 살아있는 키는 1,345개뿐이었다. 증상은 `Slow SQL` 상시 +
  ReplicaSet 동기화 4.5초 + iowait 27.5%.
  - **VACUUM 은 소용없다.** `freelist_count = 0` 이라 회수할 빈 페이지가 없다 — 26GB 는 실제 데이터다.
  - **k3s 를 켠 채로 지우면 사이트가 죽는다.** 인덱스가 5개라 행 하나에 B-트리 5개를 갱신한다.
    10만 행 한 배치가 3분 40초에도 커밋 못 하고 디스크를 포화시켜 **apiserver 가 굶었다(6분 장애)**.
  - 이미 부풀었으면 **지우지 말고 옮긴다** — k3s 정지 → 생존 행만 새 파일에 복사 → 인덱스 일괄 생성 →
    교체. 4,098행 · 24MB 로 끝나고 다운타임 5분 36초였다. 검증 불변식은 **살아있는 키 수**다
    (tombstone 은 지우는 게 정상이라 「최신 행」으로 세면 47만 건이 걸려 멈춘다).
  - 평시 방지는 `scripts/kine-guard.{sh,service,timer}` — 10분마다 2,000행 청크로 최대 4만 행.
    **청크를 키우지 않는다**(큰 배치가 apiserver 를 굶기는 것이 위 장애의 원인이다)

- **사이트 전체가 갑자기 느리면 바깥 전송량 상한부터 본다.** `egress-guard.timer`(노드 systemd, Argo 밖)가 이번 달 나간 양이
  1TB 를 넘으면 내보내는 속도를 묶는다 — `journalctl -u egress-guard.service -n 3 -o cat`. 공개 버킷은 노드를 거치지 않아
  세지 못하므로 만들지 않는다 (ADR-0121)

- **테스트 게이트 한 번 실패 = 그 커밋의 어떤 서비스도 배포되지 않는다.** `images.yml` 은 변경된 JVM
  서비스의 `./gradlew test` 를 이미지 빌드보다 먼저 돌리고, portal-fe 가 대상이면 태그를 올리기 직전에 같은 커밋의
  화면 검사(`ci.yml` `frontend-gate`)를 기다린다. 막힌 변경은 사라지지 않는다 — 변경 범위를 직전 푸시가 아니라
  **마지막으로 성공한 배포**와 비교하므로 고친 푸시가 함께 싣는다(ADR-0073 §4). 대신 고치기 전의 푸시도 그 서비스를
  다시 대상으로 삼아 같이 막힌다. 급하면 `gh workflow run images.yml --ref main -f services="<svc>"` 로 그 서비스만 낸다.
  매니페스트는 Argo 가 즉시 반영하므로 막힌 동안 ingress·CronJob 은 새것인데 앱만 옛 코드일 수 있다.
  배포 확인은 커밋이 아니라 **태그**로:
  `git show origin/main:k8s/overlays/oci-arm/kustomization.yaml | grep -A2 'name: commerce/<svc>$'`

- **변경 경로 → 이미지 매핑은 생성물이다** (`scripts/ci/topology.sh`). 원본은 `settings.gradle.kts` 의 `:{x}:app` 과
  호스트 앱의 `scanBasePackages` 다. 폴드를 바꾸면 `./gradlew generateTopology` 를 돌려 결과를 커밋하고, 손으로 고치지 않는다

- **Argo Application 의 인라인 패치는 인그레스 `rules` 인덱스에 결합돼 있다.** 인그레스에서
  host 를 빼면 클러스터의 Application(수동 apply, GitOps 밖)이 없는 인덱스를 치환하려다
  kustomize build 실패 → `ComparisonError` 로 **전체 sync 가 무기한 정지**한다. 증상은
  "파드가 수십 일 전 이미지로 동결, 매니페스트 핀만 전진". 고칠 때는
  `k8s/argocd/application.yaml`(SSOT)과 **클러스터 양쪽**을 함께 고친다

- **sync 가 "실패"가 아니라 "안 끝남"으로 막힌다.** `progressDeadlineSeconds` 도
  `syncPolicy.retry` 도 실패만 다루고 이 상태는 못 잡는다 — 실측 **6시간 30분** 정지,
  그동안 롤백조차 클러스터에 닿지 못했다.
  - 확인: `kubectl -n argocd get app commerce -o jsonpath='{.status.operationState.phase}{" "}{.status.operationState.startedAt}'`
  - 수동 해제: `kubectl -n argocd patch app commerce --type json -p '[{"op":"remove","path":"/operation"}]'`
  - 자동 해제: 워치독 CronJob 이 20분 초과 시 끊는다 (ADR-0073)
  - **워치독은 Argo 가 배포하지 않는다** — 막힌 것을 푸는 물건을 막힌 것이 배포하면 같이 막힌다.
    `k8s/argocd/install.sh` 가 직접 apply 하므로 **워치독을 고치면 install.sh 를 다시 돌려야 반영된다**
  - **예약 잡 실패는 `cronjob-failure-watch` 가 텔레그램으로 알린다**(argocd 네임스페이스, 1시간 주기, 같은 이유로 install.sh 배포).
    호스트 앱을 그대로 띄우는 배치(`deal-linkcheck` · `retention*`)는 **호스트가 기동에 요구하는 비밀을 같이 받아야 한다** —
    Deployment 에 필수 비밀을 추가하면 그 이미지를 쓰는 CronJob 매니페스트도 같이 고친다 → `k8s/argocd/README.md`

- **CI 커밋백은 최신 main 위에 태그를 다시 적는다 — 병합하지 않는다.** 각 런은 자기 commit sha 를
  체크아웃하므로, 빌드가 도는 몇 분 사이 앞선 런의 커밋백이 얹히면 push 가 밀린다. 이때 rebase 로
  합치려 하면 `images:` 블록을 양쪽이 통째로 다시 써서 **반드시 충돌한다** (2026-08-25 실패).
  그래서 `Commit manifest update` 는 시도마다 `fetch → reset --hard origin/main → 태그 재적용` 한다.
  5회 모두 실패하면 이미지는 OCIR 에 있으니 수동 bump `[skip ci]` 로 복구한다.
  **push 이벤트 CI 런은 수 분~수십 분 지연 생성될 수 있다** (2026-08-11 실측 — "런 없음"으로
  판정해 dispatch 했더니 원래 런이 뒤늦게 생성돼 이중 빌드). 최소 10분 뒤에 판단한다

- **서브모듈은 본체보다 먼저 push 한다** — 원격에 없는 커밋을 포인터가 가리키면 CI 가
  `upload-pack: not our ref` 로 죽는다. 이미지가 **아예 생성되지 않으므로** 그 커밋의 변경분은
  다음 커밋이 같은 경로를 건드릴 때까지 운영에 반영되지 않는다 (2026-08-22·23 games 3회).
  `.githooks/pre-push` 가 7개 서브모듈 포인터를 원격 대조해 막는다 — 새 클론에서는
  `scripts/install-hooks.sh` 를 먼저 돌려야 훅이 켜진다

- **NetworkPolicy 는 default-deny 라 새 트래픽 경로마다 명시 허용이 필요하다.** 앱→Kafka 는
  9092 만 열려 있었는데 kubernetes 프로파일은 `kafka:29092`(INTERNAL)로 bootstrap 해서
  **K8s 프로파일 publish/consume 가 전면 차단됐다 — 무증상으로.** CronJob/Job 파드는
  `part-of=commerce-platform` 라벨이 있어야 egress 허용 대상이 된다

- **파드 이름이 바뀌면 NetworkPolicy 의 라벨도 같이 옮긴다 — 세 번 당했다.** 정책은 라벨이
  어긋나도 에러를 내지 않는다. 열려 있어야 할 경로가 조용히 막히고(`Connection refused`),
  막혀야 할 것은 그대로 열린다. `quant-ingest→quant`·`search-batch→product` 에 이어
  blog 가 content 로 갔는데 셸 페치 정책은 `atlas` 를 가리켜 **모든 글이 SPA 없이 200 으로**
  나갔다. 폴드를 따라가야 하는 정책은 `kgd.io/host-of: {domain}` 을 달아 둔다 —
  `verifyPodTopology` 가 호스트 앱의 `scanBasePackages` 와 대조해 막는다

- **파드 이름이 바뀌면 이것들도 같이 바뀐다** (이름 하나가 다섯 곳이다):
  게이트웨이 라우트 · 게이트웨이 `/svc/<pod>/actuator/health` 프록시 ·
  `admin/frontend/src/api/system.ts` 의 `SERVICES` · NetworkPolicy 라벨 · 매니페스트 안의 URL
  (`PRODUCT_API_BASE_URL` 류). 앞의 셋은 `verifyPodTopology` 가 요구한다

- **MySQL 유저를 수동 생성할 때 인증 플러그인을 명시한다** —
  `IDENTIFIED WITH mysql_native_password BY ...`. 기본(caching_sha2)으로 만들면 앱이 Access denied.
  init 스크립트 유저는 서버 플래그 덕에 native 로 생성되지만 수동 세션은 아니다

- **arm64 러너 장애 시 로컬 Jib 폴백**:
  `./gradlew -PjibRegistry=ap-chuncheon-1.ocir.io/axyooxbyk5yv -PjibTag=<sha> :svc:app:jib`
  (OCIR 크레덴셜은 클러스터 `ocir-pull-secret` 의 dockerconfigjson 재사용).
  여러 태스크 일괄 실행 시 push 누락 사례가 있어 `docker manifest inspect` 로 태그 존재를 검증한다

- **`workflow_dispatch` 는 개인 계정 토큰으로 한다** —
  `GH_TOKEN=$(gh auth token -u 1989v) gh workflow run ...`.
  전역 `gh auth switch` 는 하지 않는다(회사 세션 오염)

## 장애가 났을 때 보는 순서

1. **바디 길이** — 게이트웨이는 업스트림이 죽어도 200 + `content-length: 0` 을 내린다.
   상태코드만 보면 정상으로 오진한다 (`gateway/CLAUDE.md`)
2. **파드 상태** — `kubectl get pods`. 빈 응답은 이미지 문제가 아니라 CrashLoop 증상일 수 있다.
   실제로 **깨진 이미지 → 깨진 이미지 횡롤백**이 일어난 적이 있다
3. **`git log origin/main`** — 다른 세션의 fix 커밋이 origin 에 있는지. 픽스가 로컬에만 있는 채
   배포가 반복돼 장애가 6시간으로 늘어난 적이 있다
4. **Flyway 체크섬** — 이미지 태그 롤백이 안 듣는 장애는 대개 이것이다.
   **적용된 마이그레이션은 절대 편집하지 않는다**(→ 새 번호로). 이미지가 아니라 파일과 DB 의
   불일치라 옛 이미지도 같은 오류로 죽는다
5. **응급 복구** — overlay 의 desired 태그와 **같은 이미지**를 `kubectl set image` 로 직접 박는 것은
   드리프트가 아니다. GitOps 수렴을 앞당기는 안전한 조치다

## Related

- ADR: `docs/adr/ADR-0019-k8s-migration.md` · `ADR-0061`(엣지) · `ADR-0073`(파이프라인 가드레일)
- 백업/복구: `docker/backup/README.md`(스크립트) · `k8s/infra/prod/backup/README.md`(CronJob)
- 로컬 클러스터: `k8s/infra/local/ingress-nginx/README.md`
- 서브도메인 추가 체크리스트: 루트 `CLAUDE.md` (ingress host · App.tsx · 프리렌더 · `serviceHref.ts`)
