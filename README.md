# Outdoor Adventures mod kit

## Windows quick start

Install Python 3.9+ with the py launcher. Extract the ZIP and drag the original USA ISO from File Explorer onto Build Mod.bat. Allow 5 GB free. Wait for Verified, then open Outdoor-Mod.iso from this folder in PCSX2. The batch file creates the $1 shop edit if missing and includes existing mods. No game files are bundled.

## Manual setup

For the USA PS2 disc SLUS_211.92. Keep the original ISO in its Cabela's subfolder. Open Outdoor-Mod.iso in PCSX2 after setting up your own console BIOS. On Mac, Play Mod.command looks for PCSX2 in Applications. Boot fresh instead of loading a save state. Use a separate memory card for testing. Check shop prices against the original game. The example changes 93 positive integer cost calls to $1 in REGISTERITEMS.LUA. Unlock requirements are unchanged. The game may override prices or use other data at runtime.

## Make another mod

Run from this folder with Python 3.9 or newer.

1. Search with `python3 mod.py list M01`. Browse the extracted scripts under originals. Use `python3 mod.py extract .BSP` for maps or omit the filter for all assets. Extraction skips existing files.
2. Copy a file from originals into mods keeping its directory structure. For example, copy SCRIPTS/MISSIONS/M01/M01C.LUA and edit the Walleye count and matching message. Preserve encoding and line endings. Move REGISTERITEMS.LUA out of mods if you want stock prices.
3. Run `python3 mod.py build`. Each build starts with the original disc and replaces Outdoor-Mod.iso only after checking every decoded archive entry. Allow about 4.2 GiB of temporary space. Quit the emulator before rebuilding. To play without any changes open the original disc. To regenerate the price example with its file absent run `python3 mod.py example`.

## Archive notes

DATA/DATA.ARC uses 2048-byte sectors. Its last sector begins with ARC and a null byte followed by five little-endian uint32 values for version, index sector, raw index length, compressed length and entry count. The zlib index holds ARCH records with sector, allocated sectors, raw size, stored size, compression flag and path length including the null terminator. The builder preserves sector locations and rejects edits exceeding their allocation. It checks bytes, not script syntax or game behavior. No executable, movie or BIOS changes are involved. Keep game assets and disc images local.
