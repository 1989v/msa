import { fireEvent, render, screen } from '@testing-library/react';
import { expect, it, vi } from 'vitest';
vi.mock('../../../hooks/useReveal', () => ({ useReveal: () => () => {} }));
import RecentWork from '../RecentWork';
import type { OpenSourceItem, PortfolioTimeline } from '../../../api/displayApi';

const timeline: PortfolioTimeline = {
  career: { totalMonths: 134, years: 11, months: 2, yearsInField: 12 },
  companies: [],
  projects: [
    {
      title: '커머스 MSA 플랫폼',
      categoryCode: 'platform',
      startMonth: null,
      endMonth: null,
      ongoing: false,
      summary: '19개 마이크로서비스를 설계·구현',
      metrics: [],
      tags: ['Kotlin', 'Spring Boot', 'OpenSearch', 'MySQL', 'Kafka'],
    },
  ],
  categories: [{ code: 'platform', label: '인프라·플랫폼' }],
};

const oss: OpenSourceItem[] = ['muxbar', 'kafka-lens', 'aieye', 'fencesvg', 'card-dispenser'].map((name, i) => ({
  slug: name,
  name,
  tagline: `${name} 설명`,
  repoUrl: `https://github.com/1989v/${name}`,
  language: i === 1 ? 'Kotlin · TypeScript' : 'Rust',
  orderNo: (i + 1) * 10,
}));

it('프로젝트는 이름 · 분류 · 한 줄 설명 · 기술 넷까지, 오픈소스는 저장소로 나가는 카드로 선다', () => {
  render(<RecentWork timeline={timeline} openSource={oss} />);
  expect(screen.getByRole('heading', { level: 2 }).textContent).toBe('최근 프로젝트 & 오픈소스');
  expect(screen.getByRole('link', { name: /전체보기/ })).toHaveAttribute('href', '/portfolio');

  const project = screen.getByRole('link', { name: /커머스 MSA 플랫폼/ });
  expect(project).toHaveAttribute('href', '/portfolio');
  expect(project.textContent).toContain('인프라·플랫폼');
  // 기술 이름표는 넷까지만 — 다섯째는 포트폴리오 화면에서 본다
  expect(project.textContent).toContain('MySQL');
  expect(project.textContent).not.toContain('Kafka');

  // 오픈소스 카드는 새 탭으로 저장소에 간다. 언어가 둘이면 이름표도 둘이다
  const repo = screen.getByRole('link', { name: /kafka-lens/ });
  expect(repo).toHaveAttribute('href', 'https://github.com/1989v/kafka-lens');
  expect(repo).toHaveAttribute('target', '_blank');
  expect(repo).toHaveAttribute('rel', 'noopener noreferrer');
  expect(repo.querySelectorAll('.work-tag')).toHaveLength(2);
});

it('오픈소스는 셋까지 보이고 「더 보기」 로 나머지를 편다', () => {
  render(<RecentWork timeline={timeline} openSource={oss} />);
  expect(screen.queryByRole('link', { name: /fencesvg/ })).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: '오픈소스 2개 더 보기' }));
  expect(screen.getByRole('link', { name: /fencesvg/ })).toBeTruthy();
  expect(screen.getByRole('link', { name: /card-dispenser/ })).toBeTruthy();
  expect(screen.queryByRole('button', { name: /더 보기/ })).toBeNull();
});

it('프로젝트도 오픈소스도 없으면 구역을 그리지 않는다', () => {
  const { container } = render(<RecentWork timeline={null} openSource={[]} />);
  expect(container.firstChild).toBeNull();
});
