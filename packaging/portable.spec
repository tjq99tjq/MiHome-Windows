# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
import PySide6
from PyInstaller.utils.hooks import collect_data_files
from PyInstaller.utils.hooks import collect_submodules

root = Path(SPECPATH).parent
datas = [(str(root / 'app/ui/*.png'), 'app/ui'), (str(root / 'app/siui/LICENSE'), 'app/siui'), (str(Path(PySide6.__file__).parent / 'translations/qtbase_zh_CN.qm'), 'PySide6/translations')]
hiddenimports = ['qrcode.image.pil']
datas += collect_data_files('qtawesome')
hiddenimports += collect_submodules('app.siui')


a = Analysis(
    [str(root / 'run.py')],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'tests', 'tools'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='MiHome-Windows',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version=str(root / 'packaging/version.txt'),
    icon=[str(root / 'app/ui/icon.ico')],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='MiHome-Windows',
)
