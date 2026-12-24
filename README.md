# ASCII Video Maker

Turn any supported video into animated ASCII art with a simple Windows app.

## Quick start (Windows)

1. Install **Python 3.10+** from https://www.python.org/downloads/ . During setup, tick **Add Python to PATH**.
2. Download this repository using **Code → Download ZIP**, then extract it.
3. Double-click **`START.bat`**. It installs the required Python packages and opens the app.
4. Click **Browse**, select your video, choose a text color and detail level, then click **CONVERT TO ASCII VIDEO**.
5. Your converted MP4 appears in the **`output`** folder.

No command-line knowledge is needed after Python is installed.

## Supported formats

MP4, MOV, AVI, MKV and M4V are offered in the file picker. Actual support depends on the video codec available to OpenCV on your system. MP4 (H.264) is a good choice.

## Settings

- **Detail / ASCII width:** higher values preserve more detail but take longer and create larger videos.
- **Text color:** Green, White, Amber or Blue.
- Output is saved as `<original-name>_ascii.mp4` in `output/`.

## Run manually

```powershell
py -m pip install -r requirements.txt
py main.py
```

## Troubleshooting

- If Windows says Python is missing, reinstall Python and enable **Add Python to PATH**.
- If package installation fails, check your internet connection and run `START.bat` again.
- If a video cannot be opened, try converting it to a standard MP4 (H.264) first.
- Very long or high-resolution videos can take time and use significant memory/CPU.

## Project structure

```text
ASCII-Video-Maker/
├── input/           # Optional place to keep source videos
├── output/          # Converted ASCII videos appear here
├── main.py          # App and conversion engine
├── requirements.txt
├── START.bat        # Windows one-click launcher
└── README.md
```

## License

MIT. See [LICENSE](LICENSE).
