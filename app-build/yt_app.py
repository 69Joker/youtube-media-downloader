"""
YouTube Media Downloader — Standalone macOS App
Uses yt-dlp Python API directly. Falls back to no-cookies if browser cookies fail.
"""

import sys
import os
import threading
import webbrowser
import time
import logging

import yt_dlp
from flask import Flask, render_template, request, jsonify

# ──────────────────────────────────────────────
# Logging setup
# ──────────────────────────────────────────────
LOG_FILE = os.path.expanduser("~/Downloads/yt_downloader.log")
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
log = logging.getLogger(__name__)

# ──────────────────────────────────────────────
# Path handling for PyInstaller bundle
# ──────────────────────────────────────────────
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
    BUNDLED_BIN = os.path.join(BASE_DIR, 'bin')
    os.environ['PATH'] = BUNDLED_BIN + os.pathsep + os.environ.get('PATH', '')
    log.info(f"Running as bundled app. BASE_DIR={BASE_DIR}")
    log.info(f"PATH={os.environ['PATH']}")
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    log.info(f"Running in dev mode. BASE_DIR={BASE_DIR}")

TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')

app = Flask(__name__, template_folder=TEMPLATE_DIR)

# Download directory
DOWNLOAD_DIR = os.path.expanduser("~/Downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Store download status
download_status = {
    "status": "ready",
    "message": "Ready to download",
    "progress": 0
}


# ──────────────────────────────────────────────
# yt-dlp helpers with cookie fallback
# ──────────────────────────────────────────────
def get_ydl_opts(**extra):
    """Build yt-dlp options. Try with cookies first, fall back without."""
    opts = {
        'quiet': True,
        'no_warnings': True,
    }
    opts.update(extra)
    return opts


def extract_info_with_fallback(url, opts=None):
    """Try extracting info: first with cookies, then without if that fails."""
    if opts is None:
        opts = get_ydl_opts()

    # Attempt 1: with browser cookies
    try:
        opts_with_cookies = {**opts, 'cookiesfrombrowser': ('brave',)}
        log.info(f"Attempt 1: extract_info with brave cookies for {url}")
        with yt_dlp.YoutubeDL(opts_with_cookies) as ydl:
            info = ydl.extract_info(url, download=False)
        log.info(f"Attempt 1 SUCCESS: got {len(info.get('formats', []))} formats")
        return info, True
    except Exception as e:
        log.warning(f"Attempt 1 FAILED (cookies): {e}")

    # Attempt 2: without cookies
    try:
        log.info(f"Attempt 2: extract_info WITHOUT cookies for {url}")
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
        log.info(f"Attempt 2 SUCCESS: got {len(info.get('formats', []))} formats")
        return info, False
    except Exception as e:
        log.error(f"Attempt 2 FAILED (no cookies): {e}")
        raise


def download_with_fallback(url, opts):
    """Try downloading: first with cookies, then without if that fails."""
    # Attempt 1: with browser cookies
    try:
        opts_with_cookies = {**opts, 'cookiesfrombrowser': ('brave',)}
        log.info(f"Download attempt 1: with brave cookies")
        with yt_dlp.YoutubeDL(opts_with_cookies) as ydl:
            ydl.download([url])
        log.info("Download attempt 1 SUCCESS")
        return
    except Exception as e:
        log.warning(f"Download attempt 1 FAILED (cookies): {e}")

    # Attempt 2: without cookies
    log.info(f"Download attempt 2: WITHOUT cookies")
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])
    log.info("Download attempt 2 SUCCESS")


@app.route('/')
def index():
    return render_template('index.html', download_dir=DOWNLOAD_DIR)


@app.route('/update_dir', methods=['POST'])
def update_dir():
    """Update the download directory"""
    global DOWNLOAD_DIR
    data = request.json
    new_dir = data.get('dir', '').strip()

    if not new_dir:
        return jsonify({"error": "Directory path is required"}), 400

    new_dir = os.path.expanduser(new_dir)

    try:
        os.makedirs(new_dir, exist_ok=True)
    except OSError as e:
        return jsonify({"error": f"Cannot create directory: {e}"}), 400

    if not os.path.isdir(new_dir):
        return jsonify({"error": "Path is not a valid directory"}), 400

    DOWNLOAD_DIR = new_dir
    return jsonify({"message": "Download directory updated", "dir": DOWNLOAD_DIR})


@app.route('/fetch_formats', methods=['POST'])
def fetch_formats():
    """Fetch available formats using yt-dlp Python API with cookie fallback"""
    data = request.json
    url = data.get('url', '').strip()

    if not url:
        return jsonify({"error": "URL is required"}), 400

    try:
        info, used_cookies = extract_info_with_fallback(url)
        formats = info.get('formats', [])
        log.info(f"Processing {len(formats)} formats (cookies={used_cookies})")

        # Extract video resolutions
        resolutions = set()
        audio_formats = []
        seen_bitrates = set()

        for fmt in formats:
            height = fmt.get('height')
            if height and height >= 480:
                resolutions.add(height)

            vcodec = fmt.get('vcodec', 'none')
            acodec = fmt.get('acodec', 'none')
            if (vcodec == 'none' or vcodec is None) and acodec and acodec != 'none':
                abr = fmt.get('abr') or fmt.get('tbr')
                if abr:
                    bitrate = int(abr)
                    codec = acodec.upper()
                    if codec == 'MP4A.40.2' or codec.startswith('MP4A'):
                        codec = 'M4A'
                    elif codec.startswith('OPUS'):
                        codec = 'OPUS'

                    if bitrate not in seen_bitrates:
                        seen_bitrates.add(bitrate)
                        audio_formats.append({"bitrate": bitrate, "codec": codec})

        quality_map = {
            4320: "8K", 3840: "4K UHD", 2160: "4K",
            1440: "2K", 1080: "Full HD", 720: "HD", 480: "SD"
        }

        video_resolutions = [
            {"value": res, "label": f"{res}p ({quality_map.get(res, 'Custom')})"}
            for res in sorted(resolutions, reverse=True)
        ]

        audio_info = sorted(audio_formats, key=lambda x: x['bitrate'], reverse=True)

        log.info(f"Returning {len(video_resolutions)} video res, {len(audio_info)} audio fmts")
        return jsonify({
            "video_resolutions": video_resolutions,
            "audio_formats": audio_info
        })

    except Exception as e:
        log.error(f"fetch_formats failed: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route('/download', methods=['POST'])
def download():
    """Start download in background"""
    data = request.json
    url = data.get('url', '').strip()

    if not url:
        return jsonify({"error": "URL is required"}), 400

    download_dir = data.get('download_dir', DOWNLOAD_DIR)
    download_dir = os.path.expanduser(download_dir)
    os.makedirs(download_dir, exist_ok=True)
    data['_resolved_dir'] = download_dir

    thread = threading.Thread(target=_download_worker, args=(url, data), daemon=True)
    thread.start()

    return jsonify({"message": "Download started"})


def _progress_hook(d):
    """Update download status from yt-dlp progress"""
    global download_status
    if d['status'] == 'downloading':
        percent = d.get('_percent_str', '0%').strip().replace('%', '')
        try:
            progress = float(percent)
        except ValueError:
            progress = 50
        download_status = {
            "status": "downloading",
            "message": f"Downloading... {d.get('_percent_str', '').strip()}",
            "progress": min(progress, 99)
        }
    elif d['status'] == 'finished':
        download_status = {
            "status": "downloading",
            "message": "Processing...",
            "progress": 95
        }


def _download_worker(url, data):
    """Background worker using yt-dlp Python API with cookie fallback"""
    global download_status

    try:
        download_status = {
            "status": "downloading",
            "message": "Starting download...",
            "progress": 5
        }

        dest_dir = data.get('_resolved_dir', DOWNLOAD_DIR)

        opts = get_ydl_opts(
            outtmpl=f"{dest_dir}/%(title)s [%(id)s].%(ext)s",
            progress_hooks=[_progress_hook],
        )

        if data['type'] == 'audio':
            audio_format = data.get('audio_format', 'mp3')
            opts['format'] = 'bestaudio/best'
            opts['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': audio_format,
                'preferredquality': '0',
            }]
        else:
            video_format = data.get('video_format', 'mp4')
            resolution = data.get('resolution', '1080')
            opts['format'] = f'bv*[height<={resolution}]+ba/best'
            opts['merge_output_format'] = video_format
            opts['postprocessors'] = [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': video_format,
            }]
            opts['postprocessor_args'] = {
                'ffmpeg': ['-c:v', 'libx264', '-c:a', 'aac', '-crf', '23', '-preset', 'fast']
            }

        log.info(f"Starting download: type={data['type']}, url={url}")
        download_with_fallback(url, opts)

        download_status = {
            "status": "complete",
            "message": "Download completed successfully!",
            "progress": 100
        }
        log.info("Download completed successfully!")

    except Exception as e:
        error_msg = str(e)
        log.error(f"Download failed: {error_msg}", exc_info=True)
        download_status = {
            "status": "error",
            "message": f"Download failed: {error_msg[:200]}",
            "progress": 0
        }


@app.route('/status')
def get_status():
    """Get current download status"""
    return jsonify({**download_status, "download_dir": DOWNLOAD_DIR})


def open_browser():
    """Open browser after a short delay to let Flask start"""
    time.sleep(1.5)
    webbrowser.open("http://localhost:8088")


if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("🎬 YouTube Media Downloader")
    print("=" * 60)
    print(f"\n📁 Downloads will be saved to: {DOWNLOAD_DIR}")
    print(f"\n🌐 Opening browser at: http://localhost:8088")
    print(f"\n📝 Log file: {LOG_FILE}")
    print("\n   Close this window to stop the app.")
    print("\n" + "=" * 60 + "\n")

    threading.Thread(target=open_browser, daemon=True).start()
    app.run(debug=False, host='127.0.0.1', port=8088, use_reloader=False)
