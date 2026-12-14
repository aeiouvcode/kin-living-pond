#!/bin/sh
# THE ARM GUARD. Render one arm and REFUSE to record it if its frame hash matches another arm's frame whose parameters differ.
#
# WHY THIS EXISTS. On Dec 14 16:1x three graded striation arms rendered BIT-IDENTICAL frames, sha256 8de507d2 three times, because
# a shader edit had failed to compile and Godot drew a fallback material. The table that came out of those arms was stable,
# plausible and completely false, and it was caught only because a later arm happened to render differently. A parameter that does
# not reach the frame is a failure, not a null result, and remembering to check is not a guard: this lane has now produced two
# tables from something other than the thing under test, and both would have been stopped by the rule below.
#
#   sh tools/arm.sh LABEL OUTDIR "ENV=VAL ENV=VAL ..."
#
# Writes the frame into OUTDIR, prints its md5, and appends LABEL, md5 and the parameter string to /tmp/arms.tsv unless the md5
# already belongs to a DIFFERENT parameter string - in which case it exits 3 and records nothing. Re-running an arm with the SAME
# parameters is allowed and reported as a repeat.
set -e
LABEL=$1
OUT=$2
PARAMS=$3
REG=/tmp/arms.tsv
PCK=${PCK:-/tmp/wC/out/index.pck}
BASE="FT_HEADE=0.9 FT_HEADW=0.45 FT_MOUTH=0.8 FT_EXTFIX=1 FT_SEED=7 FT_MODE=0 FT_WARP=1300 FT_SHOTS=110 FT_FANMESH=1 FT_SNOUT=0.14 FT_MOUTHLINE=0.85"
[ -f "$PCK" ] || { echo "ARM GUARD: no pack at $PCK - build first"; exit 2; }
[ -n "$LABEL" ] && [ -n "$OUT" ] || { echo "usage: sh tools/arm.sh LABEL OUTDIR \"ENV=VAL ...\""; exit 2; }
rm -rf "$OUT"; mkdir -p "$OUT"
env $BASE $PARAMS FT_SHOT="$OUT" timeout 70 xvfb-run -a -s "-screen 0 600x600x24" \
  "$HOME/godot/Godot_v4.3-stable_linux.x86_64" --main-pack "$PCK" --rendering-driver opengl3 --fixed-fps 60 \
  --resolution 412x915 > "$OUT/run.log" 2>&1 || true
F=$(ls "$OUT"/*.png 2>/dev/null | head -1)
if [ -z "$F" ]; then echo "ARM GUARD: NO FRAME RENDERED for $LABEL - the arm could not measure, which is not a null result"; exit 2; fi
H=$(md5sum "$F" | cut -d' ' -f1)
touch "$REG"
# A hash that belongs to a different parameter string is the failure this file exists for.
CLASH=$(awk -F'\t' -v h="$H" -v p="$PARAMS" '$2==h && $3!=p {print $1" ["$3"]"}' "$REG" | head -3)
if [ -n "$CLASH" ]; then
  echo "ARM GUARD: $LABEL renders frame $H, IDENTICAL to:"
  echo "$CLASH" | sed 's/^/    /'
  if [ "${ARM_IDENT_OK:-0}" = "1" ]; then
    # A DECLARED IDENTITY. Some arms are meant to render identically - a knob at its identity value, for instance - and the caller
    # asserts that here. The clash is still printed so it stays visible in the log, and the registry marks it as declared.
    printf '%s\t%s\t%s\tDECLARED IDENTITY\n' "$LABEL" "$H" "$PARAMS" >> "$REG"
    echo "  ARM_IDENT_OK=1: recorded as a DECLARED IDENTITY, not a silent duplicate."
    echo "$H"; exit 0
  fi
  echo "  Parameters differ, so the parameter did not reach the frame. This is a failure, not a null result."
  echo "  Nothing was recorded. If the two arms are meant to render identically, set ARM_IDENT_OK=1 to declare it."
  exit 3
fi
if awk -F'\t' -v h="$H" -v p="$PARAMS" '$2==h && $3==p {f=1} END{exit !f}' "$REG"; then
  echo "ARM GUARD: $LABEL repeats an existing arm exactly (frame $H, same parameters)"
else
  printf '%s\t%s\t%s\n' "$LABEL" "$H" "$PARAMS" >> "$REG"
  echo "ARM GUARD: $LABEL recorded, frame $H"
fi
echo "$H"
