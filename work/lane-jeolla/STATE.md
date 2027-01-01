# 전라와 그 밖 (합치는 세션이 직접 만드는 갈래)
- 체크아웃 `~/IdeaProjects/msa-diorama-jeolla`, 브랜치 `lane/jeolla`, 원격 사본 `diorama/lane-jeolla` (`bash ~/.cache/msa-diorama/tools/save.sh jeolla`)
- 끝난 곳: 임진각 127548, 순천만국가정원 1919548, 오동도 129152, 엑스포 2037308, 송도 2465107
- 송도: 코드 `songdo.py`, 자리는 `$S/sd.py` 가 쓴다(`PYTHONPATH=. python $S/sd.py`). 지도 `sd/osm.json`, 먼 건물 `sd/far.json`, 기준 사진 `sd/big/12.jpg`, 마지막 그림 `sd-12/`
- 하던 곳: 인천 차이나타운 264512, 송월동 동화마을 1938168 과 땅이 겹쳐 한 구역으로 만든다
  - 원점 37.4757, 126.6188. 지도 `ct/osm.json`, 항공 `ct/all.jpg` `ct/c.jpg`(`ct_air.py`), 사진 목록 `ref-ct/list.json`(448장, 라이선스 포함), 작은 사진 `ref-ct/th/`
  - 지도에 없는 건물이 많다. 거리 앞면은 사진에서 읽는다
- 다음: 월미공원 879086, 양림동 2603494, 섬진강기차마을 128578, 퍼플교 2662745, ACC 2009775, 태권도원 1904335, 목포 해상케이블카 2606207, 무등산 2795061. 환구단은 덕수궁·명동과 함께(`ref-hw/`)
- 함정: 언덕이 없는 땅도 표고 자료를 따라 1 m 넘게 오르내린다. 길을 평평하게 깔려면 구역에 `level` 을 적는다. 파낸 물길은 `water` 재질이라 `pondtone` 이 먹게 고친 뒤부터 색이 바뀐다

## 2027-01-02 청계천 129507 완료 (lane/jeolla dd5a9c079)
- 생성기 `cgc.py`(구역·장소 배치), 모듈 `cheonggye.py` `cheongtower.py`, 굽기 `gc.sh <폴더>`, 시점 `cgshots.txt`, 대조표 `ref-cg/pair.jpg`
- 첫 화면 10.3 ms, 경복궁 8.4 ms. 한낮 12시가 물길에 해가 가장 잘 든다
- 땅보다 낮은 바닥은 `bake.openground` 가 빛을 살린다. 구역 `channels` 의 `floor` 는 보는 사람이 내려갈 수 있는 높이
- 추정: 건물 높이 일부, 폭포 높이, 꽃 상자 간격, 지하 구조. 임시 조형물(분홍 인형, 바람개비, 파라솔)은 만들지 않았다
- 다음: 없음. 본선 합치기와 검수만 한다
