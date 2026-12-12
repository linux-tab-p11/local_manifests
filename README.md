# Local manifests

`j606l.xml`: Lenovo Tab P11 LTE (TB-J606L) on LineageOS 24 with the
quasi-mainline kernel. Copy it into `.repo/local_manifests/` of a
`lineage-24.0` checkout and run `repo sync`. How to build and install is in
the README of the [device tree](https://github.com/linux-tab-p11/android_device_lenovo_j606l).

## Releases

The builds are published as releases of this repository, the one that pins
the sources: each release carries the manifest with the exact revision of
every project it was built from. A release, tagged `24.0-<date>_<time>`
with the UTC date and time of the start of the build, holds:

| File | Use |
|---|---|
| `lineage-24.0-<date>-UNOFFICIAL-j606l.zip` | the update package, for the Updater app or `adb sideload` |
| `boot.img`, `dtbo.img`, `recovery.img`, `vbmeta.img`, `system.img`, `vendor.img` | the images of the first installation, with fastboot |
| `j606l-24.0-<date>_<time>.xml` | the manifest of the build, every project at its revision |

`j606l.json`, in this branch, points the Updater app to the package of the
latest release. The build sets `lineage.updater.uri` to
`https://raw.githubusercontent.com/linux-tab-p11/local_manifests/lineage-24.0/j606l.json`,
and the app offers the package when it is newer than the running build. The
JSON cannot be a file of the release: GitHub serves those through a
redirect, which the app does not follow when it reads the JSON.

To make a release, from the top of the checkout, with the release keys in
`vendor/lineage-priv/keys`: the build user and host take the neutral names
of the build sandbox of AOSP, as in the version of the kernel, and the date
and time of the build replace `eng.<user>` in the fingerprint and name the
release. The package keeps the name LineageOS gives it, with the date alone:
two releases of the same day hold packages of the same name, each in its own
release, and the Updater app tells them apart by the time of the build.
LineageOS can append the time to that name too
(`LINEAGE_VERSION_APPEND_TIME_OF_DAY`), but it reads the clock more than
once in a build, and the name of the package then differs by a few seconds
from the version the build reports. `installclean` makes every partition write its `build.prop` again: an
incremental build keeps the fingerprint of an earlier build in those whose
properties did not change.

```
export BUILD_USERNAME=nobody BUILD_HOSTNAME=android-build
export BUILD_NUMBER=$(date -u +%Y%m%d_%H%M%S)
m installclean
m bacon
OUT=out/target/product/j606l
VERSION=$(sed -n 's/^ro.lineage.version=//p' $OUT/system/product/etc/build.prop)
TAG=24.0-$BUILD_NUMBER
repo manifest -r -o j606l-$TAG.xml
gh release create $TAG --repo linux-tab-p11/local_manifests \
    --title "LineageOS $TAG" \
    $OUT/lineage-$VERSION.zip \
    $OUT/{boot,dtbo,recovery,vbmeta,system,vendor}.img \
    j606l-$TAG.xml
cd .repo/local_manifests
./updater-json.py ../../$OUT/lineage-$VERSION.zip $TAG > j606l.json
git add j606l.json
git commit -m "Release $TAG"
git push origin HEAD:lineage-24.0
```

A release with a broken build is withdrawn by reverting the commit of its
JSON, then deleting it.
