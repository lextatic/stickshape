#!/bin/sh
# Removes the app and the background service, keeps your settings, and shows PlayStation controllers to Steam and games again.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
if [ -e /run/.containerenv ]; then exec distrobox-host-exec sh "$here/off.sh"; fi
sudo systemctl disable --now stickshape.service 2>/dev/null || true
sudo rm -f /etc/systemd/system/stickshape.service /etc/udev/rules.d/72-stickshape-hide.rules /var/lib/stickshape/stickshape
sudo rmdir /var/lib/stickshape 2>/dev/null || true
sudo systemctl daemon-reload
sudo udevadm control --reload
share="${XDG_DATA_HOME:-$HOME/.local/share}"
rm -f "$share/stickshape/stickshape-app" "$share/applications/stickshape.desktop" "$share/icons/hicolor/scalable/apps/stickshape.svg"
rmdir "$share/stickshape" 2>/dev/null || true
rm -f "$HOME/.config/stickshape/control.sock"
echo "Done. Unplug the controller and plug it back in."
