#!/bin/sh
# Puts the room films into the Mac's two render lanes. sh make_jobs.sh [film project folder]
# Safe to run again: a job that waits is rewritten, finished pictures are skipped. Writes only 50-rooms-* jobs; renders go to out/rooms.
R=${1:-/Users/sabsai/Code/ddc-hero-film}
cd "$R" || exit 1
B=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p queue/todo queue2/todo out/rooms
n=10
job() { # lane, name, room, wide|tall, out, frames, w, h, samples, [wall colour]
  n=$((n + 1)); J="$1/todo/50-rooms-$n-$2.job"
  { echo "cd $R || exit 1"
    [ "$2" = walls ] || echo "DD_TEX=$R/tex $B -b --python-exit-code 1 --python svc/rooms/rooms_film.py -- $3 $4 out/rooms/$5 $6 $7 $8 $9 gpu"
    if [ "$2" = walls ]; then for c in sand:.60,.545,.47 sage:.30,.345,.29 blue:.24,.32,.40 clay:.52,.30,.22 white:.74,.72,.68; do
      echo "DD_TEX=$R/tex $B -b --python-exit-code 1 --python svc/rooms/rooms_film.py -- $3 wide out/rooms/walls/$3_${c%%:*} 287d,287 2560 1440 128 gpu ${c#*:} || exit 1"; done; fi
  } > "$J.part" && mv "$J.part" "$J"
}
stills() { job "$1" "still-$2-wide" "$2" wide "stills/$2_wide" 287d,287 3840 2160 192; job "$1" "still-$2-tall" "$2" tall "stills/$2_tall" 287d,287 2160 3840 192; }
film() { if [ "$3" = wide ]; then job "$1" "film-$2-wide" "$2" wide "$2_wide" 0:287 1920 1080 96; else job "$1" "film-$2-tall" "$2" tall "$2_tall" 0:287 1080 1920 96; fi; }
stills queue two;     stills queue living;  stills queue nursery
film queue living wide; film queue two wide; film queue nursery wide; film queue two tall; film queue beauty tall
n=10
stills queue2 teen;   stills queue2 beauty
film queue2 teen wide; film queue2 beauty wide; film queue2 living tall; film queue2 nursery tall; film queue2 teen tall
for r in two living; do job queue walls $r; done
for r in teen beauty nursery; do job queue2 walls $r; done
ls queue/todo queue2/todo
