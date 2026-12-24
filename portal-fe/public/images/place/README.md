# Tourism map preview

`gyeongju-cheomseongdae.webp` is a 720 px, quality-78 WebP (about 15 KB)
derived from `korea-dioramas/cheomseongdae-preview.png` in the sibling source
repository. It shows the actual local Cheomseongdae model, without viewer UI.
The SPA loads this image only when a visitor hovers, focuses or opens the preview.
No 3D scene or viewer bundle is loaded until the visitor follows the launch link.

The South Korea outline in `src/pages/place/koreaMapGeometry.ts` comes from
[Natural Earth 1:10m Admin 0 Countries](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_10m_admin_0_countries.geojson).
Natural Earth data is [public domain](https://www.naturalearthdata.com/about/terms-of-use/).
The outline is projected with a simple oblique affine transform, simplified at
0.45 SVG units, and retains Jeju and coastal islands above 2 square SVG units.
Geographic labels and the Gyeongju marker use the same transform. Decorative
relief bands and the extruded edge are illustrative, not elevation data.

The Jeju marker uses the same projection. `jeju-port.jpg` is a 1440 × 900
capture of the sunset Jeju Port preset with controls hidden. This scene includes
illustrative ships and dock equipment. Map attribution and database access are
described at [Jeju data](../../dioramas/jeju/DATA.txt).
