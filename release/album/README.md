# hbmenu from the Album

Opening the Album from the HOME Menu opens hbmenu. Holding R while opening it
opens the real Album. Both can be opened again and again without a reboot.

`[hbloader] album` in `sdmc:/kaihen/config/kaihen.ini` turns it off (`0`), and
`override_key` changes the button (see `hen/README.md`).

## How it works

- **LayeredFS** serves nx-hbloader as the Album's `rtld`
  (`layeredfs/codefs_mount.cpp`). While the override button is held, HEN turns
  that off in LayeredFS's table, so that the Album gets its own code only
  (`GameArm::updateAlbumView`).
- **HEN** leaves a session on its SM proxy for the new process, because the
  Album's policy does not allow `ldr:ro` (`HenServer::serveAlbum`).
- **nx-hbloader** runs programs as a library applet there and ends through AM
  (`release/patches/hbloader-library-applet.patch`).
- **libounce** needs changes to show a library applet's picture: branch
  [`applet-graphics`](https://github.com/Pyro1992/libounce/tree/applet-graphics).
  hbmenu and every program started from it in the Album must be linked with it.
  nx-hbloader refuses older programs there, because one that ends with an error
  takes the HOME Menu down. Started from a game, they run as before.
- **The Album** itself gets an exefs patch, written by `make_ips.py`. Without
  it, the real Album stays grey once a homebrew program ran in its place, until
  the next reboot. The script explains why.

## Files on the SD card

| File | From |
| --- | --- |
| `hbmenu.nro` | hbmenu, linked with the libounce above |
| `kaihen/bin/hen/main` | `hen/build/main` |
| `kaihen/bin/game/main` | nx-hbloader with `release/patches/` |
| `kaihen/exefs_patches/album-hbmenu/<build id>.ips` | `make_ips.py` |

`release/Makefile` and `make sdout` put the last three into their output. The
hbmenu needs a devkit with the changed libounce; the one in kaiHEN's releases is
refused in the Album.

## Limits

- The exefs patch fits one build of the Album only
  (`bc25fab723b826fec7d751d611dd94df507a1f8c`). After a system update with
  another Album, its addresses have to be found again. Until then the Album
  stays grey after hbmenu ran.
- That AM keeps a list of programs without a layer group is read from its code.
  The patch that follows from it works on the console.

Created with help from AI (Claude) to speed up development.
