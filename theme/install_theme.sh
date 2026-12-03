#!/bin/sh
# usage: install_theme.sh <twrp>/bootable/recovery   (then set TW_THEME := portrait_hdeath)
set -e
R="${1:?path to bootable/recovery}"
T="$(cd "$(dirname "$0")" && pwd)/bootable/recovery/gui/theme"
[ -e "$R/gui/theme/common/portrait.xml.stock" ] || cp "$R/gui/theme/common/portrait.xml" "$R/gui/theme/common/portrait.xml.stock"
cp "$T/common/portrait.xml" "$R/gui/theme/common/portrait.xml"
cp "$T/common/fonts/"*.ttf "$R/gui/theme/common/fonts/"
rm -rf "$R/gui/theme/portrait_hdeath"; mkdir -p "$R/gui/theme/portrait_hdeath"
cp -r "$T/portrait_hdeath/." "$R/gui/theme/portrait_hdeath/"
echo "H-Death theme installed"
