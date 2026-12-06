/** 말 — 줄무늬 열기구. 칸에서 칸으로 떠서 옮겨 간다 */
export default function BalloonToken() {
  return (
    <svg className="draw-token-art" viewBox="0 0 32 40" focusable="false" aria-hidden="true">
      <ellipse className="dbal-shadow" cx="16" cy="38" rx="7" ry="1.8" />
      <path className="dbal-rope" d="M10 21l3 9M22 21l-3 9" />
      <path className="dbal-a" d="M16 2c7.5 0 12 5 12 10.5 0 5-4.5 9-6 10.5H10c-1.5-1.500-6-5.500-6-10.500C4 7 8.500 2 16 2z" />
      <path className="dbal-b" d="M16 2c3 0 5 5 5 10.500s-2 9-3 10.500h-4c-1-1.500-3-5-3-10.500S13 2 16 2z" />
      <ellipse className="dbal-shine" cx="10.500" cy="9" rx="2.200" ry="3.600" transform="rotate(24 10.500 9)" />
      <rect className="dbal-basket" x="12" y="29" width="8" height="6" rx="1.500" />
    </svg>
  );
}
