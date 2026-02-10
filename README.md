<p align="center">
  <img src="assets/icon.png" alt="PDF Compressor" width="128">
</p>

<h1 align="center">PDF Compressor</h1>

<p align="center">
  <a href="README.ko.md">한국어</a> | <b>English</b>
</p>

<p align="center">
  A desktop application that reduces PDF file size by resizing & recompressing embedded images.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-blue" alt="Platform">
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/GUI-PyQt6-41CD52" alt="PyQt6">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
</p>

---

## Features

- **Drag & Drop** - Drop PDF files onto the window to add them instantly
- **File / Folder Batch Add** - Select a folder to automatically scan for PDFs
- **4 Compression Presets** - Choose the right quality for your needs with a single click
- **Real-time Progress** - Per-file status and overall compression ratio display
- **Original Preserved** - Compressed files are saved in a separate `compressed/` subfolder
- **Cross-platform** - Supports Windows, macOS, and Linux
- **Single Executable** - No installation required

## Compression Presets

| Preset | DPI | JPEG Quality | Max Image Size | Use Case |
|:---:|:---:|:---:|:---:|---|
| `/screen` | 72 | 35 | 800 px | Screen viewing, minimum size |
| `/ebook` | 150 | 60 | 1,500 px | E-books, email attachments |
| `/printer` | 300 | 85 | 3,000 px | Printing |
| `/prepress` | 300 | 95 | 4,000 px | Publishing / near-original quality |

## Download

Download the file for your OS from the [Releases](../../releases) page.

| OS | File |
|---|---|
| Windows | `PDF.Compressor-Windows.exe` |
| macOS | `PDF.Compressor-macOS` |
| Linux | `PDF.Compressor-Linux` |

> No installation required - just download and run.
> On macOS/Linux, grant execute permission with `chmod +x` after downloading.

## Getting Started (from source)

### Prerequisites

- Python 3.10 or higher

### Installation

```bash
git clone https://github.com/BlessingQ/pdf-compressor.git
cd pdf-compressor
pip install -r requirements.txt
```

### Run

```bash
python main.py
```

### Build

```bash
pyinstaller build.spec --clean
```

Build output is generated in the `dist/` folder.

| OS | Output |
|---|---|
| Windows | `dist/PDF Compressor.exe` |
| macOS | `dist/PDF Compressor.app` |
| Linux | `dist/PDF Compressor` |

> Pushing a tag (e.g. `v1.0.0`) to GitHub triggers GitHub Actions to automatically build for all 3 platforms and attach the artifacts to the Release.

## Project Structure

```
PDFCompressor/
├── main.py            # Entry point
├── ui_main.py         # PyQt6 GUI
├── compressor.py      # PDF compression engine (QThread)
├── presets.py         # Compression preset definitions
├── build.spec         # PyInstaller build config
├── requirements.txt   # Dependencies
├── .github/
│   └── workflows/
│       └── build.yml  # GitHub Actions (3-platform auto build)
└── assets/
    ├── icon.png       # App icon
    ├── icon.ico       # Windows exe icon
    └── icon.icns      # macOS app icon
```

## How It Works

1. Opens the PDF with [pikepdf](https://github.com/pikepdf/pikepdf) and scans for image XObjects on each page
2. Resizes & recompresses images to JPEG using [Pillow](https://python-pillow.org/) based on the selected preset
3. Inserts the compressed images back into the original PDF structure and saves
4. Text, vectors, metadata, and other non-image elements are preserved as-is

## Tech Stack

| Role | Library |
|---|---|
| GUI | [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) |
| PDF Processing | [pikepdf](https://github.com/pikepdf/pikepdf) |
| Image Processing | [Pillow](https://python-pillow.org/) |
| Build | [PyInstaller](https://pyinstaller.org/) |

## License

This project is licensed under the [MIT License](LICENSE).
