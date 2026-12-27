# Contributing and maintenance

[中文](CONTRIBUTING.zh.md)

Lonicera is a personal project for the OnePlus 13T, maintained in spare time. Changes go through pull requests, and replies may take a while. The issue tracker is turned off.

## Making a change

1. Choose a target using [Branches and roadmap](docs/BRANCHES.md). Start fixes and conservative tuning from `dev`. Start new algorithms and experiments that may affect compatibility from `exp`. The `main` branch holds versions tested on the phone.
2. Follow the [build guide](docs/BUILD.md) to set up a workspace with `scripts/sync.py` and `scripts/apply.py`. Edit and commit the source in that workspace.
3. Run `python3 scripts/export.py WORKSPACE` to regenerate the patches and `manifest/patched.json`. Review the changes before submitting them. Update the kernel's `KSU_VERSION_FULL` for a new version. Export never approves new artifacts. Use the [development build record](docs/BUILD.md#development-rebuilds-and-release-identity) for test packages.
4. Open a pull request against the chosen branch. When moving an experiment to `dev`, submit only the individual change you verified and its dependencies.

Keep one topic per commit, and state where the code comes from and its license. The existing patches show the format.

New kernel code, scripts and documentation are GPL-2.0-only, and source files start with an SPDX line. Changes to the build system in `patches/build-kernel` stay under Apache-2.0. Add a `Signed-off-by:` line to certify the [Developer Certificate of Origin](https://developercertificate.org/).

## Updating components

1. Update one component at a time. Use `dev` for focused fixes that preserve compatibility. Start full LTS updates and changes that may affect stock interfaces on `exp`.
2. Update the commit and tree ID in [the upstream manifest](manifest/upstream.json) or replace the component's import patch in the source workspace. Keep Lonicera changes in separate patches.
3. Rebase the local patches in the workspace, run `python3 scripts/export.py WORKSPACE`, rebuild and check compatibility with stock modules. Update the [upstream sources](docs/ARCHITECTURE.md#upstream-sources) and record the results.
4. Before publishing, complete the [release checklist](#release-checklist).

## Test results

Test results can be added to a pull request. Include the device, system version, Lonicera version and what you tested. For experiments, include the control commit, which interfaces may differ, benefits and costs. State if you only ran offline checks.

Remove serial numbers and personal data from logs. Keep keys and stock firmware out of commits and attachments.

## Release checklist

### Source and build

- [ ] The candidate follows [Branches and roadmap](docs/BRANCHES.md), with each change from `exp` retested on `dev`
- [ ] Patches are up to date and the work tree is clean
- [ ] `sync.py` and `apply.py` succeed in an empty directory
- [ ] The build succeeds, and its log, `.config` and hashes are archived
- [ ] Symbols, CRCs and signatures match the target firmware's stock modules for both normal boot and recovery
- [ ] KCFI, BTF, scheduler callbacks and stock probe targets have been checked and differences documented
- [ ] The eight digests, kernel Build ID and kernel release in `baseline/<version>.json` come from the same accepted `build.json`. The .300 boot size and digest have been checked
- [ ] The version, `source.inputs_sha256`, baseline file digest, `System.map`, `vmlinux`, kernel ID offset, normalized image digest, installer template and older firmware boot digests have been checked against `manifest/release.json`. Preserve older baselines and never auto-enroll unknown inputs
- [ ] Both `compare.py --strict` and `test_identity.py` pass. The default packers use the same originals, with titles, target firmware, output digests and readback checked

### Phone

- [ ] The stock `boot` image is ready and its hash is checked
- [ ] The Build ID, modules, root, SELinux and kernel log have been checked after a temporary boot
- [ ] The installed image has been read back and verified, followed by two restarts and a cold boot
- [ ] Android and recovery have been tested separately, including checks on Android for suspend and resume, HMBIRD activation and exit, and affected features
- [ ] The release files are the ones tested on the phone
- [ ] Both suites in `installer/test_zip.sh` with `--release` pass without skips, and the same ZIP has been installed on a phone

### Release

- [ ] Binaries follow the terms in [Licensing](docs/LICENSING.md) and come with full source, `.config`, build scripts and license texts
- [ ] Changelog, testing notes and known issues are updated in English and Chinese
- [ ] The tested commit is tagged on `main` and existing tags are unchanged
