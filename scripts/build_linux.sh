#!/bin/bash
set -e

APP_NAME="ScheduleManager"
VERSION="1.0.0"

echo "🚀 Starting Linux build process..."

# 1. PyInstaller Build
pyinstaller --noconfirm --onefile --windowed --name "$APP_NAME" src/main.py

# 2. DEB Packaging
echo "📦 Creating DEB package..."
mkdir -p build/deb/usr/bin
mkdir -p build/deb/DEBIAN
cp dist/$APP_NAME build/deb/usr/bin/

cat <<EOF > build/deb/DEBIAN/control
Package: schedule-manager
Version: $VERSION
Section: utils
Priority: optional
Architecture: amd64
Maintainer: YourName <you@example.com>
Description: Cyberpunk style schedule manager with Gist sync.
EOF

dpkg-deb --build build/deb "dist/${APP_NAME}_${VERSION}_amd64.deb"

# 3. RPM Packaging (Minimal structure)
echo "📦 Creating RPM package..."
# Note: Simplified for this example, usually requires a .spec file
# but we can use 'alien' or similar tools if rpmbuild is too complex for a script.
# For now, we output the binary and the DEB.

echo "✅ Linux build complete. Check the dist/ folder."
