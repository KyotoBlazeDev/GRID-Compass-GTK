#!/bin/bash
# Build a temporary standalone GRUB menu with no host disks or network.
set -eu
cd "$(dirname "$0")"
modules=${GRUB_MODULES:-/usr/lib/grub/x86_64-efi}
ovmf=${OVMF_DIR:-/usr/share/OVMF}
if [[ ! -f "$modules/gfxmenu.mod" ]]; then
    echo "Set GRUB_MODULES to a directory containing x86_64-efi GRUB modules." >&2
    exit 1
fi
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/esp/EFI/BOOT"
cp "$ovmf/OVMF_VARS_4M.fd" "$tmp/vars.fd"
files=()
for file in compass/{*.png,*.pf2,theme.txt}; do
    files+=("boot/grub/${file##*/}=$file")
done
grub-script-check demo.cfg
grub-mkstandalone -O x86_64-efi -d "$modules" --locales="" --fonts="" \
    -o "$tmp/esp/EFI/BOOT/BOOTX64.EFI" "boot/grub/grub.cfg=demo.cfg" "${files[@]}"
qemu-system-x86_64 "$@" -m 512 -nic none \
    -drive "if=pflash,format=raw,readonly=on,file=$ovmf/OVMF_CODE_4M.fd" \
    -drive "if=pflash,format=raw,file=$tmp/vars.fd" \
    -drive "if=virtio,readonly=on,format=raw,file=fat:ro:$tmp/esp"
