<!-- source: portal-fe/scripts/tour3d-data/rights.py, portal-fe/src/pages/place/tour3d/sites.json -->
# Architecture and photograph review ledger

Run `python3 portal-fe/scripts/tour3d-data/rights.py` after the authorized local metadata capture completes. This generator makes no network requests and does not download photographs. It reads sanitized `/tmp/kr-travel-1228/landmarks/rights/<attractionId>.json` records. `rights-ledger.json` remains an offline source artifact; public `public/dioramas/tours/rights/<site>.json` summaries contain architecture and geometry references only. Nested rights files are excluded from immutable scene hashes.

Each of 105 maps lists every named modeled footprint and OSM identity where present. Designer attribution is individually verified for DDP (Seoul Metropolitan Government), Lotte World Tower (KPF) and N Seoul Tower (Seoul Metropolitan Government). Their URLs accompany each claim. Other designers, copyright ownership, term, reconstruction designs, trademarks and reproduction rights remain unverified. These reference pages do not license their photographs or drawings for modeling. ODbL covers the OSM database only. There is no approval to sell 3D models.

Photo rows cover 159 language records using exact TOURAPI source, content ID, language and image URL matching. Per-image codes are retained without inheriting a representative image's parent code. Missing data, mismatched identity, unmatched representative photos and unsupported codes remain unknown or conflicted. Codes are metadata, not independent clearance; no copyright holder is invented. URLs are metadata only; photographs are neither copied nor redistributed. Review final counts before claiming complete coverage. In particular Korean and English records can reference different image inventories and codes.

Tests: `python3 -m unittest discover -s portal-fe/scripts/tour3d-data -p rights_test.py`.
