# koushi-matrix-bin (AUR packaging)

Source of truth for the [`koushi-matrix-bin`](https://aur.archlinux.org/packages/koushi-matrix-bin)
AUR package, which directly picks the official `Koushi-linux-x64.PKGBUILD` and
`Koushi-linux-x64-pacman.tar.gz` pacman release assets from
[shinaoka/koushi-matrix](https://github.com/shinaoka/koushi-matrix).

## Automation

[`update-aur.yml`](.github/workflows/update-aur.yml) runs daily. It reads the
newest upstream release, verifies that `Koushi-linux-x64-pacman.tar.gz`,
`Koushi-linux-x64.PKGBUILD`, and `Koushi-linux-x64.PKGBUILD.sha256` are present,
verifies the `PKGBUILD` SHA-256, adopts the upstream `PKGBUILD` (keeping the
`# Maintainer:` header), builds the package once with `makepkg` to prove the
tarball source and SHA-512 resolve, and pushes `PKGBUILD` and `.SRCINFO` to the
AUR.

Nothing happens when upstream has not released, when the release carries no
pacman release assets, or when the checksum file is malformed or mismatches.

The workflow needs no attention: it also commits a monthly stamp file, so
GitHub never suspends the schedule for the 60-day inactivity rule. A failing
run emails the repository owner. The Actions tab still offers **Run workflow**
for an immediate check after an upstream release.

## Manual release

```bash
git clone ssh://aur@aur.archlinux.org/koushi-matrix-bin.git
cd koushi-matrix-bin
curl -fsSLO "https://github.com/shinaoka/koushi-matrix/releases/download/v<version>/Koushi-linux-x64.PKGBUILD"
curl -fsSLO "https://github.com/shinaoka/koushi-matrix/releases/download/v<version>/Koushi-linux-x64.PKGBUILD.sha256"
sha256sum --check Koushi-linux-x64.PKGBUILD.sha256
# prepend Maintainer comment if missing, move to PKGBUILD
makepkg --printsrcinfo > .SRCINFO
makepkg -f            # verify it builds
git commit -am "Update to <version>" && git push
```

## Packaging notes

- `-bin` package: it installs the upstream `Koushi-linux-x64-pacman.tar.gz`
  release archive rather than building from source, which would otherwise need
  the Rust toolchain, Node, and the vendored `matrix-rust-sdk` submodule for
  every user.
- The upstream pacman archive includes `/usr/share/koushi-desktop/package-managed`
  so the in-app updater recognizes the installation as package-managed and
  defers updates to `pacman`.
- Upstream's generated `PKGBUILD` manages `depends`, `optdepends` (GStreamer
  plugins for media playback), `provides`/`conflicts` (`koushi-desktop`,
  `koushi-matrix`), and `options=('!strip' '!debug')`.
