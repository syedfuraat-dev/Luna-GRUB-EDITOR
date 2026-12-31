"""Run from the project root with Playwright and Chromium installed."""
from pathlib import Path
import os, zipfile, subprocess, sys
from playwright.sync_api import sync_playwright

out = Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    p = browser.new_page(offline=True,viewport={'width':1440,'height':1000})
    errors=[]
    p.on("pageerror",lambda e:errors.append(str(e)))
    p.set_default_timeout(60000)
    p.goto(Path("Luna-Studio.html").resolve().as_uri())
    p.locator('#choices button').first.wait_for()
    p.evaluate('base.decode()')
    def export(key):
        with p.expect_download() as d:p.click('#download')
        target=out/(key+'.zip')
        d.value.save_as(target)
        assert d.value.suggested_filename in p.locator('#install').inner_text()
        p.click('#close')
        subprocess.run([sys.executable,'-I',str(target),'--check'],check=True)
        with zipfile.ZipFile(target) as z:
            assert not z.testzip()
            credits=z.read('luna/CREDITS.txt')
            assert Path('src/PRESET-LICENSES.txt').read_bytes() in credits
            assert b'Copyright (c) 2021 Catppuccin' in credits and b'Copyright (c) 2020 Dracula Theme' in credits
            assert 'luna/theme.txt' in z.namelist()
            if key!='default' and not key.startswith('preset'):assert 'luna/icons/Nova.png' in z.namelist()
            z.extractall(out/key)
        print(key,errors,flush=True)
    p.click('#showLicenses')
    assert 'github.com/dracula/grub' in p.locator('#licenseText').inner_text()
    p.click('#dismiss')
    for idx in range(1,6):
        p.locator('#presets button').nth(idx).click()
        assert p.evaluate("mode==='list' && badges[presets[preset][4]].naturalWidth>0")
        export('preset'+str(idx))
    p.locator('#presets button').first.click()
    export('default')
    p.click('#add')
    p.fill('#caption','Nova')
    p.fill('#classes','../evil')
    assert p.is_disabled('#download')
    p.fill('#classes','windows')
    assert p.is_disabled('#download')
    p.set_input_files('#cfg',dict(name='grub.cfg',mimeType='text/plain',buffer=b"menuentry 'Nova' --class Nova { echo test; }"))
    p.locator('#detected option').nth(1).wait_for(state='attached')
    p.locator('#detected').evaluate("e=>{e.value='Nova';e.dispatchEvent(new Event('change'))}")
    p.set_input_files('#png',str(out/'default/luna/board.png') if not os.getenv('TEST_ICON') else os.environ['TEST_ICON'])
    p.locator('#clearIcon:enabled').wait_for()
    if os.getenv('TEST_FONT'):
        p.set_input_files('#font',os.environ['TEST_FONT'])
        p.locator('#face option').nth(4).wait_for(state='attached')
    p.fill('#name','Alex')
    p.locator('#timer').evaluate("e=>{e.value='bar';e.dispatchEvent(new Event('input'))}")
    p.get_by_text('Fedora',exact=True).click()
    for mode in ['List','Tabs','Cards','Circles','Focus','Tiles']:
        p.get_by_role('button',name=mode,exact=True).click()
        export(mode.lower())
    p.screenshot(path=str(out/'editor.png'), full_page=True)
    for name in ['Arch Linux','Mint','Debian']:p.get_by_text(name,exact=True).click()
    p.click('#more')
    p.get_by_text('Kubuntu',exact=True).click()
    assert p.is_disabled('#add')
    export('eight')
    p.locator('#installer').evaluate('e=>{e.checked=false}')
    with p.expect_download() as d:p.click('#download')
    assert p.locator('#portable').is_visible()
    with zipfile.ZipFile(d.value.path()) as z:
        assert '__main__.py' not in z.namelist()
        assert 'luna/theme.txt' in z.namelist()
        assert b'FILE_NAME' not in z.read('START-HERE.txt')
    assert not errors,errors
    browser.close()
