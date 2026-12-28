export interface TourPoint {
  kind?: 'building' | 'feature';
  id: string;
  title: string;
  titleEn?: string;
  descriptionEn?: string;
  audioUrlEn?: string;
  lat: number;
  lon: number;
  description: string;
  sourceUrl: string;
  audioUrl?: string;
}
export interface Site {
  attractionId?: string;
  alternateId?: string;
  id: string;
  title: string;
  titleEn?: string;
  region: string;
  sidoCode: string;
  lat: number;
  lon: number;
  /** Half-width of the square data crop in local metres. */
  radius: number;
  aliases: string[];
  contentIds: string[];
  points: TourPoint[];
  level: 'landmark' | 'map';
}
