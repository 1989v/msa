/** Lightweight support manifest: safe for the viewer without importing DEM data. */
export const elevationSiteIds = ['gyeongbokgung','tour-126535','tour-126485','tour-809190','tour-126479',
  'tour-126435','tour-1102845','tour-129501','tour-128866','tour-126848',
  'tour-1997221','tour-125449','tour-125773','tour-125586','tour-125906',
  'tour-126166','tour-126438','tour-126437','tour-128022','tour-126081','tour-127515','tour-753306','tour-879086'] as const
export const hasTerrainElevation = (id:string):boolean => (elevationSiteIds as readonly string[]).includes(id)
