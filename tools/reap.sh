#!/bin/sh
# REAP THE RENDER HARNESS'S OWN LEFTOVERS, AND PRINT THE COUNTS SO A LEAK SHOWS UP IN THE LOG OF THE RUN THAT CAUSED IT
# (Main, Dec 14 18:1x, after the census lane found 621 orphaned Chrome processes on its own box). Every render here spawns
# Godot under xvfb-run, which spawns Xvfb; a harness killed mid-run - by a tool timeout, by a shell that never waited - leaves
# both behind. Zombies are children whose parent exited without reaping: they hold no memory or CPU but they prove the reaping
# is broken, and a live stray holds the whole framebuffer.
#
# THE KILL IS PREFIX-FILTERED ON PURPOSE. The census lane's version matched every chrome on the box and would have killed a run
# in progress; this one matches only the Godot binary this lane spawns and only when nothing of ours is mid-run.
echo "reap: godot=$(pgrep -fc 'Godot_v4.3' || true) xvfb=$(pgrep -fc Xvfb || true) zombies=$(ps -eo stat | awk '$1 ~ /^Z/' | wc -l) load=$(cut -d' ' -f1-3 /proc/loadavg)"
if [ "$1" = "--kill" ]; then
  ps -eo pid,args | grep -- '--main-pack /tmp/wC/out/index.pck' | grep -v grep | awk '{print $1}' | xargs -r kill -9 2>/dev/null
  ps -eo pid,args | grep -- 'Xvfb :' | grep -v grep | awk '{print $1}' | xargs -r kill -9 2>/dev/null
  sleep 1
  echo "reap after kill: godot=$(pgrep -fc 'Godot_v4.3' || true) xvfb=$(pgrep -fc Xvfb || true) zombies=$(ps -eo stat | awk '$1 ~ /^Z/' | wc -l)"
fi
