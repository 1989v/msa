import { ArrowUpRight } from 'lucide-react';
import { useSearchParams } from 'react-router-dom';
import GNB from '../../components/GNB';
import Footer from '../../components/Footer';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import { PORTAL_PAGES, portalUrl } from '../../seo/copy.mjs';
import { useSeo } from '../../seo/useSeo';
import { isProd1989vHost, portalHomeHref } from '../../shell/serviceHref';
import { SPACE_EXPERIENCES, SPACE_FILTERS } from './experiences.mjs';
import './SpacesPage.css';

export default function SpacesPage() {
  useHeritageSurface();
  const [params, setParams] = useSearchParams();
  const requested = params.get('experience');
  const selected = SPACE_FILTERS.some((filter) => filter.value === requested) ? requested : 'all';
  const visible = SPACE_EXPERIENCES.filter((space) => selected === 'all' || space.category === selected);
  useSeo({ ...PORTAL_PAGES['/spaces'], canonical: portalUrl('/spaces') });

  function selectFilter(value: string) {
    if (value === selected) return;
    const next = new URLSearchParams(params);
    if (value === 'all') next.delete('experience');
    else next.set('experience', value);
    setParams(next, { preventScrollReset: true });
  }

  return (
    <>
      <GNB items={[{ label: '홈', href: portalHomeHref() }]} />
      <main className="spaces-page">
        <header className="spaces-header">
          <h1>가상여행</h1>
          <p>{PORTAL_PAGES['/spaces'].description}</p>
        </header>
        <div className="spaces-filters" role="group" aria-label="체험 종류">
          {SPACE_FILTERS.map((filter) => (
            <button key={filter.value} type="button" aria-pressed={selected === filter.value} aria-controls="space-experiences" onClick={() => selectFilter(filter.value)}>
              {filter.label}
            </button>
          ))}
        </div>
        <ul className="spaces-experiences" id="space-experiences">
          {visible.map((space) => (
            <li key={space.id}>
              <a className="space-experience" href={isProd1989vHost ? space.href : space.localHref} aria-labelledby={`${space.id}-title ${space.id}-action`}>
                <div className="space-experience-image">
                  <img src={space.image} alt={space.imageAlt} width={space.width} height={space.height} />
                </div>
                <div className="space-experience-copy">
                  <span className="space-category">{space.categoryLabel}</span>
                  <h2 id={`${space.id}-title`}>{space.title}</h2>
                  <p>{space.description}</p>
                  <span className="space-entry" id={`${space.id}-action`}>{space.action}<ArrowUpRight size={18} aria-hidden="true" /></span>
                </div>
              </a>
            </li>
          ))}
        </ul>
      </main>
      <Footer />
    </>
  );
}
