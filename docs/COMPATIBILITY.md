# Compatibility

[中文](COMPATIBILITY.zh.md)

Lonicera is made for the OnePlus 13T (PKX110) on ColorOS `PKX110_17.0.2.300(CN01)` with an unlocked bootloader.

The table covers F1.3.2fix. See [Testing](TESTING.md) for results by build.

| Configuration | Status |
|---|---|
| PKX110, 17.0.2.300, slot A | Temporary boot, AnyKernel3 installation, readback and a normal restart passed. Cold boot pending |
| Loaded kernel modules on 17.0.2.300 | All 700 were live, with the same names and Build IDs as on F1.3.2 |
| Built-in FinaSU 2.1.1 with ksud 2.2.0 | Root working, SELinux enforcing |
| Stock ES4G and SCX modules with HMBIRD | Game sessions tested on F1.3. Pending on F1.3.2fix |
| PKX110, 17.0.2.300, slot B | Untested |
| PKX110, 17.0.1.201 and 17.0.0.104 | Experimental. Checked offline, not yet started on a phone. The `boot` image has to match the version |
| Other ColorOS versions on PKX110 | Refused by the installer until their stock package has been checked |
| OnePlus 13 and other SM8750 phones | Unsupported, different firmware and modules |
| 16K page size | Unsupported, this is a 4K kernel |
| Locked bootloader | Unsupported |

## Offline checks

F1.3.2fix was checked against the stock modules in all three full packages. For the two older versions, the certificate inside the kernel was replaced as in the packaged images.

| | 17.0.0.104 | 17.0.1.201 | 17.0.2.300 |
|---|---|---|---|
| Symbol CRCs, normal startup | 40,717 / 40,717 | 40,880 / 40,880 | 40,950 / 40,950 |
| Symbol CRCs, recovery | 25,124 / 25,124 | 25,282 / 25,282 | 25,326 / 25,326 |
| Signed system modules accepted | 96 / 96 | 96 / 96 | 96 / 96 |
| HMBIRD structures of the stock kernel, compared with 17.0.2.300 | Same | Same | Reference |

F1.3 and F1.3fix had the same CRC and signature results. F1.3.2 was checked only against 17.0.2.300. The check for functions probed by stock modules (patch 0011 in F1.3.2fix) also covers only 17.0.2.300.

These results make it likely that the modules load. They do not show that the phone starts or that every function works.

## System updates

Restore the stock `boot` image before a system update. After a system update, compare the symbols, CRCs and signatures of the new stock modules with the kernel, then test with a temporary boot.
