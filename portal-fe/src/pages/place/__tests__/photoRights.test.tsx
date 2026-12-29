import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { galleryImages } from '../placeView';
import { canDecoratePhoto, photoLicense } from '../photoRights';
import PhotoCredit from '../PhotoCredit';
import PhotoViewer from '../PhotoViewer';

const first = 'http://tong.visitkorea.or.kr/cms/resource/1.jpg';
const second = 'https://tong.visitkorea.or.kr/cms/resource/2.jpg';
const rows = [{ originimgurl: first, imgname: 'Gate', cpyrhtDivCd: 'Type3' },
  { originimgurl: second, imgname: 'Garden', cpyrhtDivCd: 'Type1' }];
afterEach(cleanup);

describe('per-photo TourAPI rights', () => {
  it('keeps primary metadata and caption when the raw list repeats the same URL', () => {
    const gallery = galleryImages(JSON.stringify(rows), first, 'Type3', 'TOURAPI');
    expect(gallery).toHaveLength(2);
    expect(gallery[0].name).toBe('Gate');
    expect(photoLicense(gallery[0].rights)).toBe('Type3');
    expect(photoLicense(gallery[1].rights)).toBe('Type1');
    expect(canDecoratePhoto(gallery[0].rights)).toBe(false);
  });
  it('never assigns the primary license to another image', () => {
    const gallery = galleryImages(JSON.stringify([{ originimgurl: second }]), first, 'Type3', 'TOURAPI');
    expect(photoLicense(gallery[0].rights)).toBe('Type3');
    expect(photoLicense(gallery[1].rights)).toBeUndefined();
  });
  it('preserves all duplicate assertions and refuses conflicting or unsupported grants', () => {
    const gallery = galleryImages(JSON.stringify([...rows, { ...rows[0], cpyrhtDivCd: 'Type1' }]), first, 'Type3', 'TOURAPI');
    expect(gallery[0].rights?.codes).toEqual(['Type3', 'Type1']);
    expect(photoLicense(gallery[0].rights)).toBeUndefined();
    const unknown = galleryImages(JSON.stringify([{ ...rows[0], cpyrhtDivCd: 'Type4' }]), first, 'Type3', 'TOURAPI');
    expect(photoLicense(unknown[0].rights)).toBeUndefined();
  });
  it.each([null, 'GOCAMPING', 'TOURAPI_OTHER'])('does not infer KTO from a host with source %s', (source) => {
    expect(photoLicense(galleryImages(null, first, 'Type1', source)[0].rights)).toBeUndefined();
  });
  it('does not infer KTO rights for other hosts or hostname suffix tricks', () => {
    for (const url of ['https://example.com/photo', 'https://tong.visitkorea.or.kr.example.com/photo']) {
      expect(photoLicense(galleryImages(null, url, 'Type1', 'TOURAPI')[0].rights)).toBeUndefined();
    }
  });
  it('does not authorize mismatched, missing or ambiguous row content IDs', () => {
    for (const contentid of ['99', undefined, ['42']]) {
      const raw = JSON.stringify([{ ...rows[0], contentid }]);
      const gallery = galleryImages(raw, first, null, 'TOURAPI', '42');
      expect(photoLicense(gallery[0].rights)).toBeUndefined();
    }
    const raw = JSON.stringify([{ ...rows[0], contentid: '42' }]);
    expect(photoLicense(galleryImages(raw, first, null, 'TOURAPI', '42')[0].rights)).toBe('Type3');
  });
  it('retains raw codes without inventing a provider when attraction source is missing', () => {
    const image = galleryImages(JSON.stringify(rows))[0];
    expect(image.rights?.codes).toEqual(['Type3']);
    expect(photoLicense(image.rights)).toBeUndefined();
  });
  it('renders exact Korean and English license conditions and official links', () => {
    const gallery = galleryImages(JSON.stringify(rows), first, 'Type3', 'TOURAPI');
    const { rerender } = render(<PhotoCredit image={gallery[0]} lang="ko" />);
    expect(screen.getByText('Gate')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: '공공누리 제3유형 · 출처표시 · 변경금지' })).toHaveAttribute('href', 'https://www.kogl.or.kr/info/licenseType3.do');
    rerender(<PhotoCredit image={gallery[1]} lang="en" />);
    expect(screen.getByRole('link', { name: 'KOGL Type 1 · Attribution' })).toHaveAttribute('href', 'https://www.kogl.or.kr/info/licenseType1.do');
    expect(screen.queryByText('Gate')).not.toBeInTheDocument();
  });
  it('shows unconfirmed terms without inventing a license link', () => {
    render(<PhotoCredit image={{ url: second, name: '' }} lang="ko" />);
    expect(screen.getByText('이용 조건 미확인')).toBeInTheDocument();
    expect(screen.queryByRole('link')).not.toBeInTheDocument();
  });
  it('updates lightbox credits with its index and includes credit links in the focus trap', async () => {
    const images = galleryImages(JSON.stringify(rows), first, 'Type3', 'TOURAPI');
    const onIndex = vi.fn();
    const { rerender } = render(<PhotoViewer images={images} index={0} onIndex={onIndex} onClose={vi.fn()} title="Palace" lang="en" />);
    expect(screen.getByRole('link', { name: /KOGL Type 3/ })).toBeInTheDocument();
    await userEvent.setup().tab({ shift: true });
    expect(document.activeElement).toBe(screen.getByRole('link', { name: /KOGL Type 3/ }));
    fireEvent.keyDown(window, { key: 'ArrowRight' });
    expect(onIndex).toHaveBeenCalledWith(1);
    rerender(<PhotoViewer images={images} index={1} onIndex={onIndex} onClose={vi.fn()} title="Palace" lang="en" />);
    expect(screen.getByRole('link', { name: /KOGL Type 1/ })).toBeInTheDocument();
    expect(screen.queryByRole('link', { name: /KOGL Type 3/ })).not.toBeInTheDocument();
  });
});
