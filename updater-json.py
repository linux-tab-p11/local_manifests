#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Writes the JSON that the LineageOS Updater app reads for an update package.

    updater-json.py lineage-24.0-<date>-UNOFFICIAL-j606l.zip <release tag> > j606l.json

The format is in packages/apps/Updater/README.md. The app takes the build
whose type matches ro.lineage.releasetype and whose date is newer than the
running one. The package is a file of the release the tag names, whose
download URL it gets.
"""

import hashlib
import json
import os
import sys
import zipfile

RELEASES = "https://github.com/linux-tab-p11/local_manifests/releases/download"


def main():
    if len(sys.argv) != 3:
        sys.exit(f"usage: {sys.argv[0]} <update package> <release tag>")
    package, tag = sys.argv[1], sys.argv[2]
    filename = os.path.basename(package)
    # lineage-<version>-<date>-<type>-<device>.zip, as vendor/lineage names it
    _, version, _, release_type, _ = filename.removesuffix(".zip").split("-")

    with zipfile.ZipFile(package) as ota:
        # One key=value per line (build/make/tools/releasetools/ota_utils.py)
        lines = ota.read("META-INF/com/android/metadata").decode().splitlines()
    metadata = dict(line.split("=", 1) for line in lines)

    sha256 = hashlib.sha256()
    with open(package, "rb") as f:
        while chunk := f.read(1 << 20):
            sha256.update(chunk)

    json.dump([{
        "datetime": int(metadata["post-timestamp"]),
        "files": [{
            "filename": filename,
            "os_patch_level": metadata["post-security-patch-level"],
            "os_sdk_level": int(metadata["post-sdk-level"]),
            "ota_property_files": metadata["ota-property-files"],
            "sha256": sha256.hexdigest(),
            "size": os.path.getsize(package),
            "url": f"{RELEASES}/{tag}/{filename}",
        }],
        "type": release_type.lower(),
        "version": version,
    }], sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
