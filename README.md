# Luna-GRUB-EDITOR

Design your Linux startup menu in a browser. The editor exports a theme for graphical GRUB 2 with your wallpaper, fonts, icons and colors. It runs offline.

**[Download Luna GRUB Editor](https://github.com/syedfuraat-dev/Luna-GRUB-EDITOR/raw/refs/heads/main/Luna-Studio.html)** · [Setup and recovery](src/guide.txt) · [Test results](docs/testing.md)

![Luna in GRUB 2.12 under UEFI with the default wallpaper and two tiles](docs/preview.png)

## Try it without changing your computer

1. Download **Luna-Studio.html** using the link above. Open the saved file in a recent desktop browser. If you see source code on GitHub, use **Download raw file**.
2. Choose a layout. Change the heading, name, font or background. Adjust colors, opacity, corners, logo size, hints and countdown style.
3. Select your installed systems. Click an item in the preview to edit it. Use the arrows to test the design.
4. Click **Download my theme**. Previewing and downloading do not change your boot settings.

## Six layouts

These are screenshots of GRUB itself in QEMU. The demo uses a custom serif font and a PNG for a sample system named Nova.

| Tiles | List |
| --- | --- |
| ![Square shortcuts](docs/tiles.jpg) | ![Scrollable GRUB menu](docs/list.jpg) |
| **Tabs** | **Circles** |
| ![Horizontal tabs](docs/tabs.jpg) | ![Round icons](docs/circles.jpg) |
| **Cards** | **Focus** |
| ![Wide cards](docs/cards.jpg) | ![One selected system](docs/focus.jpg) |

**Choose List if you’re unsure.** It shows the actual GRUB menu, including recovery and extra entries. The other layouts draw up to eight systems and highlight a matching icon using GRUB classes. They show the selected GRUB title separately. Long titles can be clipped.

At startup use **↑ / ↓** and **Enter**. Clicks and left/right navigation are preview conveniences. The visual layout does not change boot order, the default operating system or the available entries.

## Add your own system or logo

Select **Add a custom system**, enter a label, then choose **Use a custom PNG**. Set the GRUB class to the name used by your existing boot entry. For example, an entry marked `--class Nova` needs `Nova`, with the same capitalization. You can also choose **Find classes in a file** and open a readable copy of your own `grub.cfg`. It stays local. Class detection handles common quoted menu entries and may miss dynamically generated ones.

Adding artwork does not create a boot entry. Several entries may share a class. A missing match can leave the artwork unselected even when GRUB has a valid boot choice. Check the actual title before pressing Enter.

Local TTF, OTF, WOFF and WOFF2 fonts are rendered into the artwork. GRUB uses the bundled PF2 font for live titles and countdown text. The editor converts the wallpaper and logos to PNG for GRUB. Use images and fonts you may distribute if sharing a theme.

## Installation on Linux

**Experimental.** Only install from a copy you trust. Use the Linux system that manages your startup menu. Verify the GRUB graphics resolution, keep recovery media available and have any disk recovery keys ready. Desktop resolution may differ from boot resolution.

| Setup | When to use it |
| --- | --- |
| Automatic | One conventional generated menu in `/boot/grub` or `/boot/grub2`, matching GRUB tools, Python 3, sudo and a working `/etc/default/grub.d` directory. The editor provides setup and undo commands for your downloaded ZIP. |
| Portable | Under **Download options**, turn off **Include setup & undo**. Extract the ZIP. Keep the entire `luna` folder together. Use your distribution’s theme support to select `luna/theme.txt`. |
| Other boot managers | Luna requires graphical GRUB 2. It does not run in systemd-boot, rEFInd or Windows Boot Manager. |

Start with the portable option for BLS-based Fedora, immutable systems, declarative configurations or a nonstandard layout. Automatic setup refuses several unsupported layouts, including detected BLS menus. Never replace a forwarding file on the EFI partition. See the [ArchWiki](https://wiki.archlinux.org/title/GRUB/Tips_and_tricks#Theme), [Fedora GRUB guidance](https://fedoraproject.org/wiki/GRUB_2) and [GNU GRUB manual](https://www.gnu.org/software/grub/manual/grub/grub.html).

Automatic setup requests a visible 10-second menu, stages a candidate configuration, checks its syntax, compares entry headers and common boot commands and checks the theme reference. It keeps a backup and restores the previous settings on handled validation failures. A successful check cannot guarantee firmware, graphics, Secure Boot or disk compatibility. Keep the ZIP for undo. See [START-HERE](src/guide.txt) for recovery.

## Development

Run `python3 build.py` to rebuild the standalone editor. No package manager or network connection is needed for this step. Edit [the interface and generator](src/index.html), [the installer](src/setup.py) or [the embedded assets](src/assets.json). See [tests and limitations](docs/testing.md) and [third-party notices](src/CREDITS.txt).

## Preset sources

Choose a preset in Luna Studio to switch the wallpaper, colors and layout while keeping your greeting and systems. Select Luna to restore the night sky and tiles.

| Presets | Source and copyright | License |
| --- | --- | --- |
| Latte, Frappé, Macchiato, Mocha | [Catppuccin for GRUB](https://github.com/catppuccin/grub) · © 2021 Catppuccin | MIT |
| Dracula | [Dracula for GRUB](https://github.com/dracula/grub) · © 2020 Dracula Theme | MIT |

These adaptations use upstream logos and colors with Luna’s layouts and fonts. [Source revisions and full license text](src/PRESET-LICENSES.txt) are included in the offline editor and every exported theme’s CREDITS.txt.
