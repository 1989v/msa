/**
 * 히어로의 풍경 — 먼 산, 언덕, 굽은 길, 등대. 장식이라 읽기 도구에는 숨긴다.
 * 이 화면을 위해 새로 그린 도형이고, 색은 Home.css 가 토큰으로 준다.
 */
export default function HeroScene() {
  return (
    <div className="home-hero-scene" aria-hidden="true">
      <svg viewBox="0 0 390 150" preserveAspectRatio="xMaxYMax slice" focusable="false">
        <defs>
          <linearGradient id="hs-g-far" x1="0" y1="0" x2="0" y2="1">
            <stop className="hs-far-a" offset="0" />
            <stop className="hs-far-b" offset="1" />
          </linearGradient>
          <linearGradient id="hs-g-mid" x1="0" y1="0" x2="0" y2="1">
            <stop className="hs-mid-a" offset="0" />
            <stop className="hs-mid-b" offset="1" />
          </linearGradient>
          <linearGradient id="hs-g-near" x1="0" y1="0" x2="0" y2="1">
            <stop className="hs-near-a" offset="0" />
            <stop className="hs-near-b" offset="1" />
          </linearGradient>
        </defs>
        {/* 구름 */}
        <g className="hs-cloud">
          <ellipse cx="318" cy="24" rx="30" ry="9" />
          <ellipse cx="340" cy="17" rx="18" ry="8" />
          <ellipse cx="372" cy="56" rx="26" ry="8" />
        </g>
        {/* 먼 산 */}
        <path fill="url(#hs-g-far)" d="M40 150 96 96c5-5 11-5 16 0l22 22 16-14c5-4 11-4 16 1l52 45z" />
        <path fill="url(#hs-g-far)" d="M170 150c20-30 44-46 70-46s52 18 76 46z" opacity="0.7" />
        {/* 왼쪽 언덕 */}
        <path fill="url(#hs-g-mid)" d="M-10 150c6-34 26-56 54-56 30 0 44 24 78 30 26 5 42 12 58 26z" />
        <g className="hs-tree">
          <circle cx="22" cy="106" r="10" />
          <circle cx="36" cy="100" r="12" />
          <circle cx="52" cy="108" r="9" />
        </g>
        {/* 오른쪽 언덕과 굽은 길 */}
        <path fill="url(#hs-g-near)" d="M214 150c18-40 56-66 104-66 30 0 54 8 82 22v44z" />
        <path className="hs-path" d="M400 128c-34-10-62-8-82 2-18 9-32 14-58 20h60c16-8 40-14 80-12z" />
        <g className="hs-tree">
          <circle cx="286" cy="104" r="9" />
          <circle cx="298" cy="98" r="11" />
          <circle cx="372" cy="98" r="10" />
          <circle cx="384" cy="104" r="8" />
        </g>
        {/* 집 */}
        <rect className="hs-house" x="352" y="108" width="14" height="10" rx="1" />
        <path className="hs-roof" d="M349 109 359 101l10 8z" />
        {/* 등대 */}
        <path className="hs-tower" d="M326 92 329 46h14l3 46z" />
        <path className="hs-band" d="M328.300 62h15.400l.500 8h-16.400zM327.300 78h17.400l.500 8h-18.400z" />
        <rect className="hs-deck" x="325" y="42" width="22" height="5" rx="1.500" />
        <rect className="hs-lamp" x="329" y="32" width="14" height="10" rx="1.500" />
        <path className="hs-roof" d="M326 32 336 21l10 11z" />
      </svg>
    </div>
  );
}
