# Security

[中文](SECURITY.zh.md)

Lonicera includes root access and runs on phones with an unlocked bootloader, so it suits development devices best.

Lonicera is currently based on kernel 6.6.118 from the android15-6.6-2026-01 branch. Upstream security fixes are picked up when the kernel base is updated.

SELinux enforcing mode, KCFI, symbol versioning and module signature protection are enabled as in the standard GKI configuration.

## Module signing

Each build generates its own module signing key in the build output, at `common/kernel_aarch64/certs/signing_key.pem`. Keep this file private, because modules signed with it are trusted by that kernel. The kernel also trusts the certificate used for the stock GKI modules.

## Reporting a problem

Use GitHub's private vulnerability reporting, and keep the details out of public pull requests. Problems in Linux, FinaSU or SUSFS are best reported to those projects.
