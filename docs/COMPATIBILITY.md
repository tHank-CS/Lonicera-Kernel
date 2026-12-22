# Compatibility

F1.3 is made for the OnePlus 13T (PKX110) on ColorOS `PKX110_17.0.2.300(CN01)` with an unlocked bootloader.

| Configuration | Status |
|---|---|
| PKX110, 17.0.2.300, slot A | Tested |
| Stock kernel modules of 17.0.2.300 | Tested |
| FinaSU 2.1.1 with the matching manager | Tested |
| Stock ES4G and SCX modules with HMBIRD | Tested |
| PKX110, 17.0.2.300, slot B | Untested |
| Other ColorOS versions on PKX110 | Needs a new module check and certificate |
| OnePlus 13 and other SM8750 phones | Unsupported, different firmware and modules |
| 16K page size | Unsupported, this is a 4K kernel |
| Locked bootloader | Unsupported |

After a system update, compare the symbols, CRCs and signatures of the new stock modules with the kernel, then test with a temporary boot.
