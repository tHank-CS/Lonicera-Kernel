# Release checklist

[中文](RELEASE_CHECKLIST.zh.md)

## Source and build

- [ ] Patches are up to date and the work tree is clean
- [ ] `sync.py` and `apply.py` succeed in an empty directory
- [ ] The build succeeds, and its log, `.config` and hashes are archived
- [ ] Symbols, CRCs and signatures match the stock modules of the target firmware
- [ ] `baseline/<version>.json` is added

## Phone

- [ ] The stock `boot` image is ready and its hash is checked
- [ ] Temporary boot: Build ID, modules, root, SELinux and kernel log
- [ ] Installed: read-back, two restarts and a cold boot
- [ ] The release files are the ones tested on the phone
- [ ] `installer/test_zip.sh` passes, and the ZIP is installed once on a phone

## Release

- [ ] Binaries follow the terms in [Licensing](LICENSING.md) and come with full source, `.config`, build scripts and license texts
- [ ] Changelog, testing notes and known issues are updated in English and Chinese
- [ ] The version is tagged on `main`
