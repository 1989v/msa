/**
 * 히어로의 풍경 — 왼쪽으로 겹겹의 능선, 가운데 먼 산, 오른쪽 언덕 위의 등대와 굽은 길, 그 아래 물.
 * 아래쪽은 안개처럼 바탕에 녹아 검색창이 그 위에 겹친다. 장식이라 읽기 도구에는 숨긴다.
 * 밝은 정경에서는 시안의 풍경 그림(.hs-photo, Home.css 가 배경으로 건다)이 서고,
 * 어두운 정경에서는 아래 벡터 그림이 밤 풍경으로 선다 — 색은 Home.css 가 그림 색(--art-*)으로 준다.
 */
export default function HeroScene() {
  return (
    <div className="home-hero-scene" aria-hidden="true">
      <span className="hs-photo" />
      <svg viewBox="0 0 390 160" preserveAspectRatio="xMaxYMax slice" focusable="false">
        <defs>
          <linearGradient id="hs-g-peak" x1="0" y1="0" x2="0" y2="1">
            <stop className="hs-peak-a" offset="0" />
            <stop className="hs-peak-b" offset="1" />
          </linearGradient>
          <linearGradient id="hs-g-ridge" x1="0" y1="0" x2="0" y2="1">
            <stop className="hs-ridge-a" offset="0" />
            <stop className="hs-ridge-b" offset="1" />
          </linearGradient>
          <linearGradient id="hs-g-meadow" x1="0" y1="0" x2="0" y2="1">
            <stop className="hs-meadow-a" offset="0" />
            <stop className="hs-meadow-b" offset="1" />
          </linearGradient>
          <linearGradient id="hs-g-hill" x1="0" y1="0" x2="1" y2="1">
            <stop className="hs-hill-a" offset="0" />
            <stop className="hs-hill-b" offset="1" />
          </linearGradient>
          <linearGradient id="hs-g-water" x1="0" y1="0" x2="0" y2="1">
            <stop className="hs-water-a" offset="0" />
            <stop className="hs-water-b" offset="1" />
          </linearGradient>
          <linearGradient id="hs-g-tower" x1="0" y1="0" x2="1" y2="0">
            <stop className="hs-tower-a" offset="0.45" />
            <stop className="hs-tower-b" offset="1" />
          </linearGradient>
          <linearGradient id="hs-g-mist" x1="0" y1="0" x2="0" y2="1">
            <stop className="hs-mist-a" offset="0" />
            <stop className="hs-mist-b" offset="1" />
          </linearGradient>
          <filter id="hs-soft" x="-20%" y="-40%" width="140%" height="180%">
            <feGaussianBlur stdDeviation="1.6" />
          </filter>
          <filter id="hs-haze" x="-10%" y="-10%" width="120%" height="120%">
            <feGaussianBlur stdDeviation="0.5" />
          </filter>
          <filter id="hs-glow" x="-200%" y="-200%" width="500%" height="500%">
            <feGaussianBlur stdDeviation="5" />
          </filter>
        </defs>

        {/* 구름 — 가장자리를 흐린다 */}
        <g className="hs-cloud" filter="url(#hs-soft)">
          <ellipse cx="300" cy="22" rx="26" ry="7" />
          <ellipse cx="318" cy="15" rx="17" ry="7" />
          <ellipse cx="338" cy="23" rx="20" ry="6" />
          <ellipse cx="376" cy="54" rx="24" ry="6.500" />
          <ellipse cx="362" cy="49" rx="13" ry="5.500" />
          <ellipse cx="70" cy="36" rx="22" ry="5" opacity="0.6" />
        </g>

        {/* 먼 산 — 두 겹. 뒤의 것은 흐리게 */}
        <g filter="url(#hs-haze)">
          <path fill="url(#hs-g-peak)" opacity="0.55" d="M96 160 150 112c5-4 11-4 16 0l22 20 14-10c5-4 10-3 15 1l39 37z" />
          <path fill="url(#hs-g-peak)" d="M150 160 204 104c5-5 12-5 17 0l20 21 17-15c5-4 12-4 17 1l55 49z" />
        </g>

        {/* 왼쪽 능선 — 뒤는 청록, 앞은 풀빛 */}
        <path fill="url(#hs-g-ridge)" d="M-10 160c4-34 24-56 52-58 24-2 36 14 62 20 30 7 52 14 84 38z" />
        <path fill="url(#hs-g-meadow)" d="M-10 160c2-24 16-40 36-42 22-2 34 12 58 16 28 5 50 10 74 26z" />
        <g className="hs-leaf">
          <circle cx="10" cy="121" r="8" />
          <circle cx="22" cy="115" r="10" />
          <circle cx="35" cy="121" r="8" />
          <circle cx="60" cy="110" r="6" />
          <circle cx="69" cy="113" r="5" />
        </g>
        <g className="hs-leaf-light">
          <circle cx="19" cy="111" r="4.500" />
          <circle cx="8" cy="118" r="3.500" />
          <circle cx="58" cy="107" r="2.800" />
        </g>

        {/* 오른쪽 언덕 — 뒤의 둔덕, 앞의 큰 언덕 */}
        <path className="hs-hill-back" d="M250 160c14-34 44-58 86-62 24-2 44 2 64 10v52z" />
        <path fill="url(#hs-g-hill)" d="M222 160c22-36 62-66 112-70 26-2 46 2 66 9v61z" />

        {/* 물 — 언덕 아래로 들어온 만 */}
        <path fill="url(#hs-g-water)" d="M302 160c14-14 40-24 66-26 14-1 24 0 32 2v24z" />
        <path className="hs-ripple" d="M338 148c8-3 18-3 26-1M352 154c10-3 22-3 32-1" />

        {/* 굽은 길 — 등대에서 물가로 */}
        <path className="hs-path" d="M352 100c-16 6-6 14-24 20-18 6-36 12-48 40h30c8-18 24-24 42-30 20-7 12-18 12-30z" />

        {/* 언덕의 나무 — 등대 둘레와 비탈 */}
        <g className="hs-leaf">
          <circle cx="330" cy="98" r="9" />
          <circle cx="341" cy="101" r="7" />
          <circle cx="374" cy="97" r="10" />
          <circle cx="386" cy="103" r="8" />
          <circle cx="288" cy="122" r="7" />
          <circle cx="278" cy="128" r="5.500" />
          <circle cx="262" cy="138" r="5" />
        </g>
        <g className="hs-leaf-light">
          <circle cx="327" cy="94" r="4" />
          <circle cx="371" cy="92" r="4.500" />
          <circle cx="286" cy="119" r="3.200" />
          <circle cx="384" cy="99" r="3" />
        </g>

        {/* 등대 — 흰 몸에 산호색 지붕과 띠. 어두운 정경에서는 등에 불이 든다 */}
        <circle className="hs-lamp-glow" cx="357" cy="55" r="12" filter="url(#hs-glow)" />
        <path fill="url(#hs-g-tower)" d="M349.500 101 352.300 64h9.400l2.800 37z" />
        <path className="hs-band" d="M351.300 78h11.400l.400 5h-12.200z" />
        <rect className="hs-door" x="355.200" y="93" width="3.600" height="8" rx="1.800" />
        <rect className="hs-window" x="355.800" y="68" width="2.400" height="4" rx="1.200" />
        <rect className="hs-deck" x="349.800" y="61.500" width="14.400" height="3" rx="1.200" />
        <rect className="hs-lamp" x="352.800" y="52.500" width="8.400" height="9" rx="1.200" />
        <path className="hs-roof" d="M350.600 53 357 43.500 363.400 53z" />
        <circle className="hs-roof" cx="357" cy="43" r="1.300" />

        {/* 아래쪽 안개 — 풍경이 바탕에 녹는다 */}
        <rect className="hs-mist" fill="url(#hs-g-mist)" x="0" y="112" width="390" height="48" />
      </svg>
    </div>
  );
}
