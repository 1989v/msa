# MySQL 논리 백업

`db-backup-mysql` CronJob 이 매일 03:00 UTC(12:00 KST)에 전 스키마를 덤프해
`db-backup` PVC 에 zstd 로 남긴다. 보관 7일. **복구에는 파일 둘이 필요하다.**

| 파일 | 담는 것 | 새로 뜨는 때 |
|---|---|---|
| `mysql-<시각>.sql.zst` | 아래 표 하나를 뺀 전부 | 매일 |
| `mysql-embedding-<체크섬>.sql.zst` | `place_db.attraction_embedding` | 내용이 바뀔 때만 |

임베딩은 거의 바뀌지 않는데 압축되지 않아 한 파일에 담으면 덤프의 절반을 차지한다. 원본이 이 DB 뿐이고
다시 만들려면 `tools/embed` 를 손으로 돌려야 해서 백업에서 빼지는 않는다. 파일 이름의 체크섬은
`CHECKSUM TABLE` 값이다. 지금 운영의 값과 같은 파일이 최신이다.

## 무엇을 막고 무엇을 못 막나

| 손실 유형 | 막는가 |
|---|---|
| `DROP TABLE`·잘못된 마이그레이션·앱 버그로 인한 논리 손실 | **막는다** |
| MySQL 파드/PVC 손상 | 막는다 |
| **노드 또는 디스크 손실** | **막는다 (2026-09-13~)** — OCI Object Storage 사본 |
| 리전 손실 | 못 막는다 — `ap-chuncheon-1` 은 단일 AD 다 |

`local-path` 가 유일한 StorageClass 라 백업 PVC 가 데이터 PVC 와 **같은 물리 디스크**(`/dev/sda1`)에
놓인다. 그래서 덤프가 끝난 뒤 OCI Object Storage 로 한 부 더 올린다 — 아래 「오프노드 사본」.

## 오프노드 사본

버킷 `msa-db-backup`(`ap-chuncheon-1`, 루트 구획)에 **PAR(미리 인증된 요청)** 로 올린다.
URL 자체가 자격증명이라 레포에 두지 않고 Secret `db-backup-par` 의 `url` 키에만 있다.

```bash
kubectl -n commerce create secret generic db-backup-par --from-file=url=<URL 이 담긴 파일>
```

`--from-literal` 이 아니라 `--from-file` 을 쓰는 이유는 URL 이 프로세스 목록과 셸 히스토리에
남지 않게 하려는 것이다.

### 왜 쓰기 전용인가

PAR 액세스 유형은 **객체 쓰기 허용**뿐이다. 이 URL 은 Secret 을 거쳐 컨테이너 환경으로
들어가므로 완벽히 보호되는 자리가 아니다 — 읽기까지 주면 URL 이 새는 순간 운영 DB 전체가
내려받아진다(`mysql.user` 25계정 해시 · 이력서 공유 토큰 · 앞으로 채워질 기프티콘 바코드와
거래소 API 키). 쓰기만 주면 최악이 「내 버킷에 쓰레기가 올라감」이고 PAR 재발급으로 끝난다.

**대가**: 올린 것을 되읽어 대조할 수 없다. 그래서 `Content-MD5` 를 실어
**오라클 서버가 받은 바이트를 대조**하게 한다. 틀리면 `400 UnmatchedContentMD5` 로 거부한다.
실측으로 확인했다 — 올바른 MD5 `200` / 틀린 MD5 `400` / `GET` `404`.

객체가 실제로 버킷에 있는지는 클러스터에서 볼 수 없다. **콘솔의 객체 목록·지표**로 본다.

> **PAR 만료: 2027-09-13.** 만료되면 업로드가 404 로 죽는다. Job 이 실패하도록 해 뒀으니
> 조용히 지나가지는 않지만, 그때는 콘솔에서 PAR 을 새로 만들어 Secret 을 교체해야 한다.
> 만료된 채 두면 **로컬 사본만 쌓이면서 오프노드가 있다고 믿게 된다.**

### 버킷 쪽 보관

PAR 쓰기 권한에는 삭제가 없다. 오래된 덤프는 버킷의 **수명 주기 정책 규칙**이 지운다
(`delete-mysql-after-2-days` — 접두어 `mysql-`, 삭제, 2일). 같은 버킷의 `woodland/` 스냅샷은
접두어가 달라 이 규칙에 걸리지 않는다. 로컬 PVC 보관(7일)보다 짧은 것은 의도다 — 오프노드 사본은
노드·디스크 손실 때 가장 최근 것을 되살리는 용도이고, 길게 두면 이미지 저장소와 나눠 쓰는 무료
한도를 먹는다. 복구 시점은 보관 일수와 무관하게 가장 최근 덤프다.

> **규칙은 나이만 보고 지운다 — 새 덤프가 올라오지 않아도 옛것을 지운다.** 백업 Job 이 사흘 넘게
> 실패하면 버킷이 빈다. 보관 일수를 늘려도 그 시간만 늦출 뿐이라, 지켜볼 것은 Job 의 마지막 성공
> 시각이다(아래 「상태 확인」).

규칙이 걸려 있는지는 조회로 확인한다. 없으면 404 `LifecyclePolicyNotFound` 가 온다.

```bash
oci os object-lifecycle-policy get --bucket-name msa-db-backup --region ap-chuncheon-1
```

규칙을 저장하려면 Object Storage 서비스가 이 버킷의 객체를 관리할 권한을 먼저 가져야 한다
(IAM 정책 `objectstorage-lifecycle-msa-db-backup`). 없으면 저장이 `InsufficientServicePermissions`
로 거부되고, 정책을 만든 직후에도 전파될 때까지 같은 오류가 난다.

**무료 한도는 10 GiB·월이고 이미지 저장소(OCIR)와 합산이다** — 둘이 같은 품목(`B91628`)으로
청구된다. 규칙이 없으면 덤프가 하루 한 개씩 쌓여 이 한도를 넘기고 저장 용량으로 과금된다.
이미지 쪽은 CI 정리 단계가 태그된 저장량이 7 GiB 를 넘으면 잡을 실패시키고, 일일 감사가 회수 대기분까지
더해 8.8 GiB 를 넘는지 본다(ADR-0122). 버킷 몫은 약 0.65 GiB(덤프 셋 · 임베딩 한 벌 · 시장 지도)다. 버킷 쪽은 CI 가 볼 수 없다. 버킷 크기는
「남는 덤프 수 × 덤프 하나의 크기 + 임베딩」이고 규칙이 묶는 것은 덤프 수뿐이니(2일이면 최대 3개), 덤프가
커지면 이 규칙의 일수와 예산을 함께 다시 본다 — 둘의 합이 10 GiB 아래여야 한다.

### 복구 시

버킷에서 내려받는 것은 콘솔이나 정식 인증으로 한다(쓰기 전용 PAR 로는 못 읽는다).
내려받은 뒤 절차는 아래 「복구」와 같다 — **`--default-character-set=utf8mb4` 주의사항 포함**.

## 상태 확인

```bash
kubectl -n commerce get cronjob db-backup-mysql
kubectl -n commerce logs -l app.kubernetes.io/name=db-backup --tail=40
```

`upload ok <파일명> md5=<값>` 이 덤프와 임베딩으로 두 줄 나오면 로컬 파일과 오프노드 사본이 모두
끝났다는 뜻이다. 하나라도 없으면 Job 이 실패한다. 임베딩이 그대로인 날에는 `backup ok` 가 한 줄뿐이다.
Job 이 성공했는데 파일이 잘려 있는 경우를 막으려고, 끝까지 풀어 보고 mysqldump 완료 표식
(`-- Dump completed`)을 확인한 파일에만 이름을 준다. 검사 전 파일은 `.partial` 로 끝난다.

## 즉시 1회 실행

```bash
kubectl -n commerce create job --from=cronjob/db-backup-mysql db-backup-manual
```

## 복구

> **`zstd` 는 심볼릭 링크를 건너뛴다.** `zstd -dc mysql-latest.sql.zst` 는 아무것도 풀지 않는다.
> 아래처럼 `<` 로 넣거나 실제 파일 이름을 준다. 확장자가 `.sql.gz` 인 옛 덤프는 `gzip -dc` 로 풀고,
> 임베딩까지 한 파일에 들어 있다.

전체 복구는 되돌릴 수 없다. **먼저 지금 상태를 한 번 더 덤프**하고 시작한다.

> **`--default-character-set=utf8mb4` 를 반드시 붙인다.** 빼면 한글이 깨진 채로 들어가는데
> 행 수는 그대로라 정상으로 보인다. 복구 검증에서 실제로 겪었다 —
> `진행 중인 여행 혜택 모음` 이 `ì§„í–‰ ì¤‘ì¸ ...` 으로 들어갔고 행 수 대조는 9/9 로 통과했다.
> 덤프 일부만 잘라 쓸 때는 `SET NAMES utf8mb4` 가 있는 **헤더를 같이** 넣어야 한다.

```bash
# 1. 백업 목록
kubectl -n commerce run bk --rm -it --restart=Never --image=busybox:1.36 \
  --overrides='{"spec":{"containers":[{"name":"bk","image":"busybox:1.36","command":["ls","-la","/backup"],
  "volumeMounts":[{"name":"b","mountPath":"/backup"}]}],
  "volumes":[{"name":"b","persistentVolumeClaim":{"claimName":"db-backup"}}]}}'

# 2. 한 스키마만 복구 — 전체 복구보다 이쪽이 대부분의 상황에 맞는다
zstd -dc < mysql-latest.sql.zst \
  | kubectl -n commerce exec -i mysql-0 -- sh -c \
      'MYSQL_PWD=$MYSQL_ROOT_PASSWORD mysql --user=root --default-character-set=utf8mb4 \
         --one-database <스키마명>'

# 3. place_db 나 전체를 되살릴 때는 임베딩도 넣는다. 덤프에는 이 표의 구조도 없다
zstd -dc < mysql-embedding-<체크섬>.sql.zst \
  | kubectl -n commerce exec -i mysql-0 -- sh -c \
      'MYSQL_PWD=$MYSQL_ROOT_PASSWORD mysql --user=root --default-character-set=utf8mb4 place_db'
```

덤프에는 `mysql` 스키마(계정·권한)도 들어 있다. 계정까지 되돌릴 의도가 아니라면
`--one-database` 로 대상 스키마를 한정한다.

## 복구가 실제로 되는지 확인하는 법

"파일이 있다"와 "복구된다"는 다르다. **행 수만 대조하면 안 된다** — 인코딩이 깨져도 행 수는 맞는다.
새 스키마로 한 도메인만 복원해 `CHECKSUM TABLE` 을 원본과 대조한다.

```bash
# restore_probe 로 복원한 뒤
mysql -N -e 'CHECKSUM TABLE deal_db.deal_offer'
mysql -N -e 'CHECKSUM TABLE restore_probe.deal_offer'   # 두 값이 같아야 한다
```

## 대상 밖

- **quant-postgres** — 앱 테이블 0개. 대상에 넣지 않는다.
- **ClickHouse** — 앱 DB 없이 `system` 로그뿐. 원본이 아니라 파생이라 대상이 아니다.
