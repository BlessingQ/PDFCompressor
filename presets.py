"""PDF 압축 프리셋 정의"""

PRESETS = {
    "/screen": {
        "dpi": 72,
        "jpeg_quality": 35,
        "max_dimension": 800,
    },
    "/ebook": {
        "dpi": 150,
        "jpeg_quality": 60,
        "max_dimension": 1500,
    },
    "/printer": {
        "dpi": 300,
        "jpeg_quality": 85,
        "max_dimension": 3000,
    },
    "/prepress": {
        "dpi": 300,
        "jpeg_quality": 95,
        "max_dimension": 4000,
    },
}

PRESET_ORDER = ["/screen", "/ebook", "/printer", "/prepress"]
