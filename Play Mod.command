#!/bin/zsh
cd "${0:A:h}" || exit 1
for app in /Applications/*[Pp][Cc][Ss][Xx]2*.app(N) ~/Applications/*[Pp][Cc][Ss][Xx]2*.app(N); do
    exec open -a "$app" "$PWD/Outdoor-Mod.iso"
done
echo 'Install PCSX2 in Applications and configure your PS2 BIOS first.'
echo 'https://pcsx2.net/downloads/'
