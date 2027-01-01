#!/bin/sh
# Usage, after ./build.sh: ./package.sh 0.1.0
set -eu
cd "$(dirname "$0")"
version=$1
name=stickshape-$version-linux-x86_64
rm -rf "dist/$name"
mkdir -p "dist/$name/app"
cp stickshape stickshape-app README.md CHANGELOG.md LICENSE "dist/$name/"
cp -r hide docs licenses "dist/$name/"
cp app/stickshape.svg app/stickshape.desktop "dist/$name/app/"
tar -C dist --owner=0 --group=0 --sort=name -czf "dist/$name.tar.gz" "$name"
(cd dist && sha256sum "$name.tar.gz" > SHA256SUMS.txt)
echo "dist/$name.tar.gz"
