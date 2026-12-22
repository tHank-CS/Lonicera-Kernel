# Recovery

## Before installing

- Save the stock `boot` image of your current system version and check its hash. The SHA-256 for `PKX110_17.0.2.300(CN01)` is `bc44548d67190bc2a37c8e5b8040c3b3d81a49b585c79ca17ef86ecb51e5eecc`.
- Use a reliable USB data cable and practise entering the bootloader.
- Check the active slot, and whether the other slot can boot.
- Try the new image with a temporary boot first.

Keep the bootloader unlocked, and leave the `persist` partition and bootloader firmware alone. There is no public EDL recovery method for this phone, so a working bootloader is what makes recovery possible.

## If the phone does not boot

1. Force a restart. When the screen goes black, hold volume down and power to enter the bootloader. Reconnect the USB cable if the computer does not detect the phone.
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

This procedure uses the same commands as installation. A full restore is still on the [test list](TESTING.md#still-to-test).
