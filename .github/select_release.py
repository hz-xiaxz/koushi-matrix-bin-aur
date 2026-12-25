"""Select the highest stable or numbered beta with complete Arch assets."""

import json
import re
import sys

VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)(?:-beta\.(\d+))?")
REQUIRED = {
    "Koushi-linux-x64-pacman.tar.gz",
    "Koushi-linux-x64.PKGBUILD",
    "Koushi-linux-x64.PKGBUILD.sha256",
}


def version_key(match):
    major, minor, patch, beta = match.groups()
    return int(major), int(minor), int(patch), beta is None, int(beta or 0)


def select_release(releases, current):
    floor = version_key(VERSION.fullmatch(current))
    selected = None
    for release in releases:
        tag = release["tag_name"]
        match = VERSION.fullmatch(tag.removeprefix("v"))
        if release["draft"] or not tag.startswith("v") or not match:
            continue
        if release["prerelease"] and match[4] is None:
            continue
        if not REQUIRED.issubset(asset["name"] for asset in release["assets"]):
            continue
        key = version_key(match)
        if key >= floor:
            selected, floor = tag, key
    return selected


if __name__ == "__main__":
    releases = (release for page in json.load(sys.stdin) for release in page)
    print(select_release(releases, sys.argv[1]) or "")
