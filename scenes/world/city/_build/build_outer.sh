#!/usr/bin/env bash
# The Outer ring from layout_outer.gd, in the order each step needs the last one; stops at the first that fails.
# Run from Git Bash in the project folder: GODOT=<console exe> bash scenes/world/city/_build/build_outer.sh [from-step] (layout nav ground plants test)
set -e
G="${GODOT:?set GODOT to the Godot console exe}"; from="${1:-layout}"; on=0
step() { [ "$1" = "$from" ] && on=1; [ $on = 1 ] || return 0; echo "== $1 $(date +%T)"; "$1_"; }
script() { local s="$1"; shift; timeout 300 "$G" --headless --path . --script "res://$s" "$@" < /dev/null 2>&1 | grep -vE "^Godot Engine|^$"; return "${PIPESTATUS[0]}"; }
nav_() { script scripts/levels/rebuild_zone01_navmesh.gd -- city_outer; }
layout_() { script scenes/world/city/_build/layout_outer.gd; }
ground_() { script scenes/world/scenery/_build/paint_ground.gd -- city_outer; }
plants_() { script scenes/world/scenery/_build/place_outer.gd; }
test_() { timeout 300 "$G" --headless --fixed-fps 60 --path . --script res://tests/smoke/city_outer_smoke_test.gd < /dev/null 2>&1 | grep -vE "^  ok"; return "${PIPESTATUS[0]}"; }
for s in layout nav ground plants test; do step $s; done
