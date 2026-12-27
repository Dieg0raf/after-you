#!/bin/zsh
cd ${0:h}; a=(0 725 1450 2175 2900)
for i in 1 2 3 4; do nice ./venv/bin/python f2_edit.py seg $a[$i] $a[$((i+1))] enc/s$i.mp4 & done; wait; echo ENCODED; date; pmset -g batt | tail -1
