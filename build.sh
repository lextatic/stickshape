#!/bin/sh
set -eu
cd "$(dirname "$0")"

# Empty stand-ins for SDL3: linking only needs the function names, and tests run without SDL.
lib=app/vendor/lib
stand_ins() {
  rm -rf $lib
  mkdir -p $lib
  for pair in SDL3:SDL SDL3_ttf:TTF; do
    name=lib${pair%:*}
    grep -oE "\"${pair#*:}_[A-Za-z0-9]+\"" app/sdl.blood | tr -d '"' | sort -u | sed 's/.*/void &(void){}/' > $lib/$name.c
    if [ "$1" = test ]; then
      cc -c -fPIC $lib/$name.c -o $lib/$name.o
      ar rcs $lib/$name.a $lib/$name.o
    else
      cc -shared -fPIC -nostdlib -Wl,-soname,$name.so.0 $lib/$name.c -o $lib/$name.so
    fi
  done
}

stand_ins test
blood test
[ "${1:-}" = test ] && exit
stand_ins app
# A running program's file can't be written to, only replaced.
blood build stickshape.main --release -o ./stickshape.new
mv ./stickshape.new ./stickshape
blood build stickshape_app.main --release -o ./stickshape-app.new
mv ./stickshape-app.new ./stickshape-app
