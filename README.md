# Luna

A full-screen GRUB 2 theme with square operating system tiles and an offline visual editor for Ubuntu.

![GRUB running Luna with four example tiles in a virtual machine](docs/preview.png)

## Try it without changing your computer

1. Download the project with **Code → Download ZIP** and extract it.
2. Open **Luna-Studio.html** in your browser.
3. Enter a greeting, pick a wallpaper and select up to eight systems already on your PC. Try the arrows in the preview.
4. Choose **Download my theme** to generate a separate, personal ZIP. Your picture stays on your device.

## Installation and undo

Experimental. Tested in a GRUB virtual machine. Physical hardware remains untested. Setup targets standard Ubuntu GRUB 2 installations with a graphical boot menu of at least 800 × 600. Have recovery media and any Windows device encryption recovery key available first.

Follow the editor’s instructions using the personal ZIP. Keep that ZIP for the undo command shown in the editor. Only run packages you trust. The installer uses administrator privileges, creates a GRUB settings file, backs up the initial configuration and checks a regenerated menu before replacing it. See [the setup guide](src/guide.txt) for recovery instructions. FILE_NAME stands for the personal ZIP filename.

At startup use **↑ / ↓** and **Enter**. The default starts after ten seconds unless you interrupt the countdown. Tiles match GRUB entry classes. Some entries share a tile or show only their title. Check the selected title before starting. Long titles may be clipped. Luna does not install operating systems or change their boot order.

## Development

Run `python3 build.py` to rebuild the standalone editor. Edit the interface and theme generator in [src/index.html](src/index.html) and the Ubuntu installer in [src/setup.py](src/setup.py). Run `python3 -I ~/Downloads/FILE_NAME --check` with a generated ZIP to validate its structure without installing.

[Artwork, icon and font credits](src/CREDITS.txt)
