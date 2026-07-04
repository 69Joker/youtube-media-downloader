from flask import Flask, render_template, request, jsonify
import subprocess
import threading
import re
import os
import json

app = Flask(__name__)

# Download directory
DOWNLOAD_DIR = os.path.expanduser("~/Downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Store download status
download_status = {
    "status": "ready",
    "message": "Ready to download",
    "progress": 0
}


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
    """Fetch available formats for the given URL"""
    data = request.json
    url = data.get('url', '').strip()

    if not url:
        return jsonify({"error": "URL is required"}), 400

    try:
        result = subprocess.run(
            ["yt-dlp", "--list-formats", "--cookies-from-browser", "brave", "--remote-components", "ejs:github", "--no-warnings", url],
            capture_output=True,
            text=True,
            timeout=60
        )

        resolutions = set()
        audio_formats = []
        seen_bitrates = set()
        lines = result.stdout.split('\n')

        for line in lines:
            match = re.search(r'(\d+)x(\d+)', line)
            if match:
                height = int(match.group(2))
                if height >= 480:
                    resolutions.add(height)

            if 'audio only' in line.lower() or 'DASH audio' in line:
                parts = line.split()
                if len(parts) > 0:
                    bitrate_match = re.search(r'(\d+)k', line)
                    codec_match = re.search(r'(opus|mp4a|m4a|mp3|aac|vorbis)', line, re.IGNORECASE)

                    if bitrate_match:
                        bitrate = int(bitrate_match.group(1))
                        codec = codec_match.group(1).upper() if codec_match else "UNKNOWN"
                        if codec == "MP4A":
                            codec = "M4A"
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

        return jsonify({
            "video_resolutions": video_resolutions,
            "audio_formats": audio_info
        })

    except subprocess.TimeoutExpired:
        return jsonify({"error": "Timeout while fetching formats"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/download', methods=['POST'])
def download():
    """Start download in background"""
    data = request.json
    url = data.get('url', '').strip()

    if not url:
        return jsonify({"error": "URL is required"}), 400

    # Use the custom dir from payload, or fall back to global
    download_dir = data.get('download_dir', DOWNLOAD_DIR)
    download_dir = os.path.expanduser(download_dir)
    os.makedirs(download_dir, exist_ok=True)
    data['_resolved_dir'] = download_dir

    thread = threading.Thread(target=_download_worker, args=(url, data), daemon=True)
    thread.start()

    return jsonify({"message": "Download started"})


def _download_worker(url, data):
    """Background worker for downloading"""
    global download_status

    try:
        download_status = {
            "status": "downloading",
            "message": "Downloading...",
            "progress": 50
        }

        dest_dir = data.get('_resolved_dir', DOWNLOAD_DIR)

        if data['type'] == 'audio':
            audio_format = data.get('audio_format', 'mp3')
            cmd = [
                "yt-dlp",
                "-x",
                "--audio-format", audio_format,
                "-f", "bestaudio",
                "--cookies-from-browser", "brave",
                "--remote-components", "ejs:github",
                "--no-warnings",
                "-o", f"{dest_dir}/%(title)s [%(id)s].%(ext)s",
                url
            ]
        else:
            video_format = data.get('video_format', 'mp4')
            resolution = data.get('resolution', '1080')

            cmd = [
                "yt-dlp",
                "-f", f"bv*[height<={resolution}]+ba/best",
                "--merge-output-format", video_format,
                "--postprocessor-args", "ffmpeg:-c:v libx264 -c:a aac -crf 23 -preset fast",
                "--recode-video", video_format,
                "--cookies-from-browser", "brave",
                "--remote-components", "ejs:github",
                "--no-warnings",
                "-o", f"{dest_dir}/%(title)s [%(id)s].%(ext)s",
                url
            ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0:
            download_status = {
                "status": "complete",
                "message": "Download completed successfully!",
                "progress": 100
            }
        else:
            error_msg = result.stderr if result.stderr else "Unknown error occurred"
            download_status = {
                "status": "error",
                "message": f"Download failed: {error_msg[:200]}",
                "progress": 0
            }

    except Exception as e:
        download_status = {
            "status": "error",
            "message": f"Error: {str(e)}",
            "progress": 0
        }


@app.route('/status')
def get_status():
    """Get current download status"""
    return jsonify({**download_status, "download_dir": DOWNLOAD_DIR})


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🎬 YouTube Media Downloader - Web GUI")
    print("="*60)
    print(f"\n📁 Downloads will be saved to: {DOWNLOAD_DIR}")
    print(f"\n🌐 Open your browser and go to: http://localhost:8088")
    print("\n" + "="*60 + "\n")

    app.run(debug=True, host='0.0.0.0', port=8088, use_reloader=False)
