"""다국어 번역 시스템"""

_current_language = "en"

STRINGS = {
    "en": {
        # Window
        "window_title": "PDF Compressor",

        # Buttons
        "btn_add_files": "Add Files",
        "btn_add_folder": "Add Folder",
        "btn_clear": "Clear List",
        "btn_start": "Start",
        "btn_cancel": "Cancel",

        # Table headers
        "header_filename": "Filename",
        "header_original_size": "Original",
        "header_compressed_size": "Compressed",
        "header_status": "Status",

        # Drag & drop
        "drop_hint": "Drag & drop PDF files here",

        # Preset group
        "preset_group": "Compression Quality",
        "preset_screen": "Low",
        "preset_ebook": "Medium",
        "preset_printer": "High",
        "preset_prepress": "Press",

        # Preset descriptions (tooltips)
        "preset_screen_desc": "Screen viewing, minimum size",
        "preset_ebook_desc": "E-books, email attachments",
        "preset_printer_desc": "Printing",
        "preset_prepress_desc": "Publishing / near-original",

        # Progress
        "progress_files": "{done}/{total} files",
        "progress_summary": "Total: {original} → {compressed} ({ratio:.0f}% reduced)",

        # Status messages
        "status_waiting": "Waiting",
        "status_compressing": "Compressing...",
        "status_done": "Done ({ratio:.0f}% reduced)",
        "status_error": "Error: {msg}",

        # Dialogs
        "dialog_info": "Info",
        "dialog_select_pdf": "Select PDF Files",
        "dialog_select_folder": "Select Folder",
        "dialog_no_pdf": "No PDF files found in the selected folder.",
        "dialog_add_files": "Please add PDF files to compress.",
    },
    "ko": {
        # Window
        "window_title": "PDF Compressor",

        # Buttons
        "btn_add_files": "파일 추가",
        "btn_add_folder": "폴더 추가",
        "btn_clear": "목록 비우기",
        "btn_start": "압축 시작",
        "btn_cancel": "취소",

        # Table headers
        "header_filename": "파일명",
        "header_original_size": "원본 크기",
        "header_compressed_size": "압축 후",
        "header_status": "상태",

        # Drag & drop
        "drop_hint": "PDF 파일을 여기에 드래그 & 드롭하세요",

        # Preset group
        "preset_group": "압축 품질",
        "preset_screen": "저화질",
        "preset_ebook": "중간",
        "preset_printer": "고화질",
        "preset_prepress": "출판",

        # Preset descriptions (tooltips)
        "preset_screen_desc": "화면 보기용, 최소 용량",
        "preset_ebook_desc": "전자책, 이메일 첨부",
        "preset_printer_desc": "인쇄용",
        "preset_prepress_desc": "출판/원본급",

        # Progress
        "progress_files": "{done}/{total} 파일",
        "progress_summary": "전체: {original} → {compressed} ({ratio:.0f}% 감소)",

        # Status messages
        "status_waiting": "대기",
        "status_compressing": "압축 중...",
        "status_done": "완료 ({ratio:.0f}% 감소)",
        "status_error": "오류: {msg}",

        # Dialogs
        "dialog_info": "알림",
        "dialog_select_pdf": "PDF 파일 선택",
        "dialog_select_folder": "폴더 선택",
        "dialog_no_pdf": "선택한 폴더에 PDF 파일이 없습니다.",
        "dialog_add_files": "압축할 PDF 파일을 추가하세요.",
    },
}

LANGUAGES = [("en", "English"), ("ko", "한국어")]


def set_language(lang: str):
    global _current_language
    if lang in STRINGS:
        _current_language = lang


def get_language() -> str:
    return _current_language


def tr(key: str) -> str:
    return STRINGS.get(_current_language, STRINGS["en"]).get(key, key)
