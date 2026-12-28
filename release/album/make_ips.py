#!/usr/bin/env python3
# SPDX-License-Identifier: ISC
"""Writes the exefs patch that lets the real Album run after hbmenu did.

    make_ips.py OUTPUT_FOLDER

A homebrew program that runs in the Album's place has to send AM
IAppletCommonFunctions 2020 to get its picture shown. As far as AM's code shows,
that puts the Album's program ID on a list that lasts until the next reboot, and
an applet on that list gets no layer group. The real Album draws into its layer
group, so its picture then never appears and the screen stays grey.

The Album's framework also has a path without a layer group: it then sends 2020
itself and draws into an ordinary VI2 layer. This patch makes the Album always
take that path, and fixes what the Album expects of the other one.

The patch holds only the replaced instructions. It is made for one build of the
Album (BUILD_ID). LayeredFS does not apply it to another build, for which the
addresses have to be found again.
"""
import pathlib
import struct
import sys

BUILD_ID = "bc25fab723b826fec7d751d611dd94df507a1f8c"
NSO_HEADER_SIZE = 0x100

# Address in the program: the instructions from there on.
PATCHES = {
    # strb wzr, [x8, #0xcf8]: the framework's setting "use a layer group" = no.
    0x99FB44: [0x3933E11F],
    # mov w10, #0x80000: the control memory of a frame's command buffer. The
    # default is 0x4000; the path with a layer group has 0x64000.
    0x9A0BA8: [0x52A0010A],
    # mov w8, #0x80000: its command memory. The default is 0x10000, too little
    # to show a photo; the path with a layer group has 0x80000.
    0x9A0C3C: [0x52A00108],
    # Each part of the screen draws into the framework's framebuffer, not into
    # a buffer of the layer group:
    #   mov x0, x8; bl 0x50b6a0; mov x8, x0; add x0, sp, #8; b 0xa34770
    0xA34754: None,
    # b 0xa608d4: do not register with the layer group manager, which does not
    # exist here,
    0xA608B8: [0x14000007],
    # mov w8, #0: and remember that there is nothing to unregister.
    0xA608D4: [0x52800008],
}


def branch(source: int, target: int, link: bool = False) -> int:
    return (0x94000000 if link else 0x14000000) | ((target - source) >> 2 & 0x3FFFFFF)


PATCHES[0xA34754] = [
    0xAA0803E0,
    branch(0xA34758, 0x50B6A0, link=True),
    0xAA0003E8,
    0x910023E0,
    branch(0xA34764, 0xA34770),
]


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ips = b"PATCH"
    for address, words in sorted(PATCHES.items()):
        data = struct.pack(f"<{len(words)}I", *words)
        ips += (address + NSO_HEADER_SIZE).to_bytes(3, "big")
        ips += len(data).to_bytes(2, "big") + data
    folder = pathlib.Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{BUILD_ID}.ips").write_bytes(ips + b"EOF")


if __name__ == "__main__":
    main()
