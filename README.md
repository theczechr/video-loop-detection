# Video Loop Detector

A Python tool that automatically detects the seamless loop point in a video file and trims it to create a perfect loop. It utilizes OpenCV for frame analysis and FFmpeg for precise video cutting.

## Features

- **Automatic Loop Detection**: Analyzes video frames to find the point where the video visual resets, creating a seamless transition.
- **Frame-Perfect Trimming**: Uses FFmpeg to cut the video exactly at the detected loop point.
- **Stream-Friendly**: Supports piping video output directly to `stdout` for integration with other CLI tools.
- **Auto-Organization**: Automatically saves processed videos to an `output/` directory by default.

## Prerequisites

- **Python 3.7+**
- **FFmpeg**: Must be installed and available in your system's PATH.

### Installing FFmpeg

**Windows:**
1.  **Option A (easiest):** Open PowerShell as Administrator and run:
    ```powershell
    winget install ffmpeg
    ```
2.  **Option B (Manual):**
    *   Download a build from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/).
    *   Extract the ZIP file.
    *   Add the extracted `bin` folder (where `ffmpeg.exe` is located) to your System PATH environment variable.

**macOS:**
Using Homebrew:
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update && sudo apt install ffmpeg
```

## Installation

1.  Clone the repository.
2.  Install the required Python packages:

    ```bash
    pip install -r requirements.txt
    ```

## Usage

### Basic Usage (Recommended)

Detect the loop and automatically save the result to the `output/` folder:

```bash
python loop_detector.py input_video.mp4
```
*Result will be saved to `output/input_video_looped.mp4` (or whatever the original extension was).*

### Specify Output File

You can specify a custom output path using the `-o` flag:

```bash
python loop_detector.py input_video.mp4 -o my_cool_loop.mkv
```

### Change Format

To change the container format (e.g., to WebM), simply use the extension in your output filename or use the `--format` flag:

```bash
python loop_detector.py input.mp4 -o output/loop.webm
# OR
python loop_detector.py input.mp4 --format webm --stdout > loop.webm
```

### Advanced: Piping to StdOut

If you want to pipe the video to another tool, use the `--stdout` flag.
**Note for Windows Users:** Avoid using `>` in PowerShell as it corrupts binary data. Use `cmd.exe` or the `-o` option instead.

```bash
# Linux / macOS / Git Bash
python loop_detector.py input.mp4 --stdout | ffplay -
```

### Fast Mode

Use the `--fast` flag to attempt a stream copy. This is faster and avoids re-encoding, but cuts might not be frame-perfect depending on keyframe placement:

```bash
python loop_detector.py input.mp4 --fast
```

## Options

- `input_file`: Path to the video file to analyze.
- `-o`, `--output`: Custom path to output file. (Default: `output/<name>_looped.<ext>`)
- `--stdout`: Write to standard output instead of a file.
- `--format`: Force FFmpeg container format (default: `matroska` if using stdout).
- `--min_duration`: Minimum duration (in seconds) before searching for a loop (default: 1.0s).
- `--fast`: Enable stream copying (no re-encoding).

## Testing

The `tests/` directory contains scripts to generate synthetic test videos:

- `generate_test_video.py`: Creates a perfectly looping video of a moving circle.
- `generate_noloop_video.py`: Creates a non-looping video to test detection failure cases.

To run a test:

```bash
python tests/generate_test_video.py
python loop_detector.py test_video.mp4
```

## License

MIT
