"""
ROUND r18 · Installing Arch
Lane B (W5), PLAN-linux-drill.md B4. Source: G § Installing Arch from scratch;
C § INSTALL (LIVE ISO).

  · FIXTURES   blank: disk.img, 64 MiB of nothing (a sparse file), owned by ada
               disk:  disk.img with a GPT label, label-id
                      01234567-89AB-CDEF-0123-456789ABCDEF, an EFI System
                      partition (16 MiB, from sector 2048) and a Linux one
                      (46 MiB, from sector 34816)
               images: esp.img (40 MiB, FAT32, label BOOT, serial 1A2B3C4D) and
                      root.img (12 MiB, ext4, label arch, UUID
                      33333333-3333-3333-3333-333333333333)
               root:  ~/mnt, a stand-in for the new system's root: etc/ with
                      locale.gen, and usr/share/zoneinfo/Asia/Kolkata
  · ROUND      14 cards: 6 out, 5 mcq (1 with a proof, 4 unproven), 3 code
               (2 proven, 1 unproven)

**SPIKE (W5, 2026-12-13): image files work, real disks never run.** Every claim
below was run in the box as ada, twice, before a card used it.
  · `truncate -s 64M disk.img` then `sfdisk disk.img` with a script (`label:
    gpt`, `label-id:`, `start=2048, size=32768, type=U, uuid=...`) writes a GPT
    into the file. `sfdisk --dump`, `sfdisk -l` and `fdisk -l` read it back, and
    print the same table. `type=U` is "EFI System", `type=L` "Linux filesystem"
  · `mkfs.fat -F32 -i 1A2B3C4D -n BOOT esp.img` and `mkfs.ext4 -F -q -L arch -U
    <uuid> root.img` need no loop device. `blkid esp.img root.img` prints
    LABEL, UUID, BLOCK_SIZE and TYPE. A FAT32 image under about 33 MiB is not
    FAT32 any more, so the ESP image is 40 MiB. /home/ada is an 8 MiB tmpfs; a
    sparse image costs only what mkfs writes (648 KiB and 164 KiB)
  · `mkswap` on an image works too, but warns about mode 0644
  · NOT possible: `mount -o loop` (`failed to set up loop device`), `genfstab`,
    `arch-chroot` and `pacstrap` (arch-install-scripts is not in the box),
    `iwctl`, `ping`, the UEFI variables. `findmnt --verify` on a fstab line
    that holds a UUID fails with "unreachable on boot required source", because
    no such device exists: no card uses it for this round

**What stays unproven, and why:** everything that needs a booted ISO, a block
device, a mount, a network or a bootloader. Those cards are mcq and code with
the reason printed on them. No lesson shows the output of pacstrap, genfstab,
arch-chroot, grub-install, iwctl, ping or mount.

**The box stands in for the disk and for /mnt.** No command here touches a
block device. The new system's root is ~/mnt; on the live ISO it is /mnt. The
timezone link in the fixture is relative (`../usr/share/zoneinfo/...`): inside
a real chroot an absolute `/usr/share/zoneinfo/...` resolves into the new
system, and in the box it would resolve into the box's own /usr.

Every out answer, code test and mcq proof is run in the box twice by
build/drill_linux.py; a pass means the card shows exactly what the box printed.
"""
from __future__ import annotations

BLANK = "truncate -s 64M disk.img\nchown ada:ada disk.img\n"
DISK = BLANK + (
    "sfdisk -q disk.img <<'EOF'\nlabel: gpt\nlabel-id: 01234567-89AB-CDEF-0123-456789ABCDEF\n"
    "start=2048, size=32768, type=U, uuid=11111111-1111-1111-1111-111111111111\n"
    "type=L, uuid=22222222-2222-2222-2222-222222222222\nEOF\n")
IMAGES = (
    "truncate -s 40M esp.img\ntruncate -s 12M root.img\n"
    "mkfs.fat -F32 -i 1A2B3C4D -n BOOT esp.img >/dev/null 2>&1\n"
    "mkfs.ext4 -F -q -L arch -U 33333333-3333-3333-3333-333333333333 root.img\n"
    "chown ada:ada esp.img root.img\n")
ROOT = (
    "mkdir -p mnt/etc mnt/usr/share/zoneinfo/Asia\ntouch mnt/usr/share/zoneinfo/Asia/Kolkata\n"
    "printf '%s\\n' '#en_GB.UTF-8 UTF-8' '#en_US.UTF-8 UTF-8' '#en_US ISO-8859-1' > mnt/etc/locale.gen\n"
    "chown -R ada:ada mnt\n")

FIXTURES = {"blank": BLANK, "disk": DISK, "images": IMAGES, "root": ROOT}

TABLE = ("The file <code>disk.img</code> is a 64 MiB image that stands in for a disk; nothing here touches a real "
         "one. ")
NEWROOT = ("The folder <code>~/mnt</code> stands in for the new system's root (on the live ISO it is "
           "<code>/mnt</code>). ")

ROUND = dict(id="r18", title="Installing Arch",
             src="Guide: Installing Arch from scratch; cheatsheet: INSTALL (LIVE ISO)", mins="20 + 10", items=[
    # ---- out ----------------------------------------------------------------
    dict(id="r18.uefi-test", t="out",
         q="On the live ISO, the file <code>/sys/firmware/efi/fw_platform_size</code> exists only when the machine "
           "booted in UEFI mode, and the directory <code>/sys/firmware/efi</code> goes with it. The box has no "
           "firmware and no <code>/sys</code>. As ada, what does this print?",
         code="if [ -d /sys/firmware/efi ]; then echo uefi; else echo bios; fi",
         a="bios"),
    dict(id="r18.read-table", t="out", fx="disk",
         q=TABLE + "It already holds a GPT with two partitions. As ada, what do the last three lines of "
           "<code>sfdisk -l</code> print?",
         code="sfdisk -l disk.img | tail -n 3",
         a="Device     Start    End Sectors Size Type\n"
           "disk.img1   2048  34815   32768  16M EFI System\n"
           "disk.img2  34816 129023   94208  46M Linux filesystem"),
    dict(id="r18.uuid-fstab", t="out", fx="images",
         q="<code>root.img</code> holds an ext4 filesystem whose UUID is fixed. <code>blkid -s UUID -o value</code> "
           "prints only the UUID. As ada, what does this print?",
         code="printf '%s / ext4 rw,relatime 0 1\\n' \"UUID=$(blkid -s UUID -o value root.img)\"",
         a="UUID=33333333-3333-3333-3333-333333333333 / ext4 rw,relatime 0 1"),
    dict(id="r18.fstab-twice", t="out",
         q="<code>genfstab -U /mnt >> /mnt/etc/fstab</code> appends. A second run adds every line again. "
           "As ada, with one line standing in for the output, what does this print? "
           "(<code>uniq -c</code> counts adjacent equal lines.)",
         code="line='UUID=33333333-3333-3333-3333-333333333333 / ext4 rw 0 1'\n"
              "echo \"$line\" >> fstab\necho \"$line\" >> fstab\nuniq -c fstab",
         a="      2 UUID=33333333-3333-3333-3333-333333333333 / ext4 rw 0 1"),
    dict(id="r18.tz-link", t="out", fx="root",
         q=NEWROOT + "As ada, what does this print? (<code>-s</code> makes a symbolic link, <code>-f</code> "
           "replaces one that exists, and <code>readlink</code> prints where a link points.)",
         code="ln -sf ../usr/share/zoneinfo/Asia/Kolkata mnt/etc/localtime\nreadlink mnt/etc/localtime",
         a="../usr/share/zoneinfo/Asia/Kolkata"),
    dict(id="r18.locale-line", t="out", fx="root",
         q=NEWROOT + "Its <code>etc/locale.gen</code> has three lines, each starting with <code>#</code>. As ada, "
           "what does this print? (<code>grep -v</code> drops the lines that match.)",
         code="sed -i 's/^#\\(en_US.UTF-8 UTF-8\\)/\\1/' mnt/etc/locale.gen\ngrep -v '^#' mnt/etc/locale.gen",
         a="en_US.UTF-8 UTF-8"),

    # ---- mcq ----------------------------------------------------------------
    dict(id="r18.type-letter", t="mcq",
         q="In an <code>sfdisk</code> script, which <code>type=</code> makes a partition of type EFI System?",
         opts=["<code>type=U</code>", "<code>type=L</code>", "<code>type=S</code>", "<code>type=ef</code>"], a=0,
         proof=dict(kind="prints", fx="blank",
                    code="printf 'label: gpt\\ntype=U, size=16M\\ntype=L\\n' | sfdisk -q disk.img\n"
                         "sfdisk -l disk.img | tail -n 2",
                    text="EFI System")),
    dict(id="r18.mount-order", t="mcq",
         q="On the live ISO you have formatted <code>/dev/sdX1</code> (the ESP) and <code>/dev/sdX2</code> (root). "
           "Which order is right?",
         opts=["Mount root on <code>/mnt</code> first, then the ESP on <code>/mnt/boot</code>",
               "Mount the ESP on <code>/mnt/boot</code> first: a mount point has to exist before root is mounted",
               "Either order: a mount hides nothing underneath it",
               "Mount root on <code>/boot</code> and the ESP on <code>/mnt</code>"], a=0,
         unproven="mount needs a real block device and the box has none; the loop-device mount the image would "
                  "need fails there"),
    dict(id="r18.chroot-why", t="mcq",
         q="Inside <code>arch-chroot /mnt</code> you run <code>passwd</code>. Whose password changes?",
         opts=["Root's, in the new system on the disk",
               "Root's, on the live ISO, which the next reboot throws away",
               "Nobody's: <code>passwd</code> needs a user name",
               "The password of the first partition's owner"], a=0,
         unproven="arch-chroot is in arch-install-scripts, which the box does not have, and it needs a mounted "
                  "disk"),
    dict(id="r18.pacstrap-k", t="mcq",
         q="You run <code>pacstrap -K /mnt base linux linux-firmware nano</code> on the live ISO. What does "
           "<code>-K</code> do, and why does <code>nano</code> appear in the list?",
         opts=["It starts a fresh pacman keyring in the new system; <code>base</code> holds no text editor",
               "It keeps the live ISO's packages; <code>nano</code> is a kernel module",
               "It makes the install offline; <code>nano</code> is the bootloader",
               "It formats <code>/mnt</code>; <code>nano</code> is the network tool"], a=0,
         unproven="pacstrap downloads packages, and the box has no network and no arch-install-scripts"),
    dict(id="r18.esp-before-grub", t="mcq",
         q="Inside the chroot, <code>grub-install --target=x86_64-efi --efi-directory=/boot</code> reports no "
           "error but the machine does not start from the disk. What was left out earlier?",
         opts=["The ESP was never mounted on <code>/mnt/boot</code>, so the files went to root's own "
               "<code>/boot</code> folder, not the FAT32 partition the firmware reads",
               "The root partition was formatted as ext4",
               "The hostname was not set",
               "<code>genfstab</code> ran once"], a=0,
         unproven="grub-install writes to a real ESP and the firmware's boot entries; the box has neither"),

    # ---- code ---------------------------------------------------------------
    dict(id="r18.make-gpt", t="code", fx="blank",
         q=TABLE + "As ada, in one command, write a GPT with an EFI System partition of 16 MiB and a Linux "
           "filesystem partition that takes the rest. Give <code>sfdisk</code> the table on its input and "
           "<code>-q</code> to keep it quiet.",
         a="printf 'label: gpt\\nsize=16M, type=U\\ntype=L\\n' | sfdisk -q disk.img",
         test="{a}\nsfdisk -l disk.img | tail -n 2",
         expect="disk.img1   2048  34815   32768  16M EFI System\ndisk.img2  34816 129023   94208  46M Linux filesystem"),
    dict(id="r18.hostname", t="code", fx="root",
         q=NEWROOT + "As ada, write the host name <code>drillbox</code> into the new system's "
           "<code>etc/hostname</code>, so that the file holds that one line.",
         a="echo drillbox > mnt/etc/hostname",
         test="{a}\ncat mnt/etc/hostname", expect="drillbox"),
    dict(id="r18.install-bootloader", t="code",
         q="Inside the chroot, install GRUB for UEFI with the bootloader id <code>GRUB</code>, and the ESP "
           "mounted at <code>/boot</code>. (One command; the config file comes after.)",
         a="grub-install --target=x86_64-efi --efi-directory=/boot --bootloader-id=GRUB",
         test="{a}", expect="Installation finished. No error reported.",
         unproven="grub-install writes to a real ESP and registers a boot entry with the firmware; the box has "
                  "no disk and no UEFI"),
])
