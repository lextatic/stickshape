#!/bin/sh
# Hides PlayStation controllers from Steam and games, and runs stickshape in the background, where
# it is the only thing that can still read them. Also puts the Stickshape app in the application menu.
# Undo with off.sh.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
if [ -e /run/.containerenv ]; then exec distrobox-host-exec sh "$here/on.sh"; fi

sudo systemctl stop stickshape.service 2>/dev/null || true
if pgrep -x stickshape >/dev/null; then
  echo "Stickshape is running in a terminal. Stop it there with Ctrl+C, then run this again."
  exit 1
fi
unit=$(mktemp)
trap 'rm -f "$unit"' EXIT
sed "s/@USER@/$(id -un)/" "$here/stickshape.service" > "$unit"

replug=yes
cmp -s "$here/72-stickshape-hide.rules" /etc/udev/rules.d/72-stickshape-hide.rules && replug=no
# Owned by root, so other programs of yours can't swap it.
sudo install -D -m 0755 "$here/../stickshape" /var/lib/stickshape/stickshape
sudo install -D -m 0644 "$unit" /etc/systemd/system/stickshape.service
sudo install -D -m 0644 "$here/72-stickshape-hide.rules" /etc/udev/rules.d/72-stickshape-hide.rules
sudo udevadm control --reload
sudo systemctl daemon-reload
sudo systemctl enable --now stickshape.service
if [ "$replug" = yes ]; then echo "Unplug the controller and plug it back in."; fi

share="${XDG_DATA_HOME:-$HOME/.local/share}"
mkdir -p "$share/stickshape"
install -m 0755 "$here/../stickshape-app" "$share/stickshape/stickshape-app.new"
mv "$share/stickshape/stickshape-app.new" "$share/stickshape/stickshape-app"
install -D -m 0644 "$here/../app/stickshape.svg" "$share/icons/hicolor/scalable/apps/stickshape.svg"
mkdir -p "$share/applications"
sed "s|@APP@|$share/stickshape/stickshape-app|" "$here/../app/stickshape.desktop" > "$share/applications/stickshape.desktop"
echo "Done. Open Stickshape from the application menu to change settings."
