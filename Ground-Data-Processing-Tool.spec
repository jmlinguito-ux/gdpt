# -*- mode: python ; coding: utf-8 -*-
import os
import sys
from PyInstaller.utils.hooks import collect_all

update_config = os.environ.get('GDPT_UPDATE_CONFIG', 'update_config.json')
dataverse_config = os.environ.get('GDPT_DATAVERSE_CONFIG', '').strip()
datas = [('web', 'web'), (update_config, '.'), ('dataverse_config.example.json', '.')]
if dataverse_config:
    # A release build may inject the shared, non-secret Dataverse connection
    # defaults without committing them to the public repository.
    datas.append((dataverse_config, '.'))
binaries = []
hiddenimports = ['productivity_tool', 'dataverse', 'app_paths', 'updater']
tmp_ret = collect_all('webview')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
IS_MAC = sys.platform == 'darwin'
if not IS_MAC:
    # The Mac build ships as a plain .app in a .dmg; Velopack is Windows-only here.
    tmp_ret = collect_all('velopack')
    datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=1,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Ground-Data-Processing-Tool',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='build/icon.icns' if IS_MAC else 'icon.ico',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='Ground-Data-Processing-Tool',
)

if IS_MAC:
    app = BUNDLE(
        coll,
        name='Ground Data Processing Tool.app',
        icon='build/icon.icns',
        bundle_identifier='com.jmlinguito.gdpt',
        version=os.environ.get('GDPT_VERSION', '1.0.0'),
        info_plist={
            'CFBundleDisplayName': 'Ground Data Processing Tool',
            'CFBundleShortVersionString': os.environ.get('GDPT_VERSION', '1.0.0'),
            'NSHighResolutionCapable': True,
            'LSMinimumSystemVersion': '11.0',
            'NSRequiresAquaSystemAppearance': False,
        },
    )
