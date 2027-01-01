#!/bin/zsh
# look.sh <folder>: lays the pictures of one bake beside the photographs
. ~/.cache/msa-diorama/lane-jeju.sh; cd $S; f=$1; python pair.py $f/m.jpg ref/dm/a4.jpg $f/a4.jpg ref/dm/a5.jpg $f/a5.jpg ref/dm/c15.jpg $f/c15.jpg ref/dm/d10.jpg $f/d10.jpg; python pair.py $f/m2.jpg ref/dm/c8.jpg $f/c8.jpg ref/dm/c1.jpg $f/c1.jpg ref/dm/e4.jpg $f/e4.jpg ref/dm/c14.jpg $f/c14.jpg $f/top.jpg $f/home.jpg
