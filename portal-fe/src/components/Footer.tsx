import { useState, type ReactNode } from 'react';
import { supportHref } from '../support/targets';
import ServiceExplorer from './chrome/ServiceExplorer';
import { FOOTER_SERVICES, TRUST_LINKS } from '../seo/copy.mjs';
import './Footer.css';

/**
 * 전 콘텐츠 화면 공통 푸터.
 *
 * - 서비스 링크 한 줄 — 공개 서비스의 첫 화면으로 건너간다. 한 서비스만 따로 걸지 않는다.
 * - '서비스 탐색' 버튼은 오픈 예정까지 담은 전체 목록을 오버레이로 연다. 하단 탭바가 있는 화면에서는
 *   탭바의 '서비스'가 같은 것을 열므로 여기서는 감춘다(Footer.css).
 * - © 한 줄만 — 기술 스택 나열("Built with …")은 뺐다: 백엔드가 코틀린인 사이트에서
 *   FE 스택 세 개를 적는 건 사실도 아니고 알림도 아니다.
 * - 호스트 특화 내용(출처 고지·제휴 조건·스튜디오 링크)은 children 슬롯으로 받는다.
 *   deal 의 제휴 고지처럼 법적 의무가 있는 문구가 이 자리에 산다.
 *
 * 라우터 밖(테스트 단독 렌더 포함)에서도 동작해야 하므로 Link 를 쓰지 않는다 —
 * 슬롯 내용은 각 화면이 자기 컨텍스트에 맞게 넣는다.
 */
/** 영문 면은 place 뿐이라(ADR-0065) 기본값은 국문이고, 그 화면만 lang 을 넘긴다. */
export default function Footer({
  children,
  lang = 'ko',
}: {
  children?: ReactNode;
  lang?: 'ko' | 'en';
}) {
  const [explorerOpen, setExplorerOpen] = useState(false);
  const en = lang === 'en';

  return (
    <footer className="site-footer">
      <div className="site-footer-inner">
        <div className="site-footer-row">
          <span className="site-footer-mark">1989v</span>
          <button
            type="button"
            className="site-footer-explore"
            aria-haspopup="dialog"
            onClick={() => setExplorerOpen(true)}
          >
            {en ? 'Explore services' : '서비스 탐색'}
          </button>
        </div>
        <nav className="site-footer-services" aria-label={en ? 'Services' : '서비스'}>
          {FOOTER_SERVICES.map(({ href, label, labelEn }) => (
            <a key={href} href={href}>
              {en ? labelEn : label}
            </a>
          ))}
        </nav>
        {children && <div className="site-footer-slot">{children}</div>}
        <p className="site-footer-copy">
          {/* 광고·분석을 싣는 모든 화면에서 방침에 닿아야 한다 (ADR-0076). 상대 경로라
              서브도메인에서는 그 호스트가 같은 라우트를 그린다 — canonical 은 apex 다. */}
          {TRUST_LINKS.map(({ path, label, labelEn }) => (
            <a key={path} className="site-footer-policy" href={path}>
              {en ? labelEn : label}
            </a>
          ))}
          <a className="site-footer-policy" href={supportHref(window.location.pathname, window.location.hostname)}>
            {en ? 'Contact support' : '문의하기'}
          </a>
          <span className="site-footer-rights">© 2026 Gideok Kwon. All rights reserved.</span>
        </p>
      </div>

      {explorerOpen && <ServiceExplorer lang={lang} onClose={() => setExplorerOpen(false)} />}
    </footer>
  );
}
