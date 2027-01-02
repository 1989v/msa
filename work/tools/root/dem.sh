#!/bin/bash
cd ~/.cache/msa-diorama/dem
for t in n33e126 n33e127 n34e126 n34e127 n34e128 n34e129 n35e126 n35e127 n35e128 n35e129 n36e126 n36e127 n36e128 n36e129 n37e126 n37e127 n37e128 n37e129 n37e130 n37e131 n38e127 n38e128; do
 [ -s $t.tif ] && continue; N=N${t:1:2}_00; E=E${t:4:3}_00; f=Copernicus_DSM_COG_10_${N}_${E}_DEM
 curl -sSf -A 'Mozilla/5.0' -o $t.part https://copernicus-dem-30m.s3.amazonaws.com/$f/$f.tif && mv $t.part $t.tif || echo "missing $t"
done; ls -la | awk '{print $5,$9}'
