# Testing Luna-GRUB-EDITOR

## GRUB menu checks

The screenshots come from GNU GRUB 2.12 in QEMU with a disposable menu. Test entries used simple commands and a recovery submenu. No installed operating systems or physical disks were attached.

| Firmware | Resolution | Layout |
| --- | --- | --- |
| OVMF UEFI | 1280 × 720 | Default tiles, native list |
| SeaBIOS | 1280 × 720 | Custom tiles, cards, circles, focus |
| SeaBIOS | 800 × 600 | Tabs, eight tiles |

Checks covered loading the exported images and font, highlighting a custom class, navigating a classless entry, opening a recovery submenu and scrolling the native list. The browser preview approximates boot graphics. Firmware may choose another resolution. The sample menu does not test kernel loading, operating system discovery, encryption unlock, or Secure Boot.

## Reproduce without installing

From the repository root, run

```sh
python3 build.py
python3 -m unittest discover -s tests
```

The installer tests use temporary directories and simulated configuration tools. They cover both configuration paths, repeated setup, undo, unexpected menu changes, generator output without theming, syntax failure, ambiguous layouts, BLS, unrelated settings and invalid archive paths.

For browser tests, install Playwright and its Chromium browser in a development environment. Then run

```sh
python3 tests/export.py test-output
```

Optional environment variables are CHROMIUM for a local executable, TEST_FONT for a local font and TEST_ICON for a PNG. The test opens the editor offline, exports each layout and checks the ZIP files without installing them. Only run checks on trusted ZIPs. Python executes their bundled setup code even in check mode.

For a VM test, put the extracted luna directory under /boot/grub on a disposable GRUB test disk. Load the font and theme from a test configuration like this one.

```grub
insmod all_video
insmod gfxterm
insmod gfxmenu
insmod png
loadfont /boot/grub/luna/entry.pf2
set gfxmode=1280x720,auto
terminal_output gfxterm
set theme=/boot/grub/luna/theme.txt
export theme
set timeout=10
menuentry 'Ubuntu' --class ubuntu { echo Ubuntu; }
menuentry 'Windows Boot Manager' --class windows { echo Windows; }
menuentry 'Nova custom OS' --class Nova { echo Nova; }
menuentry 'Fedora Linux' --class fedora { echo Fedora; }
submenu 'Advanced options' {
  menuentry 'Ubuntu (recovery)' --class ubuntu { echo Recovery; }
}
menuentry 'Unknown' { echo Unknown; }
menuentry 'Last entry' --class ubuntu { echo Last; }
```

Use this configuration only in an isolated test VM. It contains no real boot commands. Select each entry with Up and Down. Confirm the actual entry title stays readable, including when no logo matches. Use Enter on the submenu and Esc to return.
