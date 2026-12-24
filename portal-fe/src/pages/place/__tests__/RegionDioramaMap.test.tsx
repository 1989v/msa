import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import RegionDioramaMap from '../RegionDioramaMap';
import { GYEONGJU_MAP_POINT, KOREA_COASTLINE, projectKoreaPoint } from '../koreaMapGeometry';

afterEach(cleanup);

describe('regional 3D tourism map', () => {
  it('uses one projection for the coastline and the southeast Gyeongju marker', () => {
    expect(GYEONGJU_MAP_POINT).toEqual(projectKoreaPoint(129.225, 35.856));
    expect(GYEONGJU_MAP_POINT.x).toBeCloseTo(437.566, 2);
    expect(GYEONGJU_MAP_POINT.y).toBeCloseTo(173.888, 2);
    // The public-domain geometry includes the mainland, Jeju and coastal islands.
    expect(KOREA_COASTLINE.split('M').length).toBeGreaterThan(40);
    expect(projectKoreaPoint(126.53, 33.4).y).toBeGreaterThan(GYEONGJU_MAP_POINT.y);
    const { container } = render(<RegionDioramaMap lang="ko" />);
    const marker = screen.getByRole('button', { name: '경주 3D 관광지도 미리보기' });
    expect(marker.style.left).toBe(`${GYEONGJU_MAP_POINT.x / 600 * 100}%`);
    expect(screen.getAllByRole('button')).toHaveLength(2);
    expect(screen.getByRole('img', { name: /대한민국 입체 지도/ })).toBeInTheDocument();
    expect(container.querySelector('iframe, script, link[rel="preload"], link[rel="prefetch"]')).toBeNull();
    expect(container.querySelector('img')).toBeNull();
    expect(screen.queryByRole('dialog')).toBeNull();
  });

  it('reveals a real scene preview on hover without opening a dialog or navigating', () => {
    const { container } = render(<RegionDioramaMap lang="ko" />);
    const marker = screen.getByRole('button', { name: '경주 3D 관광지도 미리보기' });
    fireEvent.mouseEnter(marker);
    expect(container.querySelector('.place-diorama-map-peek img')).toHaveAttribute('src', '/images/place/gyeongju-cheomseongdae.webp');
    expect(screen.queryByRole('dialog')).toBeNull();
    expect(container.querySelector('a[href="/dioramas/gyeongju/gyeongju.html"]')).toBeNull();
    fireEvent.mouseLeave(marker);
    expect(container.querySelector('.place-diorama-map-peek')).toBeNull();
  });

  it.each(['ko', 'en'] as const)('opens the preview and returns keyboard focus after Escape (%s)', (lang) => {
    render(<RegionDioramaMap lang={lang} />);
    const english = lang === 'en';
    const marker = screen.getByRole('button', { name: english ? 'Preview Gyeongju 3D tourism map' : '경주 3D 관광지도 미리보기' });
    act(() => marker.focus());
    fireEvent.focus(marker);
    fireEvent.click(marker);
    const dialog = screen.getByRole('dialog');
    expect(dialog).toHaveAttribute('aria-modal', 'true');
    expect(within(dialog).getByRole('img')).toHaveAttribute('src', '/images/place/gyeongju-cheomseongdae.webp');
    expect(within(dialog).getByRole('link', { name: english ? 'Open Gyeongju 3D tourism map (Korean)' : '경주 3D 관광지도 열기' })).toHaveAttribute('href', '/dioramas/gyeongju/gyeongju.html');
    const close = within(dialog).getByRole('button', { name: english ? 'Close preview' : '미리보기 닫기' });
    act(() => close.focus());
    fireEvent.keyDown(document, { key: 'Tab', shiftKey: true });
    expect(within(dialog).getByRole('link')).toHaveFocus();
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(screen.queryByRole('dialog')).toBeNull();
    expect(marker).toHaveFocus();
  });

  it('closes with its labelled button and restores scrolling', () => {
    render(<RegionDioramaMap lang="ko" />);
    fireEvent.click(screen.getByRole('button', { name: '경주 3D 관광지도 미리보기' }));
    expect(document.body.style.overflow).toBe('hidden');
    fireEvent.click(screen.getByRole('button', { name: '미리보기 닫기' }));
    expect(screen.queryByRole('dialog')).toBeNull();
    expect(document.body.style.overflow).not.toBe('hidden');
  });
});


it.each(['ko','en'] as const)('previews Jeju lazily with a direct launch link and keyboard focus restoration (%s)',(lang)=>{
 const {container}=render(<RegionDioramaMap lang={lang}/>);const english=lang==='en';
 const marker=screen.getByRole('button',{name:english?'Preview Jeju 3D tourism map':'제주 3D 관광지도 미리보기'});
 const point=projectKoreaPoint(126.53,33.4);expect(marker.style.left).toBe(`${point.x/600*100}%`);
 expect(container.querySelector('img,iframe,link[rel="prefetch"],script')).toBeNull();
 act(() => marker.focus());fireEvent.focus(marker);expect(container.querySelector('.place-diorama-map-peek img')).toHaveAttribute('src','/images/place/jeju-port.jpg');
 fireEvent.click(marker);const dialog=screen.getByRole('dialog');expect(within(dialog).getByRole('img')).toHaveAttribute('src','/images/place/jeju-port.jpg');
 expect(within(dialog).getByRole('link',{name:english?'Open Jeju 3D tourism map (Korean)':'제주 3D 관광지도 열기'})).toHaveAttribute('href','/dioramas/jeju/index.html');
 fireEvent.keyDown(document,{key:'Escape'});expect(screen.queryByRole('dialog')).toBeNull();expect(marker).toHaveFocus();
});
