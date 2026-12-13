#!/bin/sh
# CUT A BUNDLE, NAMED TO THE SECOND. Dec 13: two cuts in one minute wrote to one path, so the file on the lane's side and the file
# on Main's side diverged while both looked valid. Nothing went wrong downstream only because every bundle is hash-verified at the
# receiving end before it moves - a collision shows up as a mismatch and stops. A minute-resolution name is a collision waiting for
# the one minute a lane is working fastest, so the name now carries seconds.
#
#   sh tools/cut.sh [repo]      prints path, bytes, sha256, the tip of each branch it carries, and the tree state
set -e
REPO=${1:-$HOME/godot/fishp}
B=/downloads/goldfish-deep2-$(date +%Y%m%d-%H%M%S).bundle
if [ -e "$B" ]; then echo "REFUSING: $B already exists"; exit 1; fi
git -C "$REPO" bundle create "$B" --all >/dev/null 2>&1
echo "path   $B"
echo "bytes  $(wc -c < "$B" | tr -d ' ')"
echo "sha256 $(sha256sum "$B" | cut -d' ' -f1)"
echo "tips"
git -C "$REPO" bundle list-heads "$B" | sed 's/^/  /'
echo "head   $(git -C "$REPO" log -1 --format='%H')"
DIRTY=$(git -C "$REPO" status --porcelain | head -5)
if [ -n "$DIRTY" ]; then echo "tree   DIRTY:"; echo "$DIRTY" | sed 's/^/  /'; else echo "tree   clean"; fi
