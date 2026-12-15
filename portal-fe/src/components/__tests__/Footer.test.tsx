import { render } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import Footer from '../Footer';
import { supportHref } from '../../support/targets';
import { TRUST_LINKS } from '../../seo/copy.mjs';

type TrustLink = { path: string; label: string; labelEn: string };

function trustAnchors(container: HTMLElement) {
  return [...container.querySelectorAll('.site-footer-copy a')].map((a) => ({
    href: a.getAttribute('href'),
    label: a.textContent,
  }));
}

describe('Footer 신뢰 링크', () => {
  it('국문 화면은 TRUST_LINKS 의 상대 경로·국문 라벨을 순서째 그린다', () => {
    const { container } = render(<Footer />);
    expect(trustAnchors(container)).toEqual(
      [...(TRUST_LINKS as TrustLink[]).map((t) => ({ href: t.path, label: t.label })),
        { href: supportHref(window.location.pathname, window.location.hostname), label: '문의하기' }],
    );
  });

  it('영문 화면은 같은 경로에 영문 라벨을 단다', () => {
    const { container } = render(<Footer lang="en" />);
    expect(trustAnchors(container)).toEqual(
      [...(TRUST_LINKS as TrustLink[]).map((t) => ({ href: t.path, label: t.labelEn })),
        { href: supportHref(window.location.pathname, window.location.hostname), label: 'Contact support' }],
    );
  });
});

it('always exposes the public ranking entry', () => {
  const { container } = render(<Footer />);
  expect(container.querySelector('a[href="https://rank.1989v.com"]')).toHaveTextContent('랭킹');
});

it('서비스 링크는 한 줄에 같이 둔다 — 한 서비스만 따로 걸지 않는다', () => {
  const { container } = render(<Footer />);
  const links = [...container.querySelectorAll('.site-footer-services a')].map((a) => a.textContent);
  expect(links).toEqual(['관광', '웹게임', '블로그', 'IT 사전', '랭킹', '혜택']);
  // 랭킹 링크는 이 줄 안에만 있다
  expect(container.querySelectorAll('a[href="https://rank.1989v.com"]')).toHaveLength(1);
});
