# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['run_desktop.py'],
    pathex=[],
    binaries=[],
    datas=[('app.py', '.'), ('utils.py', '.'), ('/opt/anaconda3/lib/python3.13/site-packages/streamlit/static', 'streamlit/static'), ('/opt/anaconda3/lib/python3.13/site-packages/streamlit/runtime', 'streamlit/runtime'), ('/opt/anaconda3/lib/python3.13/site-packages/streamlit-1.45.1.dist-info', 'streamlit-1.45.1.dist-info')],
    hiddenimports=['streamlit', 'pandas', 'openpyxl', 'xlsxwriter'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='ExcelDeduplicator',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
