#!/bin/bash
set -e; cd ~/.cache/msa-diorama
[ -d venv ] || /opt/homebrew/bin/python3.11 -m venv venv
venv/bin/pip install -q --upgrade pip
venv/bin/pip install -q numpy scipy opencv-python-headless trimesh embreex skia-python osmium rasterio tifffile imagecodecs scikit-image fast-simplification mapbox-earcut pillow shapely
echo pip ok
[ -s osm/south-korea-latest.osm.pbf ] || curl -sSfL -A 'Mozilla/5.0' -o osm/south-korea-latest.osm.pbf https://download.geofabrik.de/asia/south-korea-latest.osm.pbf
ls -la osm
cd node && (npm init -y >/dev/null; npm i --silent sharp meshoptimizer) && echo node ok
