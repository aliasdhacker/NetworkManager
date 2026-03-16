# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for NetManager — single-directory portable build.

Build:  pyinstaller netmanager.spec
Output: dist/NetManager/  (self-contained, portable folder)
"""

import os

block_cipher = None
ROOT = os.path.abspath('.')

a = Analysis(
    ['run_server.py'],
    pathex=[ROOT],
    binaries=[],
    datas=[
        # Templates, static assets, and DB schema are read at runtime
        ('templates', 'templates'),
        ('static', 'static'),
        ('db/schema.sql', 'db'),
    ],
    hiddenimports=[
        'waitress',
        'routes.dashboard',
        'routes.subnets',
        'routes.devices',
        'routes.scanner',
        'routes.integration',
        'services.subnet_manager',
        'services.ip_registry',
        'services.network_scanner',
        'services.dhcp_parser',
        'services.dns_parser',
        'services.import_export',
        'services.pdf_report',
        'services.discovery',
        'zeroconf',
        'aiofiles',
        'aiofiles.os',
        'aiofiles.ospath',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Strip out things we don't need to keep the build lean
        'pytest', 'pytest_cov', '_pytest',
        'tkinter',
        'numpy', 'pandas', 'PIL',
        'matplotlib', 'scipy',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='NetManager',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,          # Keep console so user sees the "Serving on ..." message
    icon=None,             # Add an .ico here if you want a custom icon
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='NetManager',
)
