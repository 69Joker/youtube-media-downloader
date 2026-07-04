import subprocess
import json
import re
import os
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table

console = Console()

# Set download directory to ~/ramitkarmakar/Downloads
DOWNLOAD_DIR = os.path.expanduser("~/ramitkarmakar/Downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

console.print("[bold cyan]🎬 YT Media Downloader[/bold cyan]\n")
console.print(f"[dim]📁 Downloads will be saved to: {DOWNLOAD_DIR}[/dim]\n")

url = Prompt.ask("🔗 Enter YouTube URL")

mode = Prompt.ask(
    "🎧 Download type",
    choices=["audio", "video"],
    default="audio"
)

if mode == "audio":
    # Fetch available audio formats
    console.print("\n[yellow]🔍 Fetching available audio formats...[/yellow]")
    
    try:
        result = subprocess.run(
            ["yt-dlp", "--list-formats", "--cookies-from-browser", "brave", "--remote-components", "ejs:github", "--no-warnings", url],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        # Parse available audio formats and bitrates
        audio_formats = {}
        lines = result.stdout.split('\n')
        
        for line in lines:
            # Look for audio-only formats
            if 'audio only' in line.lower() or 'DASH audio' in line:
                # Try to extract format code and bitrate
                parts = line.split()
                if len(parts) > 0:
                    format_code = parts[0]
                    # Look for bitrate (e.g., "128k", "256k")
                    bitrate_match = re.search(r'(\d+)k', line)
                    codec_match = re.search(r'(opus|m4a|mp3|aac|vorbis)', line, re.IGNORECASE)
                    
                    if bitrate_match:
                        bitrate = int(bitrate_match.group(1))
                        codec = codec_match.group(1).lower() if codec_match else "unknown"
                        audio_formats[format_code] = {
                            'bitrate': bitrate,
                            'codec': codec,
                            'line': line
                        }
        
        if audio_formats:
            # Sort by bitrate (highest first)
            sorted_formats = sorted(audio_formats.items(), key=lambda x: x[1]['bitrate'], reverse=True)
            
            # Display available audio formats in a table
            table = Table(title="🎵 Available Audio Formats")
            table.add_column("Bitrate", style="cyan")
            table.add_column("Codec", style="green")
            table.add_column("Quality", style="magenta")
            
            for format_code, info in sorted_formats[:5]:  # Show top 5
                quality_label = "Best" if info['bitrate'] >= 256 else "High" if info['bitrate'] >= 192 else "Good" if info['bitrate'] >= 128 else "Standard"
                table.add_row(f"{info['bitrate']}k", info['codec'].upper(), quality_label)
            
            console.print(table)
            
            # Get the best audio format
            best_format = sorted_formats[0]
            best_bitrate = best_format[1]['bitrate']
            best_codec = best_format[1]['codec']
            
            console.print(f"\n[green]✨ Highest quality: {best_bitrate}k {best_codec.upper()}[/green]")
        
    except Exception as e:
        console.print(f"[yellow]⚠️  Could not fetch audio formats: {e}[/yellow]")
    
    # Ask for desired audio format
    audio_format = Prompt.ask(
        "\n� Audio format",
        choices=["mp3", "m4a"],
        default="mp3"
    )

    cmd = [
        "yt-dlp",
        "-x",
        "--audio-format", audio_format,
        "-f", "bestaudio",
        "--cookies-from-browser", "brave",
        "--remote-components", "ejs:github",
        "-o", f"{DOWNLOAD_DIR}/%(title)s [%(id)s].%(ext)s",
        url
    ]

else:
    video_format = Prompt.ask(
        "🎞 Video format",
        choices=["mp4", "webm"],
        default="mp4"
    )

    # Fetch available formats
    console.print("\n[yellow]🔍 Fetching available formats...[/yellow]")
    
    try:
        result = subprocess.run(
            ["yt-dlp", "--list-formats", "--cookies-from-browser", "brave", "--remote-components", "ejs:github", "--no-warnings", url],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        # Parse available resolutions
        resolutions = set()
        lines = result.stdout.split('\n')
        
        for line in lines:
            # Look for resolution patterns like "1920x1080" or height values
            match = re.search(r'(\d+)x(\d+)', line)
            if match:
                height = int(match.group(2))
                if height >= 480:  # Only include 480p and above
                    resolutions.add(height)
        
        if not resolutions:
            console.print("[red]⚠️  Could not detect available resolutions. Using defaults.[/red]")
            available_choices = ["2160", "1080", "720", "480"]
        else:
            # Sort resolutions from highest to lowest
            sorted_resolutions = sorted(resolutions, reverse=True)
            available_choices = [str(r) for r in sorted_resolutions]
            
            # Display available resolutions in a nice table
            table = Table(title="📺 Available Resolutions")
            table.add_column("Resolution", style="cyan")
            table.add_column("Quality", style="green")
            
            quality_map = {
                "7680": "8K",
                "4320": "8K",
                "3840": "4K UHD",
                "2160": "4K",
                "1440": "2K",
                "1080": "Full HD",
                "720": "HD",
                "480": "SD",
                "360": "Low"
            }
            
            for res in sorted_resolutions:
                quality_name = quality_map.get(str(res), "Custom")
                table.add_row(f"{res}p", quality_name)
            
            console.print(table)
        
        # Set default to highest available or 1080p
        default_res = available_choices[0] if available_choices else "1080"
        if "1080" in available_choices:
            default_res = "1080"
        
        resolution = Prompt.ask(
            "\n📺 Select resolution",
            choices=available_choices,
            default=default_res
        )
        
    except subprocess.TimeoutExpired:
        console.print("[red]⚠️  Timeout while fetching formats. Using defaults.[/red]")
        resolution = Prompt.ask(
            "📺 Resolution",
            choices=["2160", "1080", "720", "480"],
            default="1080"
        )
    except Exception as e:
        console.print(f"[red]⚠️  Error: {e}. Using defaults.[/red]")
        resolution = Prompt.ask(
            "📺 Resolution",
            choices=["2160", "1080", "720", "480"],
            default="1080"
        )

    cmd = [
        "yt-dlp",
        f"-f", f"bv*[height<={resolution}]+ba/best",
        "--merge-output-format", video_format,
        "--cookies-from-browser", "brave",
        "--remote-components", "ejs:github",
        "-o", f"{DOWNLOAD_DIR}/%(title)s [%(id)s].%(ext)s",
        url
    ]

console.print("\n[bold green]⬇ Starting download...[/bold green]\n")
subprocess.run(cmd)

console.print("\n[bold magenta]✅ Done! Enjoy your media 🎉[/bold magenta]")
