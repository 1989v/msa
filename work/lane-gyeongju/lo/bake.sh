#!/bin/zsh
# bake.sh : generator, coordinates, bake, pack
setopt pipefail; . ~/.cache/msa-diorama/lane-gyeongju.sh; export PYTHONPATH=.
python $S/lo/lw.py && python -c "import landmarks,runpy; runpy.run_path('landmarks.py',run_name='__main__')" | tail -2 && DIORAMA_FORCE=1 python place.py tour-126498 2>&1 | grep -v "near way" | tail -14 | cut -c1-400 && $T/pack.sh tour-126498 | tail -2
