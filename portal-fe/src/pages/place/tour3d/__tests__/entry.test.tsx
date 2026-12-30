import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import TourDirectory from '../TourEntry';
import { matchingSite, sites } from '../catalogue';
vi.mock('../TourViewer', () => ({
  default: ({
    site,
    onClose,
  }: {
    site: { title: string };
    onClose: () => void;
  }) => (
    <div role="dialog" aria-label={site.title}>
      <button onClick={onClose}>Close map</button>
    </div>
  ),
}));
afterEach(() => {
  cleanup();
  window.history.replaceState(null, '', '/');
});
describe('tour entry and identity', () => {
  it('requires valid nearby coordinates even for a known content id', () => {
    const site = sites[0];
    expect(
      matchingSite({
        contentId: site.contentIds[0],
        title: site.title,
        titleLocal: null,
        latitude: site.lat,
        longitude: site.lon,
      })?.id,
    ).toBe(site.id);
    expect(
      matchingSite({
        contentId: site.contentIds[0],
        title: site.title,
        titleLocal: null,
        latitude: 0,
        longitude: 0,
      }),
    ).toBeUndefined();
    expect(
      matchingSite({
        contentId: '',
        title: 'Unrelated business',
        titleLocal: null,
        latitude: site.lat,
        longitude: site.lon,
      }),
    ).toBeUndefined();
  });
  it('matches the registered address of a sight whose map is centred elsewhere', () => {
    const far = sites.filter(
      (site) => site.center && Math.abs(site.center.lat - site.lat) * 110574 > site.radius,
    );
    expect(far.length).toBeGreaterThan(0);
    for (const site of far)
      expect(
        matchingSite({
          contentId: site.contentIds[0],
          title: site.title,
          titleLocal: null,
          latitude: site.lat,
          longitude: site.lon,
        })?.id,
      ).toBe(site.id);
  });
  it('opens exactly one modal from a direct URL and removes only the tour parameter on close', async () => {
    window.history.replaceState(null, '', `/?lang=en&tour3d=${sites[0].id}`);
    render(<TourDirectory lang="en" />);
    expect(await screen.findAllByRole('dialog')).toHaveLength(1);
    fireEvent.click(screen.getByText('Close map'));
    expect(screen.queryByRole('dialog')).toBeNull();
    expect(window.location.search).toBe('?lang=en');
  });
  it('responds to browser back navigation without reopening or changing URL', async () => {
    render(<TourDirectory lang="ko" />);
    fireEvent.click(screen.getByText('관광지 3D 둘러보기'));
    fireEvent.click(
      await screen.findByRole('button', { name: sites[0].title }),
    );
    expect(await screen.findAllByRole('dialog')).toHaveLength(1);
    window.history.replaceState(null, '', '/');
    fireEvent(window, new PopStateEvent('popstate'));
    expect(screen.queryByRole('dialog')).toBeNull();
  });
});

it('keeps a single URL-driven modal with a directory and two matching attraction entries mounted', async () => {
  const { TourAttractionEntry } = await import('../TourEntry');
  const site = sites[0];
  const attraction = {
    contentId: site.contentIds[0],
    title: site.title,
    latitude: site.lat,
    longitude: site.lon,
  } as import('../../../../api/placeApi').Attraction;
  window.history.replaceState(null, '', `/?tour3d=${site.id}`);
  render(
    <>
      <TourDirectory lang="ko" />
      <TourAttractionEntry attraction={attraction} lang="ko" />
      <TourAttractionEntry attraction={attraction} lang="ko" />
    </>,
  );
  expect(await screen.findAllByRole('dialog')).toHaveLength(1);
  window.history.replaceState(null, '', '/');
  fireEvent(window, new PopStateEvent('popstate'));
  expect(screen.queryByRole('dialog')).toBeNull();
  window.history.replaceState(null, '', `/?tour3d=${site.id}`);
  fireEvent(window, new PopStateEvent('popstate'));
  expect(await screen.findAllByRole('dialog')).toHaveLength(1);
  fireEvent.click(screen.getByText('Close map'));
  expect(screen.queryByRole('dialog')).toBeNull();
});

it('matches both language record ids and alternate references with coordinate validation', () => {
  const site = sites[0];
  const original = {
    attractionId: site.attractionId,
    alternateId: site.alternateId,
  };
  Object.assign(site, { attractionId: 'ko-record', alternateId: 'en-record' });
  try {
    const base = {
      contentId: 'different-content-id',
      title: 'Localized translated title',
      latitude: site.lat,
      longitude: site.lon,
    };
    expect(matchingSite({ ...base, id: 'en-record' })?.id).toBe(site.id);
    expect(
      matchingSite({ ...base, id: 'some-record', alternateId: 'ko-record' })
        ?.id,
    ).toBe(site.id);
    expect(
      matchingSite({ ...base, id: 'en-record', latitude: 0, longitude: 0 }),
    ).toBeUndefined();
  } finally {
    Object.assign(site, original);
  }
});

it.each(['ko', 'en'] as const)(
  'uses concise %s guide/map labels with full accessible names',
  async (lang) => {
    const { TourAttractionEntry } = await import('../TourEntry');
    for (const guided of [true, false]) {
      const site = sites.find((s) => Boolean(s.points.length) === guided)!;
      const attraction = {
        contentId: site.contentIds[0],
        title: site.title,
        latitude: site.lat,
        longitude: site.lon,
      } as import('../../../../api/placeApi').Attraction;
      const title = lang === 'en' ? site.titleEn || site.title : site.title;
      const label = guided
        ? lang === 'en'
          ? '3D guide'
          : '3D 해설'
        : lang === 'en'
          ? '3D map'
          : '3D 지도';
      const view = render(
        <TourAttractionEntry attraction={attraction} lang={lang} />,
      );
      const button = screen.getByRole('button', {
        name: `${title} · ${label}`,
      });
      expect(button).toHaveTextContent(label);
      expect(button.textContent).toBe(label);
      expect(button.querySelector('svg')).toHaveAttribute(
        'aria-hidden',
        'true',
      );
      fireEvent.click(button);
      expect(await screen.findByRole('dialog')).toBeInTheDocument();
      fireEvent.click(screen.getByText('Close map'));
      view.unmount();
    }
  },
);

it('renders no entry for unmatched results', async () => {
  const { TourAttractionEntry } = await import('../TourEntry');
  const { container } = render(
    <TourAttractionEntry
      attraction={
        {
          title: 'Unrelated',
          latitude: 0,
          longitude: 0,
        } as import('../../../../api/placeApi').Attraction
      }
      lang="en"
    />,
  );
  expect(container).toBeEmptyDOMElement();
});
