import { Link } from 'react-router-dom';
import { buildLoginHref } from '../../auth/auth';
import { PLACEMENT_GUIDE } from './campaignGuide';
import { consoleHref } from './consoleView';
import './PlacementGuidePage.css';

const PLACEMENT_NAMES: Record<string, string> = {
  'blog-post-end': '블로그 글 하단',
  'attraction-end': '관광지 상세 하단',
  'game-hub-end': '게임 목록 하단',
  'game-list-banner': '게임 목록 상단 배너',
};

/** 위치 설명만 공개한다. 광고주 정보나 카탈로그를 요청하지 않는다. */
export default function PlacementGuidePage({ loggedIn }: { loggedIn: boolean }) {
  const dashboardHref = consoleHref('');
  return (
    <div className="adg-page">
      <header className="adg-header">
        <h1 className="adc-entry__title">광고 위치 안내</h1>
        <p>광고가 표시되는 위치를 확인하세요. 강조된 칸이 광고가 들어가는 자리입니다.</p>
        <p className="adg-note">광고 크레딧은 가상으로 발행되며 실제 결제는 없습니다.</p>
        {loggedIn ? (
          <Link className="adc-btn" to={dashboardHref}>대시보드</Link>
        ) : (
          <a className="adc-btn" href={buildLoginHref(dashboardHref)}>로그인</a>
        )}
      </header>
      <nav aria-label="광고 위치 바로가기" className="adg-jumps">
        {Object.keys(PLACEMENT_GUIDE).map((key) => (
          <a key={key} href={`#placement-${key}`}>{PLACEMENT_NAMES[key] ?? key}</a>
        ))}
      </nav>
      <div className="adg-grid">
        {Object.entries(PLACEMENT_GUIDE).map(([key, guide]) => (
          <section key={key} id={`placement-${key}`} className="adg-placement" aria-labelledby={`title-${key}`}>
            <h2 id={`title-${key}`}>{PLACEMENT_NAMES[key] ?? key}</h2>
            <p>{guide.where}</p>
            <ol className="adg-diagram" aria-label={`${PLACEMENT_NAMES[key] ?? key} 페이지 배치`}>
              {guide.blocks.map((block, index) => (
                <li key={index} className={`adg-block${block.ad ? ' adg-block--ad' : ''}${block.size === 'lg' ? ' adg-block--large' : ''}`}>
                  {block.ad && <span className="adg-badge">광고 위치</span>}
                  <span>{block.label}</span>
                </li>
              ))}
            </ol>
          </section>
        ))}
      </div>
      <p className="adg-note">위 도식은 위치 안내용입니다. 실제 화면의 크기와 배치는 기기에 따라 달라질 수 있습니다.</p>
    </div>
  );
}
