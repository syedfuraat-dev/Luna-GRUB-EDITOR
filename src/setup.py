"""Luna installer for Linux systems with a standard GRUB 2 layout. Run the ZIP with python3."""
import fcntl
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

def detect(root=Path("/")):
    layouts = [(root/"boot"/name, prefix) for name,prefix in
               (("grub", "grub"), ("grub2", "grub2"))
               if (root/"boot"/name/"grub.cfg").is_file()]
    require(len(layouts) == 1, "Cannot identify a single GRUB configuration. See START-HERE.txt.")
    boot, prefix = layouts[0]
    require(not boot.is_symlink() and not (boot/"grub.cfg").is_symlink()
            and not (root/"boot").is_symlink(), "Linked boot layout. Use manual setup.")
    require(not (root/"run/ostree-booted").exists() and not (root/"etc/NIXOS").exists(),
            "Use your system's native boot configuration tools.")
    tools = [shutil.which(prefix+suffix) for suffix in ("-mkconfig","-script-check")]
    require(all(tools), "GRUB tools missing. Use the portable luna folder.")
    return boot, *tools



DEFAULT = Path("/etc/default/grub.d/99-luna.cfg")
MARK = "# Luna theme (managed by Luna Setup)\n"
PATH = "/usr/sbin:/usr/bin:/sbin:/bin"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inspect_pack(archive):
    need = {"theme.txt", "sky.png", "board.png", "entry.pf2", "CREDITS.txt"}
    assets = {}
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            if not info.filename.startswith("luna/"):
                continue
            name = info.filename[5:]
            require(name not in assets and (name in need or name == "focus_c.png" or
                    re.fullmatch(r"icons/[A-Za-z0-9_][A-Za-z0-9_-]{0,39}\.png", name)),
                    "Unexpected theme file.")
            require(info.file_size < 16_000_000 and len(assets) < 55
                    and sum(map(len, assets.values())) + info.file_size <= 40_000_000,
                    "Theme file is too large.")
            assets[name] = z.read(info)
            if name.endswith(".png"):
                require(assets[name].startswith(b"\x89PNG\r\n\x1a\n"), "Invalid PNG.")
        require(need.issubset(assets) and len(assets) > len(need), "Incomplete theme.")
        require(assets["entry.pf2"].startswith(b"FILE"), "Missing GRUB font.")
        for name, data in assets.items():
            if name.endswith(".png"):
                width = int.from_bytes(data[16:20], "big")
                height = int.from_bytes(data[20:24], "big")
                require(data[12:16] == b"IHDR" and 0 < width <= 1920 and 0 < height <= 1080
                        and data[24:26] in (b"\x08\x06", b"\x08\x02") and data[28:29] == b"\0",
                        "Unsupported image format or size.")
        if b"focus_*.png" in assets["theme.txt"]:
            require("focus_c.png" in assets, "List highlight missing.")
    return assets


def entries(raw):
    # Compare complete entry headers, including custom entries and submenus.
    return re.findall(rb"^[ \t]*(?:menuentry|submenu)[ \t]+[^\n]+", raw, re.M)


def boot_commands(raw):
    # Refuse changes to common kernel, initramfs and chainloading commands.
    return re.findall(rb"^[ \t]*(?:linux(?:16|efi)?|initrd(?:16|efi)?|chainloader|multiboot2?|configfile)[ \t]+[^\n]+", raw, re.M)


def write_new(path, data, mode=0o644):
    with path.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(mode)


def apply(assets, remove=False):
    BOOT, generator, checker = detect()
    CONFIG = BOOT / "grub.cfg"
    require(CONFIG.is_file() and not CONFIG.is_symlink() and DEFAULT.parent.is_dir() and not DEFAULT.parent.is_symlink(),
            "This computer does not use the supported GRUB layout.")
    require(not DEFAULT.is_symlink(), "The existing theme setting is a link. Stopping.")
    previous = DEFAULT.read_bytes() if DEFAULT.exists() else None
    old = None
    if previous is not None:
        match = re.fullmatch(re.escape(MARK) + 'GRUB_THEME="(' + re.escape(str(BOOT)) + r'/luna-[a-z0-9_]+/theme\.txt)"\nGRUB_TIMEOUT_STYLE=menu\nGRUB_TIMEOUT=10\n', previous.decode())
        require(match, "There is another setting named 99-luna.cfg. Stopping.")
        old = Path(match[1]).parent
    if remove and old is None:
        print("Luna is already off.")
        return
    original = CONFIG.read_bytes()
    require(entries(original) and b"blscfg" not in original and re.search(rb"grub2?-mkconfig", original),
            "Dynamic or unsupported boot menu. Use the portable luna folder instead.")
    require(shutil.disk_usage(BOOT).free > sum(map(len, assets.values())) + 16_000_000,
            "There is not enough free space in /boot.")
    theme = None
    changed = False
    committed = False
    with tempfile.TemporaryDirectory(dir=BOOT, prefix=".luna-stage-") as work, \
         tempfile.TemporaryDirectory(dir=DEFAULT.parent, prefix=".luna-stage-") as tmp:
        cfg = Path(work) / "grub.cfg"
        switch = Path(tmp) / "switch"
        try:
            if remove:
                DEFAULT.unlink()
            else:
                theme = Path(tempfile.mkdtemp(dir=BOOT, prefix="luna-"))
                theme.chmod(0o755)
                (theme / "icons").mkdir(mode=0o755)
                for name, data in assets.items():
                    write_new(theme / name, data)
                body = MARK + f'GRUB_THEME="{theme}/theme.txt"\nGRUB_TIMEOUT_STYLE=menu\nGRUB_TIMEOUT=10\n'
                write_new(switch, body.encode())
                os.replace(switch, DEFAULT)
            changed = True
            subprocess.run([generator, "-o", str(cfg)], check=True)
            subprocess.run([checker, str(cfg)], check=True)
            fresh = cfg.read_bytes()
            require(entries(original) == entries(fresh) and b"blscfg" not in fresh
                    and boot_commands(original) == boot_commands(fresh),
                    "The boot choices or their order would change. Restoring the previous settings.")
            if theme:
                require(any((theme.name+"/theme.txt").encode() in line and b"theme=" in line
                            for line in fresh.splitlines() if not line.lstrip().startswith(b"#"))
                        and b"gfxterm" in fresh and b"gfxmenu" in fresh
                        and (theme.name+"/entry.pf2").encode() in fresh,
                        "GRUB did not enable the graphical theme.")
            else:
                require(old.name.encode() not in fresh, "The previous theme is still referenced.")
            require(CONFIG.read_bytes() == original, "Another program updated GRUB. Try again later.")
            backup = BOOT / "grub.cfg.before-luna"
            if not remove and old is None:
                copy = Path(work) / "backup"
                write_new(copy, original, 0o600)
                if backup.exists() or backup.is_symlink():
                    backup = BOOT / ("grub.cfg.before-" + theme.name)
                require(not backup.exists() and not backup.is_symlink(), "Backup name already in use.")
                os.replace(copy, backup)
            cfg.chmod(CONFIG.stat().st_mode & 0o777)
            os.replace(cfg, CONFIG)
            committed = True
        finally:
            if not committed:
                if changed:
                    if previous is None:
                        DEFAULT.unlink(missing_ok=True)
                    else:
                        restore = Path(tmp) / "restore"
                        write_new(restore, previous)
                        os.replace(restore, DEFAULT)
                if theme:
                    shutil.rmtree(theme, ignore_errors=True)
    print("Your old GRUB settings are active again." if remove else
          "Luna is on. Restart when ready. Keep this ZIP to undo.")
    print(f"Previous theme files and the pre-Luna backup are kept in {BOOT}.")


def main():
    archive = Path(sys.argv[0]).resolve()
    require(sys.argv[1:] in ([], ["--remove"], ["--check"]), "Use --check or --remove.")
    assets = inspect_pack(archive)
    if "--check" in sys.argv:
        print("Luna theme files checked. No changes made.")
        return
    require(sys.platform.startswith("linux"), "Automatic setup requires Linux.")
    os.environ["PATH"] = PATH
    remove = "--remove" in sys.argv
    if os.geteuid() != 0:
        print("Turn off Luna and restore your earlier menu?" if remove else
              "Use Luna for the boot menu? It will appear for 10 seconds at startup.")
        if input("Type yes to continue: ").strip().lower() != "yes":
            print("No changes made.")
            return
        require(Path("/usr/bin/sudo").is_file() and Path("/usr/bin/python3").is_file(),
                "Automatic setup requires sudo and system Python 3.")
        os.execv("/usr/bin/sudo", ["sudo", "--", "/usr/bin/python3", "-I", str(archive), *sys.argv[1:]])
    with open("/run/luna-grub.lock","a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        apply(assets, remove)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError, zipfile.BadZipFile,
            KeyboardInterrupt, EOFError) as error:
        sys.exit(f"Luna stopped. {error}")
