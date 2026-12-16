# GRiD Compass II 1139 for GRUB 2

![UEFI preview](preview.png)

The theme keeps the 320×240 GRiD startup image at its original aspect
ratio. It fits the screen height and centers the image. The menu uses
Compass 1101 with a solid amber selection and black text.

The lower-right indicator uses two alternating diagonal patterns from
the 1101 startup. Each original 3×3 block becomes 9×9 pixels at 720p.
GRUB supplies the remaining seconds to a one-character label. The activity
font draws the blocks in place of the digit. Use a visible menu with
a 1–9 second timeout for continuous alternation. With longer timeouts
the leading digit can stay unchanged for several seconds. Keyboard input
cancels automatic boot and hides the indicator. It shows the countdown,
not disk I/O or OS boot progress.

## Preview without changing the bootloader

Run `./preview.sh` from this folder. The preview boots a temporary
standalone EFI image in QEMU with no network or host disks attached.
The demo entries display their names. Use the arrow keys to select an
entry and Enter to confirm it.
Press Enter again to return to the menu. Close QEMU to exit.
If the countdown selects the default entry, one Enter returns from its
confirmation to the menu with the countdown stopped.

Dependencies on Debian include grub-common, grub-efi-amd64-bin,
qemu-system-x86, and ovmf. Set GRUB_MODULES to the x86_64-efi module
directory and OVMF_DIR to the firmware directory if needed.

## Optional setup on Debian with GRUB 2

Copy the complete `compass` folder into `/boot/grub/themes/` so that
`/boot/grub/themes/compass/theme.txt` and both PF2 fonts sit together.
Check for an existing folder first. Save your current GRUB settings
before changing them. The following settings can be placed in a new
`/etc/default/grub.d/99-compass.cfg` on systems that support drop-ins.

```sh
GRUB_THEME="/boot/grub/themes/compass/theme.txt"
GRUB_GFXMODE="1280x720,1024x768,auto"
GRUB_TIMEOUT_STYLE=menu
GRUB_TIMEOUT=9
```

Use graphical output (gfxterm). Run `sudo update-grub` and check for the
theme path and your normal operating system entries before rebooting.
The theme leaves the actual entries to GRUB. To revert, remove only the
drop-in you added and run `sudo update-grub` again. The demo.cfg file
belongs only to the QEMU preview.

## Rebuild

Run `python3 grub/build.py` from the GTK project with Pillow and
grub-mkfont installed. The prebuilt files in compass are ready to use.
The menu font contains printable ASCII. Other scripts require fallback
fonts from the host. The theme contains no BIOS or bubble-memory image.

## Compass II 1139 capture

MAME 0.276 verified both chips in the non-merged `grid1139.zip`.
The 1139 requires a bubble-memory image. The capture used a temporary
copy of the project's 1101 bubble image. The machine stayed on the
splash during the 30-second capture.

The 512×240 MAME frame displays the splash data in scrambled rows.
Reading the first 76,800 pixels in scan order as 320×240 recovers the
artwork. The resulting `startup-1139.png` is the builder's default.
The menu still uses the 1101 font and GRUB countdown animation.
