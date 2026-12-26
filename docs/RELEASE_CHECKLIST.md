# Release checklist

[中文](RELEASE_CHECKLIST.zh.md)

## Source and build

- [ ] The candidate follows [Branches and roadmap](BRANCHES.md), with each change from `exp` retested on `dev`
- [ ] Patches are up to date and the work tree is clean
- [ ] `sync.py` and `apply.py` succeed in an empty directory
- [ ] The build succeeds, and its log, `.config` and hashes are archived
- [ ] Symbols, CRCs and signatures match the target firmware's stock modules for both normal boot and recovery
- [ ] KCFI, BTF, scheduler callbacks and stock probe targets have been checked and differences documented
- [ ] `baseline/<version>.json` is added

## Phone

- [ ] The stock `boot` image is ready and its hash is checked
- [ ] The Build ID, modules, root, SELinux and kernel log have been checked after a temporary boot
- [ ] The installed image has been read back and verified, followed by two restarts and a cold boot
- [ ] Android and recovery have been tested separately, including checks on Android for suspend and resume, HMBIRD activation and exit, and affected features
- [ ] The release files are the ones tested on the phone
- [ ] `installer/test_zip.sh` passes, and the ZIP is installed once on a phone

## Release

- [ ] Binaries follow the terms in [Licensing](LICENSING.md) and come with full source, `.config`, build scripts and license texts
- [ ] Changelog, testing notes and known issues are updated in English and Chinese
- [ ] The tested commit is tagged on `main` and existing tags are unchanged
