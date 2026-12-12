# Local manifests

`j606l.xml`: Lenovo Tab P11 LTE (TB-J606L) on LineageOS 24 with the
quasi-mainline kernel. Copy it into `.repo/local_manifests/` of a
`lineage-24.0` checkout and run `repo sync`. How to build and install is in
the README of the [device tree](https://github.com/linux-tab-p11/android_device_lenovo_j606l).

## Releases

The builds are published as releases of this repository, the one that pins
the sources: each release carries the manifest with the exact revision of
every project it was built from. A release, tagged `24.0-<date>` with the
date of the build, holds:

| File | Use |
|---|---|
| `lineage-24.0-<date>-UNOFFICIAL-j606l.zip` | the update package, for the Updater app or `adb sideload` |
| `boot.img`, `dtbo.img`, `recovery.img`, `vbmeta.img`, `system.img`, `vendor.img` | the images of the first installation, with fastboot |
| `j606l-<date>.xml` | the manifest of the build, every project at its revision |
| `j606l.json` | what the Updater app reads |

The build sets `lineage.updater.uri` to
`https://github.com/linux-tab-p11/local_manifests/releases/latest/download/j606l.json`:
the Updater app reads the JSON of the latest release, and offers its package
when it is newer than the running build.

To make a release, from the top of the checkout, with the release keys in
`vendor/lineage-priv/keys`: the build user and host take the neutral names
of the build sandbox of AOSP, as in the version of the kernel, and the date
of the build replaces `eng.<user>` in the fingerprint. `installclean` makes
every partition write its `build.prop` again: an incremental build keeps
the fingerprint of an earlier build in those whose properties did not change.

```
DATE=$(date -u +%Y%m%d)    # the date in the name of the update package
export BUILD_USERNAME=nobody BUILD_HOSTNAME=android-build BUILD_NUMBER=$DATE
m installclean
m bacon
OUT=out/target/product/j606l
repo manifest -r -o j606l-$DATE.xml
.repo/local_manifests/updater-json.py $OUT/lineage-24.0-$DATE-UNOFFICIAL-j606l.zip \
    24.0-$DATE > j606l.json
gh release create 24.0-$DATE --repo linux-tab-p11/local_manifests \
    --title "LineageOS 24.0 $DATE" \
    $OUT/lineage-24.0-$DATE-UNOFFICIAL-j606l.zip \
    $OUT/{boot,dtbo,recovery,vbmeta,system,vendor}.img \
    j606l-$DATE.xml j606l.json
```

A release with a broken build can be withdrawn by deleting it: the Updater
then reads the JSON of the release before it.
