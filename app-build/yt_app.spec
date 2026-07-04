# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for YouTube Media Downloader .app
"""

import os

block_cipher = None

# Paths
PROJECT_DIR = os.path.dirname(os.path.abspath(SPEC))

a = Analysis(
    ['yt_app.py'],
    pathex=[PROJECT_DIR],
    binaries=[
        # Bundle ffmpeg and ffprobe
        ('/opt/homebrew/Cellar/ffmpeg/8.1/bin/ffmpeg', 'bin'),
        ('/opt/homebrew/Cellar/ffmpeg/8.1/bin/ffprobe', 'bin'),
    ],
    datas=[
        # Bundle HTML templates
        ('templates', 'templates'),
    ],
    hiddenimports=[
        'flask',
        'jinja2',
        'markupsafe',
        'werkzeug',
        'click',
        'itsdangerous',
        'blinker',
        'yt_dlp',
        'yt_dlp.extractor',
        'yt_dlp.downloader',
        'yt_dlp.postprocessor',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'matplotlib',
        'numpy',
        'PIL',
        'scipy',
        'pandas',
        'pytest',
        'IPython',
    ],
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='YouTube Downloader',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # No terminal window
    target_arch=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='YouTube Downloader',
)

app = BUNDLE(
    coll,
    name='YouTube Downloader.app',
    icon=None,
    bundle_identifier='com.ramitkarmakar.ytdownloader',
    info_plist={
        'CFBundleName': 'YouTube Downloader',
        'CFBundleDisplayName': 'YouTube Downloader',
        'CFBundleShortVersionString': '1.0.0',
        'CFBundleVersion': '1.0.0',
        'NSHighResolutionCapable': True,
        'LSMinimumSystemVersion': '11.0',
        'NSAppleEventsUsageDescription': 'This app needs access to open your browser.',
    },
)
