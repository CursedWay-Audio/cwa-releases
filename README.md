# CursedWay Audio releases

Downloads of the CursedWay Audio plugins, apps and launcher. This repository holds **release files
only**: installers, portable archives and checksums. The source code is not here.

The easiest way to install and update everything is the **CursedWay Audio Launcher** (the
`launcher-v…` releases). It reads this repository's releases, so it needs no GitHub account or token.

## Products

| Product | Release tags |
| --- | --- |
| CursedWay Audio Launcher | `launcher-vX.Y.Z` |
| Riffgod | `riffgod-vX.Y.Z` |
| CWA GuitarGod | `guitargod-vX.Y.Z` |
| CWA BassGod | `bassgod-vX.Y.Z` |
| CWA ThunderBass | `thunderbass-vX.Y.Z` |
| CWA EQ | `eq-vX.Y.Z` |
| CWA Comp | `comp-vX.Y.Z` |
| CWA VocalGod | `vocalgod-vX.Y.Z` |
| CWA MasterGod | `mastergod-vX.Y.Z` |
| CWA Tune | `autotune-vX.Y.Z` |
| CWA Stereo | `stereo-vX.Y.Z` |
| CWA Saturate | `saturate-vX.Y.Z` |

Each release has the installer for each platform it was built for (`…-windows-x64-setup.exe`,
`…-macos-universal.pkg`, `…-linux-x64.tar.gz`) and `SHA256SUMS.txt`. Check a download before running it:

```
sha256sum -c --ignore-missing SHA256SUMS.txt
```

On Windows PowerShell: `Get-FileHash <file> -Algorithm SHA256` and compare with the line in `SHA256SUMS.txt`.

## How releases get here

Each product's own release workflow builds the files in its (private) repository and then copies the
published release here under the tag `<product>-v<version>`. Nothing is built in this repository, and
releases here are never edited by hand.

## Issues

This repository has no issue tracker. Contact CursedWay Audio for support.
