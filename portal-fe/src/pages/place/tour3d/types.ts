export interface TourPoint { id: string; title: string; lat: number; lon: number; description: string; sourceUrl: string; audioUrl?: string }
export interface Site { id: string; title: string; region: string; sidoCode: string; lat: number; lon: number; radius: number; aliases: string[]; contentIds: string[]; points: TourPoint[]; level: 'landmark' | 'map' }
