#!/bin/sh
set -eu
cd "$(dirname "$0")"
data=${XDG_DATA_HOME:-"$HOME/.local/share"}
themes="$data/themes"
fonts="$data/fonts/GRiD-Compass"
for target in "$themes/GRiD-Compass" "$themes/GRiD-Compass-xhdpi"; do
    if [ -e "$target" ] || [ -L "$target" ]; then
        echo "Already exists: $target. Move it aside before installing." >&2
        exit 1
    fi
done
font="$fonts/Compass1101.ttf"
if [ -L "$fonts" ] || [ -L "$font" ] || { [ -e "$font" ] && ! cmp -s GRiD-Compass/Compass1101.ttf "$font"; }; then
    echo "Existing font differs or is linked. Preserving $font." >&2
    exit 1
fi
mkdir -p "$themes" "$fonts"
cp -R GRiD-Compass GRiD-Compass-xhdpi "$themes/"
[ -f "$font" ] || cp GRiD-Compass/Compass1101.ttf "$fonts/"
if command -v fc-cache >/dev/null; then fc-cache "$fonts"; fi
echo 'Installed GRiD-Compass. Choose it in Appearance and Window Manager.'
