# Compatibility

[中文](COMPATIBILITY.zh.md)

Lonicera is made for the OnePlus 13T (PKX110) on ColorOS `PKX110_17.0.2.300(CN01)` with an unlocked bootloader.

The table shows the results for F1.3. F1.3.2 has only been started with a temporary boot on slot A of 17.0.2.300, see [Testing](TESTING.md).

| Configuration | Status |
|---|---|
| PKX110, 17.0.2.300, slot A | Tested |
| Stock kernel modules of 17.0.2.300 | Tested |
| FinaSU 2.1.1 with the matching manager | Tested |
| Stock ES4G and SCX modules with HMBIRD | Tested |
| PKX110, 17.0.2.300, slot B | Untested |
| PKX110, 17.0.1.201 and 17.0.0.104 | Experimental. Checked offline, not yet started on a phone. The `boot` image has to match the version |
| Other ColorOS versions on PKX110 | Refused by the installer until their stock package has been checked |
| OnePlus 13 and other SM8750 phones | Unsupported, different firmware and modules |
| 16K page size | Unsupported, this is a 4K kernel |
| Locked bootloader | Unsupported |

## Offline checks

F1.3 was compared with the stock kernel modules in the full packages. For the two older versions, the certificate inside the kernel was replaced as in the packaged images.

| | 17.0.0.104 | 17.0.1.201 | 17.0.2.300 |
|---|---|---|---|
| Symbol CRCs, normal startup | 40,717 / 40,717 | 40,880 / 40,880 | 40,950 / 40,950 |
| Symbol CRCs, recovery | 25,124 / 25,124 | 25,282 / 25,282 | 25,326 / 25,326 |
| Signed system modules accepted | 96 / 96 | 96 / 96 | 96 / 96 |
| HMBIRD structures of the stock kernel, compared with 17.0.2.300 | Same | Same | Reference |

F1.3.2 was only compared with 17.0.2.300, with the same results as F1.3: 40,950 / 40,950, 25,326 / 25,326 and 96 / 96. The two older versions have not been checked with it.

These results make it likely that the modules load. They do not show that the phone starts or that every function works.

## System updates

Restore the stock `boot` image before a system update. After a system update, compare the symbols, CRCs and signatures of the new stock modules with the kernel, then test with a temporary boot.
