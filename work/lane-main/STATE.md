# 합치기와 배포 (lane-main)
- 체크아웃 `~/IdeaProjects/msa-diorama`, 브랜치 `lane/all`. 원격 사본 `diorama/next`(구운 파일 포함). `portal-fe/public/games` 의 변경 표시는 서브모듈 포인터라 담지 않는다
- 2027-01-01 21:30: 완성 101 / 182. 배포된 디오라마 커밋 `a83f48c44`(92곳). 배포 대기: 수성못 1115613, 사유원 2815446, 국립중앙박물관 129703, 만천하 2519536, 엑스포 2037308, 한빛탑 125994, 간절곶 128022, 세종호수공원 1946955, 송도 2465107 + 태화강 속도 + 장태산 바닥 + 수원화성 404 수정
- 그림은 통과했지만 첫 화면이 느려 세지 않는 곳: 간월재 2723688(경주 갈래가 가볍게 고치는 중). 합쳤지만 아직 굽지 않은 곳: 서문시장 132532, 순천만습지 126730, 세종수목원 2675068
- 배포는 2027-01-02 12:10 KST 뒤. `rel/wait-free.sh "2027-01-02 12:10" 90 0.486` 이 저장 공간을 다시 잰다
- 배포 순서: origin/main 합치기(게임 서브모듈 체크아웃 `87c84b53` 로 맞춤) → `bash $T/rel/prepush.sh` 전부 초록 → `node portal-fe/scripts/diorama/upload-size.mjs` → `free-tier.sh <올릴 MiB + 50> 0.486` 이 OK → `git cherry -v origin/main HEAD` → 진행 중인 images 실행이 없는지 → `git push origin lane/all:main` → `packs-live.mjs a83f48c44 <새 커밋>` 과 수원화성 두 파일 200 확인 → 다른 두 세션에 커밋 번호와 잰 용량 알리기
- 둘째 인수 0.486 은 직접 지운 이미지가 48시간 동안 계속 세어지는 몫이다. 2027-01-02 20:24 KST 가 지나면 뺀다
- 옛 모습으로 둔 곳: 채석강 128982, 천지연 126438. 본 작업 공간에서 다시 굽지 않는다
- 갈래를 합칠 때: `mergestep.py <갈래> --from $(git merge-base HEAD lane/<갈래>)` → `bake-one.sh <장소> <이름>` → 사진과 나란히 보기 → `bench.sh` 로 경복궁과 함께 재기(1.5배 이하) → packs·packs.json·hours.json 커밋 → `bash $T/save.sh main`
- 옛 디오라마 백업: 비공개 공용 백업 레포 `1989v/backup-archive` 의 `dioramas/`(로컬 `~/IdeaProjects/backup-archive`). 경주·제주 지역 지도는 서비스에 아직 있고, 내릴지 사용자가 정한다

## 2027-01-02 00:30
- 청계천 129507 본선 반영. 땅보다 낮은 바닥이 있는 모형 92개의 빛을 `tools/rel/relight.py` 로 다시 구워 28곳을 다시 묶었다
- 간월재 2723688 의 바탕 파일이 1400.4 KB 로 상한(1400)을 조금 넘어 packs.test 한 건이 빨갛다. lane-gyeongju 가 억새·숲을 줄여 보내면 풀린다. 안 오면 배포 전에 `git checkout 896efd0a2` 의 그 장소 묶음으로 되돌린다
- main 은 설악산 125586 을 lane-jeolla 에서 만드는 중
