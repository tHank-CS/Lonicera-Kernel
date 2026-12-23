# Recovery

[中文](RECOVERY.zh.md)

## Before installing

- Save the stock `boot` image of your current system version on a computer and check its hash:

  | System | SHA-256 |
  |---|---|
  | `PKX110_17.0.2.300(CN01)` | `bc44548d67190bc2a37c8e5b8040c3b3d81a49b585c79ca17ef86ecb51e5eecc` |
  | `PKX110_17.0.1.201(CN01)` | `276e3993508ffe5f6d4c45689491cb6f793ce303fc95d79170d5c347c2b6d071` |
  | `PKX110_17.0.0.104(CN01)` | `65310dde9cb71b4c3f433c80131c0d904461a26601d5e2ae6397dee8d972cb62` |

- Copy the backup made by the AnyKernel3 installer to a computer before restarting. It cannot be read from a phone that does not start.
- Use a reliable USB data cable and practise entering the bootloader.
- Check the active slot, and whether the other slot can boot.
- Try the new image with a temporary boot first. Use the image made for your system version.

Keep the bootloader unlocked, and leave the `persist` partition and bootloader firmware alone. There is no public EDL recovery method for this phone, so a working bootloader is what makes recovery possible.

## If the phone does not boot

1. Force a restart. When the screen goes black, hold volume down and power to enter the bootloader. If the computer does not detect the phone, reconnect the USB cable, turn the plug over, or try the original cable and another port.
2. Check the device, the unlock state and the active slot.
3. Start the stock kernel temporarily:

   ```
   fastboot boot stock-boot.img
   ```

4. If the phone starts normally, restore the stock image to the active slot. For slot A:

   ```
   fastboot flash boot_a stock-boot.img
   ```

5. After startup, read the partition back and check its hash.

If the stock kernel also fails to start, check recently installed root modules. When using a boot rescue module, wait at least a minute after startup before restarting, so that the boot is counted as successful.

The commands in step 4 were tested on 17.0.2.300 with a working F1.3. That does not guarantee that a phone with a damaged kernel can still enter the bootloader.
