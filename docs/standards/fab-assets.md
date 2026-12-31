# Fab 에셋 선정과 표면 제작

3D 배경의 재질과 주변 소품을 고를 때 쓴다. [CG맨의 잠실 만들기 영상](https://www.youtube.com/watch?v=Oa-OJjoJdRk)에서 착안했다. 공개 미리보기로 확인한 장면은 3장에 적었다. 아래 제품과 제작법은 이 프로젝트에 맞춰 고른 추천안이다. 게임은 `docs/standards/game-standard.md`, 관광지 모형은 `docs/standards/diorama-guide.md`의 조건을 먼저 지킨다.

## 1. 다운로드와 구매 전에 확인할 것

Quixel은 [2026-11-05 Megascans 무료화](https://quixel.com/news/update-megascans-are-going-free-again)를 발표했다. 무료 표시는 가격 정보다. 사용할 제품을 받을 때 적용된 라이선스와 배포 조건을 따로 확인한다. 예전에 Bridge나 Quixel에서 받은 파일은 [당시 이용 조건](https://dev.epicgames.com/documentation/en-us/fab/purchasing-and-downloading-assets-in-fab)을 확인하고, 새 Fab 사용권과 섞어 판단하지 않는다.

| 확인할 것 | 남길 기록과 판단 |
|---|---|
| 제품과 가격 | 제품 URL, 제작자, 제품 이름·버전, 확인일, 무료 여부 |
| 사용권 | 받은 경로·날짜, 선택한 라이선스 원문·버전과 증빙, 변형·프로젝트 배포 허용 범위 |
| 도구와 포맷 | glTF·FBX·텍스처 등 실제 파일 구성, 단위와 축. UE-Only, Reference Only, UE 전용 포맷은 Three.js·Unity 원본 후보에서 제외 |
| 공개 파일 | 웹에서 내려받는 메시·텍스처를 원본 수준으로 재사용할 수 있는지. 조건 확인 전에는 그런 파일을 배포 대상에서 제외 |
| 프로젝트 제약 | CC0 전용 게임인지, 디오라마의 재배포·변형·AI 사용 허용 근거가 있는지 |
| AI 관련 조건 | [NoAI 등 별도 제한](https://dev.epicgames.com/documentation/fab/licenses-and-pricing-in-fab)과 실제 이용 목적. AI 코딩 도구 사용과 에셋을 학습·생성에 쓰는 일을 구분 |

[Fab Standard License](https://www.fab.com/eula)는 호환 도구와 상용 프로젝트에서의 이용을 허용하지만 에셋 단독 재배포는 허용하지 않는다. 압축이나 포맷 변환만으로 공개 원본 배포가 허가되지는 않는다. 프로젝트에 포함할 수 있다는 문장만으로 웹에 원본을 공개해도 된다고 판단하지 않는다. 조건을 충족하기 어렵거나 불명확하면 CC0 자료나 직접 만든 재질로 바꾼다.

공개 `CREDITS.md`에는 제품·제작자·출처·라이선스와 필요한 변경 표시를 적는다. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)은 저작자와 출처, 라이선스 링크, 변경 여부를 밝힌다. 계정·주문·사용권 증빙은 비공개 기록에 두고 공개 크레딧에 넣지 않는다. 디오라마 자료는 `docs/architecture/data-sources.md`에도 출처, 라이선스, 받는 방법을 기록한다. 크레딧 작성이 사용권 확인을 대신하지 않는다.

## 2. 먼저 살펴볼 무료 후보

다음 Quixel Megascans 제품은 2027-01-01 공식 제품 페이지에서 Free 표시를 확인했다. 개별 라이선스는 취득할 때 확인한다. 이 표는 사용 승인이 아니다. 표면·데칼 네 제품은 texture set과 glTF를 제공하며, 필요한 채널이 실제 파일에 있는지 확인한다.

| 후보 | 실측 크기·파일 정보 | 먼저 시험할 곳 |
|---|---|---|
| [Damaged Asphalt](https://www.fab.com/listings/bec876f3-e72a-474e-9a9c-4dcef0600658) | 스캔 2×2 m. Normal, Roughness, Basecolor, Displacement 등 | 아스팔트 표면과 드러난 골재 |
| [Stained Concrete Wall](https://www.fab.com/listings/cf2ad635-6e76-48bc-94c7-bc3ef27332c2) | 스캔 1×1 m. Normal, Roughness, Basecolor, Displacement 등 | 콘크리트 벽의 바탕과 얼룩 |
| [Concrete Crack](https://www.fab.com/listings/382cdfaa-dc12-4175-bdaa-a1a9a97441a2) | 데칼 2×0.5 m. Opacity, Normal, Roughness 등 | 사진에 보이는 국소 균열 |
| [Industrial Decal Leak 18](https://www.fab.com/listings/9dab0186-2ae3-4dad-9337-1c7b221f58b7) | 데칼 0.5×1 m. Basecolor, Opacity, Specular만 | 배수구 아래로 흐른 물때. 없는 노멀·거칠기를 있다고 가정하지 않는다 |
| [Cement Bollard](https://www.fab.com/listings/0b311ecb-ed89-48e8-866c-67bbcfb87c62) | 0.30×0.34×0.67 m. Open mesh, glTF·FBX | 주변의 낮은 콘크리트 소품. 열린 면과 바닥 접합 확인 |

공개 원본이 필요한 경우 [Poly Haven의 CC0 조건](https://polyhaven.com/license)을 확인하고 [Concrete Pavement 03](https://polyhaven.com/a/concrete_pavement_03)(너비 2.1 m), [Concrete Rock Path](https://polyhaven.com/a/concrete_rock_path)(너비 2 m)를 대안으로 검토한다. [Concrete Road Barrier 02](https://polyhaven.com/a/concrete_road_barrier_02)는 폭 1.6 m, glTF·FBX, 43K 삼각형으로 표기된 소품이다. 공개 웹게임의 사용권 조건이 맞아도 이 소품은 단순화한 뒤 작은 구간에서 성능을 확인한다. 디오라마 재질은 이름이 같아도 현장의 색과 줄눈, 돌 크기가 맞는지 사진과 견준다.

## 3. 낡고 울퉁불퉁한 표면을 만드는 순서

배경 제작(Environment Art)은 형태와 배치, 재질을 함께 다루는 작업이다. 지오메트리 모델링(Geometry Modeling)은 실제 형태를 바꾼다. 물리 기반 렌더링(Physically Based Rendering, PBR)은 재질과 빛의 상호작용을 계산한다. 웨더링(Weathering)은 마모와 오염처럼 시간이 남긴 흔적을 만드는 작업이며 형태와 재질 양쪽을 쓴다. 아래 기법은 선택지다. 현재 코드의 지원 여부는 따로 확인한다.

옆에서 본 윤곽이나 가림이 달라지면 메시를 고친다. 윤곽은 같은데 빛을 따라 음영이 달라지면 노멀·범프를, 반사 범위와 선명도가 달라지면 러프니스를 본다. 조명을 바꿔도 남는 색과 국소 흔적은 바탕색과 마스크·데칼로 나눈다.

### 형태를 만드는 기법

| 한국어 명칭 · 영문 검색어 | 무엇을 바꾸며 언제 쓰나 | 현장과 검수에서 구분할 것 |
|---|---|---|
| 블록아웃 · Blockout | 단순한 덩어리로 길 폭, 건물 높이, 빈 공간과 가림을 먼저 맞춘다 | 디오라마는 사진의 같은 시점, 게임은 목표 그림과 플레이 카메라에서 보이는 크기로 확인 |
| 모듈러 모델링 · Modular Modeling | 기둥·계단·보도 같은 단위를 만들어 조합한다 | 실제로 반복되는 구조에 쓴다. 고유한 석축·기와·절벽 형태를 같은 부품으로 대신하지 않는다 |
| 베벨 · Bevel / 깨짐 표현 · Chipping | 베벨은 모서리에 폭을 주고, 치핑은 깨져 나간 조각과 패임을 만든다 | 비스듬히 보아도 남는 모서리 폭과 깨짐은 메시로 만든다. 모든 모서리를 같은 폭으로 깎지 않는다 |
| 변위 매핑 · Displacement Mapping | 높이 값으로 정점을 이동해 실제 표면과 윤곽을 바꾼다 | 굴곡을 표현할 만큼 정점이 있어야 한다. 충돌 형상은 별도로 맞춘다 |
| 하이폴리→로우폴리 노멀 베이킹 · High-to-Low Normal Baking | 세밀한 모델의 표면 방향을 적은 면의 모델용 노멀 맵에 굽는다 | 면 수를 줄이면서 잔결을 남긴다. 저해상도 메시의 외곽과 충돌은 바뀌지 않는다 |

공식 참조는 [Substance 3D Painter의 베이킹](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/baking/baking)을 본다.

### 재질 채널과 요철 표현

| 한국어 명칭 · 영문 검색어 | 무엇을 바꾸며 언제 쓰나 | 실제 형태와 다른 점 |
|---|---|---|
| 바탕색 · Base Color / 금속성 · Metalness | PBR에서 재료의 색과 금속 여부를 정한다 | 빛과 그림자를 색에 과하게 칠하지 않는다. 콘크리트의 젖음은 금속성으로 만들지 않는다 |
| 거칠기 · Roughness | 미세한 표면 거칠기에 따른 반사 퍼짐을 정한다. 낮을수록 반사가 선명해진다 | 닳아 반들한 부분과 거친 부분을 나눈다. 색만 어둡게 만든 얼룩과 구분 |
| 주변광 차폐 · Ambient Occlusion, AO | 틈과 접촉부에 닿는 간접광이 줄어드는 정도를 담는다 | 먼지 자체를 뜻하지 않는다. 오염색이나 직접광 그림자를 대신하지 않는다 |
| 노멀 매핑 · Normal Mapping | 맵에 담긴 법선 방향으로 조명 계산을 바꿔 잔결을 보인다 | 외곽·실제 깊이·충돌은 바꾸지 않는다 |
| 범프 매핑 · Bump Mapping | 높이 맵의 기울기로 법선을 바꿔 음영을 만든다 | 높이 값을 써도 정점은 움직이지 않는다. 외곽과 충돌은 그대로다 |
| 시차 차폐 매핑 · Parallax Occlusion Mapping, POM | 시선 방향과 높이 값으로 텍스처 좌표(UV)를 옮겨 패임과 가림이 있는 듯 보이게 한다 | 메시 외곽과 충돌은 그대로다. 비스듬한 시점의 경계와 비용을 확인한 뒤 도입 |
| 높이 맵 · Height Map | 높이 데이터다. 범프·변위·POM 중 어디에 연결하느냐에 따라 결과가 다르다 | 파일에 Height가 있다는 이유만으로 실제 깊이가 생겼다고 보지 않는다 |

[PBR 재질 원리](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine), [Three.js 재질 채널](https://threejs.org/docs/pages/MeshStandardMaterial.html), [Unity의 POM 설명](https://docs.unity3d.com/kr/Packages/com.unity.shadergraph%4010.8/manual/Parallax-Occlusion-Mapping-Node.html)을 참고한다. 다른 엔진의 기능 설명을 현재 웹 코드의 지원으로 간주하지 않는다.

### 마모와 오염을 배치하는 기법

| 한국어 명칭 · 영문 검색어 | 무엇을 바꾸며 언제 쓰나 | 현장에서 고르는 기준 |
|---|---|---|
| 모서리 마모 · Edge Wear / 곡률 마스크 · Curvature Mask | 돌출부 후보를 찾아 색·거칠기·깨짐을 조절한다 | 곡률은 후보를 고르는 근거다. 실제 접촉과 발길이 없는 모든 모서리에 마모를 넣지 않는다 |
| 찌든 때 · Grime / 빗물 자국 · Rain Streaks | 쌓인 오염과 중력 방향으로 흐른 자국을 만든다 | 틈의 오염, 배수구 아래의 흐름, 마른 얼룩과 현재 젖은 반사를 구분 |
| 데칼 · Decal / 마스크 · Mask | 데칼은 국소 자국을 표면에 얹는 방법이고, 마스크는 적용 범위와 강도를 정하는 값이다 | 자국 위치와 퍼짐을 각각 제어한다. 고정 얼룩은 가능하면 바탕에 미리 합쳐 투명 면 중첩과 깜빡임을 줄인다 |
| 버텍스 페인팅 · Vertex Painting / 재질 혼합 · Material Blending | 정점에 칠한 값 등으로 돌·흙·젖은 면의 재질 비율을 섞는다 | 정점 간격이 혼합 경계의 정밀도를 제한한다. 줄눈과 물길처럼 경계가 좁으면 별도 마스크도 검토 |
| 넓은 범위의 재질 변화 · Macro Variation | 바탕 무늬보다 큰 색·거칠기 변화를 겹쳐 반복을 덜 보이게 한다 | 물길 방향과 규칙적인 줄눈을 유지하고, 포트홀·균열은 반복 바탕에서 분리 |
| 텍셀 밀도 · Texel Density / 무늬의 실제 크기 · Real-World Texture Scale | 텍셀 밀도는 표면의 단위 길이당 텍셀 수(texels/m)이며, 실제 크기는 무늬가 차지하는 미터 단위다 | 해상도를 올리는 것과 돌·골재 크기를 맞추는 것은 별개다. 둘 다 확인 |
| 삼면 투영 · Triplanar Mapping | 여러 축에서 투영한 무늬를 섞어 복잡한 표면의 늘어짐을 줄인다 | 바위의 UV 늘어짐을 줄이는 후보다. 층리 방향이나 투영 경계까지 자동으로 맞춰 주지는 않는다 |

공식 참조는 [오염 생성](https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/effects/generators/dirt), [정점 페인팅](https://dev.epicgames.com/documentation/en-us/unreal-engine/mesh-paint-tool-reference-in-unreal-engine), [데칼의 용도](https://dev.epicgames.com/documentation/en-us/unreal-engine/decal-materials-in-unreal-engine)를 본다. Unreal의 데칼 동작을 웹 지원으로 간주하지 않는다.

### 적용 순서

1. 블록아웃으로 큰 윤곽과 비례를 맞춘다. 디오라마는 실제 사진과 카메라를 맞추고, 게임은 목표 그림과 화면에 보이는 크기를 기준으로 한다. 길 폭, 계단 높이, 기와 골과 절벽 층리는 형태로 만들고 외부 소품으로 고유 구조를 대신하지 않는다.
2. 기존 공용 재질을 먼저 확인한다. `portal-fe/src/pages/place/tour3d/diorama/surface.glsl.ts`와 `material.ts`가 있는 작업본에서는 `weather`, `dBump`, `gRough`, `noiseTexture`의 색 변화·표면 기울기·거칠기 표현을 읽고 부족한 부분만 보완한다.
3. 넓은 얼룩, 국소 자국, 잔결 순으로 마스크를 쌓는다. 디오라마는 사진 속 물길과 동선, 게임은 목표 그림과 식별성으로 위치를 정한다. 마지막에 작은 골재와 잔균열을 넣는다.
4. 옆에서 본 윤곽과 가림은 메시로, 얕은 잔결은 노멀·범프로, 반짝임과 젖음은 거칠기로 나눈다. 변위와 POM은 필요한 깊이와 비용을 확인한 뒤 검토한다. 시각 효과와 실제 충돌을 따로 맞춘다.
5. 제품의 미터 단위를 맞춘다. 계산 예로 도로 폭이 6 m면 폭 2 m 바탕 무늬는 세 번 들어간다. 이는 잠실 실측값이 아니다. 바탕과 얼룩의 크기·위치는 달리하고 물의 흐름 방향은 지킨다. 기와와 절벽의 고유 결을 무작위 노이즈로 흐리지 않는다.
6. 같은 카메라·조명에서 바꾸기 전후를 비교한다. 축소 화면에는 큰 재료 차이가 남아야 하고, 디오라마는 표면에서 2.5 m까지 다가가 본다. 회전할 때 반복 줄무늬, 데칼의 떠 보임·깜빡임, 잔결의 반짝임이 생기면 강도와 반복을 줄이고 밉맵·필터를 확인한다. 사진 대조와 시각 완성도, 성능 결과를 구분한다.

### 가까이 보는 표면 예

| 대상 | 기법 조합과 작업 지시 | 옆과 회전 시점에서 검수 |
|---|---|---|
| 낡은 돌계단 | 블록아웃으로 높이를 맞추고, 베벨·치핑으로 깨진 계단 코를 만든다. 발길 마스크로 닳아 반들한 중앙의 러프니스를 낮추고 발길 밖의 거친 면은 유지한다. 잔결은 노멀·범프로 더한다 | 모서리 윤곽이 실제로 깎였는지, 중앙만 반사가 좁고 선명한지 본다. 노멀과 거칠기만으로 모서리가 깎인 듯 처리하지 않는다. 충돌이 계단과 맞는지 별도 확인 |
| 보수한 밝은 콘크리트의 누수 | 빗물 자국 마스크의 시작점을 배수구에 고정한다. 중력 방향으로 폭과 진하기를 불규칙하게 끊고 아래 경계에서 끝낸다. 마른 얼룩은 바탕색에 남기고 현재 젖은 부분만 러프니스를 낮춘다 | 자국이 벽에서 떠 보이거나 같은 투명 면끼리 깜빡이지 않는지 본다. 마른 때가 젖은 반사처럼 빛나지 않는지 조명 방향을 바꿔 확인 |
| 보도와 깨진 연석 | 모듈러 보도로 규칙적인 줄눈을 맞춘다. 연석의 큰 깨짐은 치핑, 잔결은 노멀·범프를 쓴다. 마스크로 국소 균열을 배치하고 넓은 범위의 재질 변화로 반복을 줄인다 | 가지런한 보도와 불규칙한 깨짐이 구별되는지, 연석 윤곽과 바탕 무늬 크기가 맞는지 본다. 축소 화면에서도 같은 얼룩이 나란히 반복되지 않아야 한다 |

### 잠실 장면에 적용하면

공개 [대표 이미지](https://i.ytimg.com/vi/Oa-OJjoJdRk/maxresdefault.jpg)에는 호숫가의 굽은 물가와 가로수길, 왼쪽의 낮은 놀이시설, 오른편의 위로 좁아지는 유리 타워가 보인다. 먼 건물군은 대비가 낮고 [수면 근경 미리보기](https://i.ytimg.com/vi/Oa-OJjoJdRk/hq3.jpg)에서는 잔물결 때문에 반사상이 잘게 끊긴다.

제작할 때는 물가 선과 가림 순서, 건물의 높이 차부터 맞춘다. 물은 수평을 유지하고 잔물결은 반사 방향을 흔드는 데 쓰며, 가까이 볼 표면에만 요철을 더한다. 먼 건물의 대비와 유리 반사는 따로 조절한다. 이는 공개 이미지 관찰에서 얻은 적용안이다.

## 4. 작은 구간에서 채택 여부를 정한다

게임은 첫 2분에 들어갈 배경 소품 한 종류로 시작한다. 파일은 로컬에 두어 외부 요청 없이 확인한다. 플레이 카메라에서 원근과 크기를 보고, 소품이 길을 막거나 보이는 면과 충돌 범위가 어긋나는지 직접 움직여 본다. 주인공·적·위험의 식별성, 휴대폰 조작과 성능은 `docs/standards/game-standard.md` 통과 조건 8~10으로 검사한다. 장식의 요철이 플레이에 필요한 표시를 가리면 줄인다. 무거우면 텍스처 해상도·채널·면 수를 줄이거나 단순한 소품으로 바꾼다. 실제 기기에서 재지 않은 성능은 통과로 적지 않는다.

디오라마는 대표 한 곳의 바뀐 표면만 먼저 비교한다. 같은 재질은 공용 파일을 쓰고 `docs/standards/diorama-guide.md` 8장의 용량과 서빙 상한을 유지한다. 같은 지침 10장의 완료 조건에 따라 실제 사진, 고정 시점의 축소·근접 화면과 회전 결과를 확인한 뒤 다른 장소에 넓힌다.
