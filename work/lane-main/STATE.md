# 합치기와 배포 (lane-main)
- 체크아웃 `~/IdeaProjects/msa-diorama`, 브랜치 `lane/all`. 원격 사본 `diorama/next`(구운 파일 포함). `portal-fe/public/games` 의 변경 표시는 서브모듈 포인터라 담지 않는다
- 배포 대기: 54곳. 마지막으로 배포된 디오라마 커밋 `3e6519694`
- 배포 순서: `bash $T/rel/prepush.sh`(결과 `lane-main/prepush.log`) → `node portal-fe/scripts/diorama/upload-size.mjs` → `gh workflow run ocir-audit.yml` → `free-tier.sh <올릴 MiB + 50> 0.486` 이 OK → origin/main 합치기 → main 푸시 → ci, images 확인 → `node $T/rel/packs-live.mjs 3e6519694 <새 커밋>`
- 둘째 인수 0.486 은 직접 지운 이미지가 48시간 동안 계속 세어지는 몫이다. 2027-01-02 20:24 KST 가 지나면 뺀다
- 통과하지 못해 배포본에 옛 모습으로 둔 곳(`hold.py`): 한빛탑 125994, 간월재 2723688, 채석강 128982, 천지연 126438, 간절곶 128022
- 갈래를 합칠 때: `mergestep.py <갈래> --from $(git merge-base HEAD lane/<갈래>)` → FORCE=1 로 그 장소 굽기 → 사진과 나란히 보기 → 커밋 → `bash $T/save.sh main`
- 2027-01-01 11:36 KST 측정: 지금 9.51 GiB, 배포 후 9.73(기준 9.7)이라 대기. 지워진 이미지가 풀리는 시각: **17:28 KST 에 0.10**, 17:44~18:14 에 0.29, 18:41~19:14 에 0.04 안팎. `rel/wait-free.sh "2027-01-01 17:31" 230 0.486` 이 다시 잰다
- 배포 전 검사(7d65fc9b5): tsc 통과, vitest 는 부하 때문에 2건 실패했다가 따로 돌려 59건 통과, 출처 검사와 빌드 통과. 배포 직전에 전체를 다시 돌린다
