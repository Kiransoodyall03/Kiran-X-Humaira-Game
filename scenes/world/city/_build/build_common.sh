#!/usr/bin/env bash
# The Common ring from its tables, in the order each step needs the last one; stops at the first that fails.
# Run from Git Bash in the project folder: GODOT=<console exe> bash scenes/world/city/_build/build_common.sh [from-step] (import layout nav ground plants test)
set -e
G="${GODOT:?set GODOT to the Godot console exe}"; from="${1:-import}"; on=0
step() { [ "$1" = "$from" ] && on=1; [ $on = 1 ] || return 0; echo "== $1 $(date +%T)"; "$1_"; }
run() { timeout 300 "$G" --headless "$@" < /dev/null 2>&1 | grep -vE "^Godot Engine|^$"; return "${PIPESTATUS[0]}"; }
script() { local s="$1"; shift; run --path . --script "res://$s" "$@"; }
nav_() { script scripts/levels/rebuild_zone01_navmesh.gd -- city_common; }
import_() { python scenes/world/city/_build/model_scenes.py > /dev/null; bash scenes/world/scenery/_build/import.sh scenes/world/city; }
layout_() { script scenes/world/city/_build/layout_common.gd; }
ground_() { script scenes/world/scenery/_build/paint_ground.gd -- city_common; nav_; }
plants_() { script scenes/world/scenery/_build/place_common.gd; }
test_() { # both at once
	run --fixed-fps 60 --path . --script res://tests/smoke/city_outer_smoke_test.gd > "${TMP:-/tmp}/outer_test.txt" & local outer=$!; local bad=0
	run --fixed-fps 60 --path . --script res://tests/smoke/city_common_smoke_test.gd | grep -vE "^  ok" || bad=1
	wait $outer || bad=1; grep -vE "^  ok" "${TMP:-/tmp}/outer_test.txt"; return $bad; }
for s in import layout nav ground plants test; do step $s; done
