# 에셋 출처

바이너리는 레포에 넣지 않는다. 아래 방법으로 원본을 `assets-raw/` 에 받거나 만들고, `node tools/pack-assets.mjs` 가 게임이 받는 모양으로 줄여 `public/assets/` 에 쓴다.

줄이는 기준은 화면에 보이는 크기다. 그림은 1024px WebP(늘 발밑에 보이는 바닥만 2048px), 거칠기처럼 색이 아닌 그림은 그 절반, 형상은 meshopt 압축, 하늘은 사진 한 장과 빛만 내는 512px HDR 이다. 인물에서는 화면에 그리지 않는 치아·혀·속눈썹을 뺀다.

| 무엇 | 출처 | 라이선스 | 받는 방법 |
|---|---|---|---|
| 하늘 HDRI, 바닥·벽 재질, 소품 모델 | [Poly Haven](https://polyhaven.com) | CC0 | `npm -w fp run assets`. 목록은 `assets.manifest.json` |
| 악세서리 가운데 해머(`sledgehammer_01`), 대거(`ornate_medieval_dagger`), 더블탭(`service_pistol`), 월(`kite_shield`), 주워 쓰는 물건 가운데 야구 방망이(`baseball_bat`), 큰 망치(`sledgehammer_01`), 권총(`service_pistol`), 소화기(`korean_fire_extinguisher_01`), 보호 조끼(`life_jacket`)의 모델과 무기 재질(`rusty_metal_02`, `oak_veneer_01`, `brown_leather`) | [Poly Haven](https://polyhaven.com) | CC0 | 위와 같다. 나머지 악세서리와 물건은 `src/actors/weapons.ts` 가 짓는다 |
| 인물의 몸, 피부, 옷, 머리, 눈 | [MakeHuman](http://www.makehumancommunity.org) 기본 묶음 `makehuman_system_assets_cc0` | CC0 | `tools/character/build_fighter.py` 가 Blender 와 MPFB 로 GLB 를 만든다 |
| 날아가기·일어나기·구르기 동작(`src/actors/reacts.ts`) | 아래 줄과 같은 Mesh2Motion 의 `hit-knockback`·`laytoidle`·`roll` | CC0 | `node fp/tools/reacts.mjs` 가 표로 옮긴다. 표는 레포에 있다 |
| 걷기·뛰기 동작(`src/actors/gaits.ts`) | [Mesh2Motion](https://github.com/Mesh2Motion/mesh2motion-app) 의 사람 동작 `walk`·`jog`·`sprint` (커밋 `342da14`) | CC0 (`LICENSE-CC0.MD`, 모델·뼈대·동작) | `node fp/tools/gait.mjs` 가 받아서 표로 옮긴다. 표는 레포에 있어 따로 받을 필요가 없다 |

- MPFB 는 인물을 만드는 도구로만 쓴다(GPL-3.0). 게임에는 만들어진 GLB 만 들어간다.
- 도심 맵의 컨테이너 옆면(`container_side`), 덮개 씌운 차(`covered_car`), 시멘트 포대(`cement_bag`)도 Poly Haven 의 CC0 다. 크레인, 비계, 안전망, 목재는 `src/world/annex.ts` 가 짓는다.
- CC0 는 출처 표시 의무가 없다. 그래도 여기에 적어 둔다. 여기 없는 에셋은 쓰지 않는다.
