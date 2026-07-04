# 🎬 YouTube Media Downloader

A powerful YouTube video & audio downloader with **two modes**:

- **🌐 Web GUI** — A sleek, dark-themed browser interface (Flask-based)
- **💻 CLI Mode** — A rich terminal interface with interactive prompts

Download videos up to **8K** and audio in **MP3/M4A** — all from the comfort of your local machine.

---

## 📋 Table of Contents

- [Features](#-features)
- [Prerequisites](#-prerequisites)
- [Installation — macOS](#-installation--macos)
- [Installation — Windows](#-installation--windows)
- [Usage](#-usage)
- [Project Structure](#-project-structure)
- [Configuration](#-configuration)
- [Troubleshooting](#-troubleshooting)
- [License](#-license)

---

## ✨ Features

| Feature | Web GUI | CLI |
|---|---|---|
| Video download (MP4/WebM) | ✅ | ✅ |
| Audio extraction (MP3/M4A) | ✅ | ✅ |
| Resolution selection (480p → 8K) | ✅ | ✅ |
| Format auto-detection | ✅ | ✅ |
| Custom download directory | ✅ | ❌ (hardcoded) |
| Background downloading | ✅ | ❌ |
| Real-time status updates | ✅ | ❌ |
| Browser cookie authentication | ✅ | ✅ |

---

## 🔧 Prerequisites

You need the following installed **before** you begin:

### 1. Python 3.8+

- **macOS**: Comes pre-installed, or install via [Homebrew](https://brew.sh): `brew install python`
- **Windows**: Download from [python.org](https://www.python.org/downloads/). **Check "Add Python to PATH"** during installation.

### 2. FFmpeg (required for merging video+audio and audio conversion)

- **macOS**:
  ```bash
  brew install ffmpeg
  ```
- **Windows**:
  1. Download from [ffmpeg.org/download.html](https://ffmpeg.org/download.html) (get the "essentials" build).
  2. Extract the archive (e.g., to `C:\ffmpeg`).
  3. Add `C:\ffmpeg\bin` to your **System PATH**:
     - Search "Environment Variables" in Start → Edit the system environment variables → Environment Variables → Under "System variables", select `Path` → Edit → New → paste `C:\ffmpeg\bin` → OK.
  4. Verify: open a new terminal and run `ffmpeg -version`.

### 3. A Supported Browser (for cookie authentication)

The downloader uses **Brave** browser cookies by default to authenticate with YouTube (handles age-restricted and private content). If you use a different browser, see [Configuration](#-configuration).

---

## 🍎 Installation — macOS

### Step 1: Clone or Download the Repository

```bash
git clone https://github.com/YOUR_USERNAME/youtube-downloader.git
cd youtube-downloader
```

Or download & extract the ZIP manually into a folder.

### Step 2: Create a Virtual Environment

```bash
python3 -m venv venv
```

### Step 3: Activate the Virtual Environment

```bash
source venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install flask rich yt-dlp
```

### Step 5: Verify yt-dlp

```bash
yt-dlp --version
```

You should see a version number like `2026.3.17`.

### Step 6: Run the Downloader

**Web GUI (recommended):**

```bash
python yt_downloader_web.py
```

Then open **http://localhost:8088** in your browser.

**CLI Mode:**

```bash
python yt_media_downloader.py
```

### (Optional) Quick-Launch Script

A `ytdl` bash script is included. To use it system-wide:

```bash
# Make it executable
chmod +x ytdl

# Option A: Run directly
./ytdl

# Option B: Copy to a directory in your PATH
sudo cp ytdl /usr/local/bin/ytdl

# Now you can launch from anywhere:
ytdl
```

> **Note:** Edit the `SCRIPT_DIR` path inside the `ytdl` file to match your actual project location.

---

## 🪟 Installation — Windows

### Step 1: Clone or Download the Repository

```powershell
git clone https://github.com/YOUR_USERNAME/youtube-downloader.git
cd youtube-downloader
```

Or download & extract the ZIP manually.

### Step 2: Create a Virtual Environment

```powershell
python -m venv venv
```

### Step 3: Activate the Virtual Environment

```powershell
.\venv\Scripts\activate
```

> If you see an error about execution policies, run this first:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

### Step 4: Install Dependencies

```powershell
pip install flask rich yt-dlp
```

### Step 5: Verify yt-dlp

```powershell
yt-dlp --version
```

### Step 6: Run the Downloader

**Web GUI (recommended):**

```powershell
python yt_downloader_web.py
```

Then open **http://localhost:8088** in your browser.

**CLI Mode:**

```powershell
python yt_media_downloader.py
```

### (Optional) Create a Desktop Shortcut

1. Right-click Desktop → New → Shortcut.
2. Set the target to:
   ```
   C:\path\to\youtube-downloader\venv\Scripts\python.exe C:\path\to\youtube-downloader\yt_downloader_web.py
   ```
3. Name it "YouTube Downloader" and click Finish.

---

## 🚀 Usage

### Web GUI

1. Start the server:
   ```bash
   python yt_downloader_web.py
   ```
2. Open **http://localhost:8088** in your browser.
3. Paste a YouTube URL.
4. Choose **Video** or **Audio** mode.
5. Select your desired resolution/format.
6. (Optional) Change the download directory.
7. Click **Download** and watch the progress.

Downloaded files are saved to `~/Downloads` by default.

### CLI Mode

1. Run:
   ```bash
   python yt_media_downloader.py
   ```
2. Paste the YouTube URL when prompted.
3. Choose `audio` or `video`.
4. Select your preferred format and resolution.
5. The download starts automatically.

---

## 📂 Project Structure

```
youtube-downloader/
├── yt_downloader_web.py      # Flask web server (Web GUI)
├── yt_media_downloader.py    # Rich-based CLI downloader
├── ytdl                      # Bash quick-launch script (macOS/Linux)
├── templates/
│   └── index.html            # Web GUI frontend
├── venv/                     # Python virtual environment (created by you)
└── README.md                 # This file
```

---

## ⚙️ Configuration

### Changing the Default Browser for Cookies

By default, the downloader reads cookies from **Brave** browser. To use a different browser, find this line in both Python files:

```python
"--cookies-from-browser", "brave",
```

Replace `"brave"` with one of:
- `"chrome"`
- `"firefox"`
- `"edge"`
- `"opera"`
- `"safari"` (macOS only)
- `"chromium"`

### Changing the Default Download Directory

**Web GUI:** You can change it directly from the browser interface.

**CLI Mode:** Edit line 12 in `yt_media_downloader.py`:
```python
DOWNLOAD_DIR = os.path.expanduser("~/Downloads")
```

---

## 🛠️ Troubleshooting

### "yt-dlp: command not found"

Make sure your virtual environment is activated:
```bash
# macOS / Linux
source venv/bin/activate

# Windows
.\venv\Scripts\activate
```

Then verify: `pip show yt-dlp`

### "ffmpeg not found" or merge errors

FFmpeg must be installed and available in your system PATH. Verify:
```bash
ffmpeg -version
```

### "No cookies found" or age-restricted errors

- Make sure the browser specified in the code is installed and you are **logged into YouTube** in that browser.
- The browser must be **closed** (some browsers lock the cookie database while running).
- See [Changing the Default Browser](#changing-the-default-browser-for-cookies) if you don't use Brave.

### Videos not downloading / 403 errors

Update yt-dlp to the latest version:
```bash
pip install -U yt-dlp
```

### Windows: "Execution policy" error when activating venv

Run this once in PowerShell:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Port 8088 already in use

Another process is using port 8088. Either stop that process or change the port in `yt_downloader_web.py` (line 220):
```python
app.run(debug=True, host='0.0.0.0', port=YOUR_PORT, use_reloader=False)
```

---

## 📝 License

This project is for **personal/educational use only**. Respect YouTube's Terms of Service and copyright laws. Only download content you have permission to download.

---

<p align="center">
  Made with ❤️ by <strong>Ramit Karmakar</strong>
</p>
