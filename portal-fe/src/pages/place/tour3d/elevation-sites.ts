/** Lightweight support manifest: safe for the viewer without importing DEM data. */
export const elevationSiteIds = ['gyeongbokgung','tour-126535','tour-126485','tour-809190','tour-126479'] as const
export const hasTerrainElevation = (id:string):boolean => (elevationSiteIds as readonly string[]).includes(id)
