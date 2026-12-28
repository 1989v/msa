import data from './sites.json';
import type { Site } from './types';
import type { Attraction } from '../../../api/placeApi';
import { distanceBearing } from './location';
export const sites = data as Site[];
export function matchingSite(
  attraction: Pick<Attraction, 'title' | 'latitude' | 'longitude' | 'contentId' | 'titleLocal'> &
    Partial<Pick<Attraction, 'id' | 'alternateId'>>,
): Site | undefined {
  const normalize = (text: string) => text.toLowerCase().replace(/[\s()[\]·-]/g, '');
  return sites.find(
    (site) =>
      ([site.attractionId, site.alternateId]
        .filter(Boolean)
        .some((id) => id === attraction.id || id === attraction.alternateId) ||
        site.contentIds.includes(attraction.contentId) ||
        [site.title, site.titleEn, ...site.aliases]
          .filter((name): name is string => Boolean(name))
          .some((name) =>
            [attraction.title, attraction.titleLocal ?? ''].some(
              (title) => normalize(name) === normalize(title),
            ),
          )) &&
      Number.isFinite(attraction.latitude) &&
      Number.isFinite(attraction.longitude) &&
      distanceBearing({ lat: attraction.latitude, lon: attraction.longitude }, site).distance <=
        site.radius,
  );
}
