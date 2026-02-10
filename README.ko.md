<p align="center">
  <img src="assets/icon.png" alt="PDF Compressor" width="128">
</p>

<h1 align="center">PDF Compressor</h1>

<p align="center">
  <b>한국어</b> | <a href="README.md">English</a>
</p>

<p align="center">
  PDF 파일의 이미지를 리사이즈 & 재압축하여 용량을 줄여주는 데스크톱 프로그램
</p>

<p align="center">
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-blue" alt="Platform">
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/GUI-PyQt6-41CD52" alt="PyQt6">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
</p>

---

## 기능

- **드래그 & 드롭** - PDF 파일을 창에 끌어다 놓으면 바로 목록에 추가
- **파일 / 폴더 일괄 추가** - 폴더를 선택하면 하위 PDF를 자동 탐색
- **4가지 압축 프리셋** - 용도에 맞는 품질을 한 번의 클릭으로 선택
- **실시간 진행률** - 파일별 상태 및 전체 압축률 표시
- **원본 보존** - 압축 결과는 `compressed/` 하위 폴더에 별도 저장
- **크로스 플랫폼** - Windows, macOS, Linux 지원
- **단일 실행 파일** - 설치 없이 바로 실행 가능

## 압축 프리셋

| 프리셋 | DPI | JPEG Quality | 이미지 최대 크기 | 용도 |
|:---:|:---:|:---:|:---:|---|
| `/screen` | 72 | 35 | 800 px | 화면 보기용, 최소 용량 |
| `/ebook` | 150 | 60 | 1,500 px | 전자책, 이메일 첨부 |
| `/printer` | 300 | 85 | 3,000 px | 인쇄용 |
| `/prepress` | 300 | 95 | 4,000 px | 출판 / 원본급 |

## 다운로드

[Releases](../../releases) 페이지에서 OS에 맞는 파일을 다운로드하세요.

| OS | 파일 |
|---|---|
| Windows | `PDF.Compressor-Windows.exe` |
| macOS | `PDF.Compressor-macOS` |
| Linux | `PDF.Compressor-Linux` |

> 별도 설치 과정 없이 바로 실행할 수 있습니다.
> macOS/Linux는 다운로드 후 `chmod +x` 로 실행 권한을 부여하세요.

## 시작하기 (소스에서 실행)

### 사전 요구 사항

- Python 3.10 이상

### 설치

```bash
git clone https://github.com/BlessingQ/pdf-compressor.git
cd pdf-compressor
pip install -r requirements.txt
```

### 실행

```bash
python main.py
```

### 빌드

```bash
pyinstaller build.spec --clean
```

빌드 결과물은 `dist/` 폴더에 생성됩니다.

| OS | 출력 |
|---|---|
| Windows | `dist/PDF Compressor.exe` |
| macOS | `dist/PDF Compressor.app` |
| Linux | `dist/PDF Compressor` |

> GitHub에 태그(`v1.0.0` 등)를 push하면 GitHub Actions가 3개 플랫폼에서 자동 빌드 후 Release에 첨부합니다.

## 프로젝트 구조

```
PDFCompressor/
├── main.py            # 진입점
├── ui_main.py         # PyQt6 GUI
├── compressor.py      # PDF 압축 엔진 (QThread)
├── presets.py         # 압축 프리셋 정의
├── build.spec         # PyInstaller 빌드 설정
├── requirements.txt   # 의존성
├── .github/
│   └── workflows/
│       └── build.yml  # GitHub Actions (3-platform 자동 빌드)
└── assets/
    ├── icon.png       # 앱 아이콘
    ├── icon.ico       # Windows exe 아이콘
    └── icon.icns      # macOS app 아이콘
```

## 동작 원리

1. [pikepdf](https://github.com/pikepdf/pikepdf)로 PDF를 열고 페이지 내 이미지 XObject를 탐색
2. [Pillow](https://python-pillow.org/)로 이미지를 프리셋에 맞게 리사이즈 & JPEG 재압축
3. 압축된 이미지를 원본 PDF 구조에 다시 삽입하여 저장
4. 텍스트, 벡터, 메타데이터 등 이미지 외 요소는 그대로 유지

## 기술 스택

| 역할 | 라이브러리 |
|---|---|
| GUI | [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) |
| PDF 처리 | [pikepdf](https://github.com/pikepdf/pikepdf) |
| 이미지 처리 | [Pillow](https://python-pillow.org/) |
| 빌드 | [PyInstaller](https://pyinstaller.org/) |

## 라이선스

이 프로젝트는 [MIT 라이선스](LICENSE)를 따릅니다.
