# Contributing

[中文](CONTRIBUTING.zh.md)

Lonicera is a personal project for the OnePlus 13T, maintained in spare time. Changes go through pull requests, and replies may take a while. The issue tracker is turned off.

## Making a change

1. Choose a target using [Branches and roadmap](docs/BRANCHES.md). Start fixes and conservative tuning from `dev`. Start new algorithms and experiments that may affect compatibility from `exp`. The `main` branch holds versions tested on the phone.
2. Create a workspace with `scripts/sync.py` and `scripts/apply.py`, then change and commit the source there.
3. Run `scripts/export.py WORKSPACE` to update the patches and `manifest/patched.json`.
4. Open a pull request against the chosen branch. When moving an experiment to `dev`, submit only the individual change you verified and its dependencies.

Keep one topic per commit, and state where the code comes from and its license. The existing patches show the format.

New kernel code, scripts and documentation are GPL-2.0-only, and source files start with an SPDX line. Changes to the build system in `patches/build-kernel` stay under Apache-2.0. Add a `Signed-off-by:` line to certify the [Developer Certificate of Origin](https://developercertificate.org/).

## Test results

Test results can be added to a pull request. Include the device, system version, Lonicera version and what you tested. For experiments, include the control commit, which interfaces may differ, benefits and costs. State if you only ran offline checks.

Remove serial numbers and personal data from logs. Keep keys and stock firmware out of commits and attachments.
