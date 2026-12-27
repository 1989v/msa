<!-- source: game/domain/src/main/kotlin/com/kgd/game/domain/territory/, game/feature/src/main/kotlin/com/kgd/game/, docs/specs/2026-10-18-territory-lab/online-spec.md -->
# ADR-0104: Territory — CPU authoritative shared world

Status: Accepted for implementation,2026-10-18. User explicitly approved actualonline/curve/CPU-only implementation. Deployment is not authorized by this ADR.

## Context

ADR0088's last-one host-authority relay caps seats20 and locks joins afterstart. Territory requires anytimejoin, AI fillunder30, a100participant verification target and largeworld. Reusing or expanding that lobby's semantics would regress existinggames. Curvepreview benchmarks establish smallmotioncost but fullworldfloodfill scaleswitharea; they do notprove multiplayercapacity.

## Decision

Add an isolated exact territoryWS route in existing game:feature hosted bycontent:app. Keep existingrelayprotocol and its game rules unchanged. Pure game:domain simulation owns positions/collision/land. Existingprofile API supplies identity through a shortlivedone-use HTTPticket redeemed in firstWSframe, because existingguestcookie is scoped to/api/v1/games. No newDB/service/GPU/broker.

Default4096² world uses sparse64²chunks and1unitoccupancy; smoothcontinuousmovement is independent ofoccupancyresolution.40Hzsimulation,10Hznearbyversionedsnapshots withclientprediction. Capturework andAIplanning have pertickbudgets; no synchronousfullworldscan. Incrementalcapturemust guard againststaleownership andboundcommitwork.100participant benchmarks include serializationandactualsocketfanout.

## Tradeoffs and boundaries

A single authoritative in-memory coordinator means a single active world-owner process. Existing deployments must route this endpoint to one designatedinstance; runningmultipleowners silently producesdifferentworlds and is unsupported. Deploymentconfiguration and horizontalownershiphandoff require separate rolloutreview; no deployment changes now. Processrestart losesworld; no durableterritory/offlineretention promise. Serverauthoritative world costsCPU whereasrelayonly doesnot, so measuredcapacity ratherthanunlimitedclaims. GPU server is neitherrequirednorused.

Alternatives: hostrelay rejected duehostdeparture/latejoin/largeauthoritativestate; newNode service rejected becauseexistingJVMhost canownsimulation withoutnewinfrastructure; densewholeworldper-capturefill rejected duequadraticmapgrowth. Othergames remaingoverned byADR0059/0088; this is a scoped newgame exception to relay-only gameplay, not replacement.

## Lobby standard exception

The user's explicit anytime-join persistentworld requirement overrides docs/standards/online-versus-lobby.md's five-entry matchlobby/no-midmatchjoin for thisgame only. Territory has one worldentry/leave/respawn flow, nohost/startcountdown/roomcode. Othergames' lobby remainsunchanged. Serverprofile naming follows laterADR0102, notolderlocalStorage-authority wording inlobbystandard.

## Approved OCI rollout exception — 2026-10-18

The user approved a single-server replacement, including a brief outage for the
content-hosted game/place/blog APIs and a world reset. In the OCI overlay only,
content remains at one replica and uses `Recreate` after the global surge patch.
This waits for the old process to terminate before creating its replacement.
RollingUpdate with zero surge would still allow a terminating owner to overlap.
Other Deployments retain their existing rollout policy. Manual scaling, parallel
content Deployments and owner handoff remain unsupported. A dedicated game host
would require a separate design. This exception supersedes the earlier rollout
review deferral for this approved OCI release.

## Rollout exception withdrawn — 2026-12-28

content 도 다른 Deployment 와 같은 무중단 롤아웃(ADR-0075)으로 되돌린다(사용자 승인). `Recreate` 는 `woodland` 와
`season-walk` 에만 남는다.

- **이유.** content 에는 place·game·blog·ranking API 가 함께 산다. 배포마다 네 도메인이 1분가량 끊겼고, 배포가 잦은 날에는
  하루 8번이었다. 그 대가로 지키던 Territory 는 플레이 기록이 모두 9건이고 마지막이 2026-11-11 이다.
- **받아들이는 것.** 새 파드가 준비된 뒤 옛 파드가 끝날 때까지(preStop 5초 + 종료 유예, 최대 50초쯤) 월드가 둘이다.
  그동안 들어온 사람은 새 월드에, 하던 사람은 옛 월드에 있다가 연결이 끊긴다. 화면은 끊기면 「다시 연결」을 보인다.
  배포가 월드를 초기화하고 진행 중인 대전 방을 끊는 것은 전과 같다.
- **바뀌지 않는 것.** replicas 는 1 이다. 늘리면 겹침이 상시가 되므로 여전히 지원하지 않는다.
- **새로 지킬 것.** content 의 마이그레이션도 가산적이어야 한다(ADR-0075 전제) — 옛 파드가 새 스키마로 잠시 요청을 받는다.
- **되돌릴 때.** Territory 에 사람이 늘어 겹침이 문제가 되면 content 전체를 `Recreate` 로 되돌리지 말고, 월드의 주인을
  Redis 임대로 정하거나 게임 서버를 따로 둔다.
