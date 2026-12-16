# 적용 순서

<!-- source: member/feature/src/main/resources/memberdb/migration/V4__private_support.sql, member/feature/src/main/resources/memberdb/migration/V5__support_closed_retention.sql, member/feature/src/main/resources/memberdb/migration/V6__support_screenshots.sql -->

1. 회원 도메인에 문의 정책과 저장소를 추가한다. 회원 DB의 V4가 신규 테이블만
   생성하는지 확인한다. 소유권 비교 키와 작업자 인증 키는 서로 다르게 준비한다.
2. 별도 승인을 받은 뒤 격리된 환경에서 V4를 먼저 적용한다. account, gateway,
   관리자 화면, 포털 순서로 적용한다. 외부에서 작업자 경로에 접근할 수 없어야 한다.
3. [검증 기준](planning/test-quality.md)을 확인하고 두 합성 계정으로 교차 조회를 검사한다.
   자동 수정 검토는 운영자가 지정한 계정만 허용한다. 이미지 첨부도 운영자가 계정별로 별도 허용한다.
4. 합성 문의 한 건을 접수하고 대기 상태가 유지되는지 확인한다. 세션에서 한 건을
   가져와 검토하고 결과를 기록한다. 회원에게 내부 검토 결과가 보이지 않아야 한다.

## 쓰기 보호와 보관 정책 적용

1. 승인 후 `private-support`에 독립적인 `SUPPORT_GATEWAY_TOKEN`을 추가한다.
   gateway와 account 양쪽에 같은 값을 주입한다. 키를 로그나 저장소에 기록하지 않는다.
2. Redis 사용 가능 여부와 프록시 주소를 확인한다. gateway를 먼저 바꾸고 account와
   포털을 적용한다. 이전 gateway에서 새 account로 보내는 요청은 인증에 실패하므로
   버전이 섞이는 동안 문의 기능이 일시적으로 중단될 수 있다.
3. 회원 DB V5는 종료 시각과 인덱스를 추가한다. 기존 종료 건은 적용 시각부터 90일을
   보장한다. MySQL에서 일부만 적용되면 다음 배포 전에 열, 인덱스, Flyway 이력을
   대조한다. 이력만 초기화하거나 기존 종료 시각을 일괄 갱신하지 않는다.
4. 회원 DB V6에 문의별 이미지 저장소를 추가한다. 문의를 삭제하면 이미지도 삭제되고,
   기존 문의와 기존 계정의 권한은 바뀌지 않는지 격리된 환경에서 확인한다.
5. 배포 후 account, gateway, portal-fe, admin-fe의 이미지와 준비 상태를 확인한다. 운영에서는 공개 화면과
   비로그인 조회 차단만 확인한다. 접수, 답변, 권한 변경, 삭제 검증은 격리 환경에서 한다.

## 중지와 복구

별도로 예약한 세션이 있으면 일시 중지하고 신규 접수 경로를 닫는다. 진행 중인 작업이 끝나거나
점유 시간이 지나면 포털과 관리자 화면, 게이트웨이, account 순으로 이전 버전으로
돌린다. 기존 문의, 소유권 비교 키와 Flyway 이력을 유지한다. 이전 버전의 Flyway가
상위 버전을 허용하는지는 배포 전에 확인한다. 새 테이블을 삭제하거나 적용된 마이그레이션을 다시 쓰지 않는다.
복구 후 대기 건수, 중복 결과와 계정별 조회 범위를 다시 확인한다.

## 운영 설정

| 위치 | 설정 | 역할 |
|---|---|---|
| gateway | `support.ip-secret` | IP 집계와 접수 시도 집계에 쓰는 키 |
| gateway와 account | `support.gateway-token` | 문의 API를 호출하는 게이트웨이 인증 |
| gateway | `support.trusted-proxy-addresses` | X-Real-IP를 덮어쓰는 신뢰할 프록시 주소 목록 |
| account | `support.owner-secret` | 계정과 기존 문의를 연결하는 전용 키 |
| account | `support.worker-token` | 내부 처리 API 인증 |
| account | `support.text-enabled` | 기본값은 true. false로 바꾸면 새 문의는 선택 항목만 받는다. |

키와 토큰은 각각 32자 이상으로 별도 생성하고 저장소에 넣지 않는다. 소유권 키를
교체하면 기존 문의 조회와 탈퇴 시 삭제에 영향을 주므로 먼저 이전 계획을 세운다.
IP 집계는 1시간, 계정 집계는 24시간이 지난 뒤 정리 대상이 된다. 기본 5분마다
종류별 최대 1,000건씩 정리하므로 만료 시각과 실제 삭제 시각은 다를 수 있다.
종료한 문의는 90일 뒤부터 정리한다. 삭제된 글은 앱을 이전 버전으로 돌려도 복구되지 않는다. 회원 탈퇴 시 해당 회원의 문의와 권한을 삭제한다.

작성자는 `https://1989v.com/support/mine`에서 확인한다. 운영자는 Cloudflare Access와
앱 로그인 후 `https://admin.1989v.com/support`에서 확인한다. 기존 포털의
`/support/admin`은 새 주소로 이동한다. 외부 호스트에서 관리 API를 호출하면 404를 반환한다.
운영자 알림은 관리 화면에 표시한다. 외부로 알림을 보내지 않는다.

## Codex 세션에서 처리하기

[대기열 명령 설정](../../../scripts/support/README.md)을 마친 뒤 직접 연 세션이나
운영자가 예약한 세션에서 다음과 같이 요청할 수 있다.

> 비공개 문의 대기열에서 한 건을 가져와 검토해 줘. 일반 계정과 광고·협업 건은
> 운영자 확인으로 남겨 줘. 수정 검토가 허용된 건은 관련 코드를 확인하고 점검할 항목을
> 기록해 줘. 선택한 항목만으로 판단하기 어려우면 운영자 검토로 남겨 줘.

세션에서 `python3 scripts/support/consume.py claim`을 실행하면 한 건을 맡는다.
대기 건이 없으면 종료한다. `show`로 검토 대상과 가능한 결과를 확인하고
`finish`에 결과 코드를 지정한다. 일시적인 오류로 검토를 마치지 못하면 `retry`로
돌려보낸다. 이 명령들은 대기열 상태만 바꾼다. 회원에게 답변을 보내거나 코드를
변경하고 배포하는 동작은 포함하지 않는다.
