"""PDF 압축 엔진 - QThread 워커"""

import os
import io
import traceback
from pathlib import Path

import pikepdf
from PIL import Image
from PyQt6.QtCore import QThread, pyqtSignal

from presets import PRESETS
from translations import tr


class CompressionWorker(QThread):
    """백그라운드 PDF 압축 처리 스레드"""

    # 시그널: (파일 인덱스, 상태 메시지)
    progress = pyqtSignal(int, str)
    # 시그널: (파일 인덱스, 원본 크기, 압축 후 크기)
    file_done = pyqtSignal(int, int, int)
    # 시그널: 에러 발생 (파일 인덱스, 에러 메시지)
    file_error = pyqtSignal(int, str)
    # 시그널: 모든 파일 처리 완료
    all_done = pyqtSignal()

    def __init__(self, file_list: list[str], preset_key: str, parent=None):
        super().__init__(parent)
        self.file_list = file_list
        self.preset_key = preset_key
        self._cancelled = False

    def cancel(self):
        self._cancelled = True

    def run(self):
        preset = PRESETS[self.preset_key]

        for idx, filepath in enumerate(self.file_list):
            if self._cancelled:
                break

            self.progress.emit(idx, tr("status_compressing"))

            try:
                original_size = os.path.getsize(filepath)
                output_path = self._get_output_path(filepath)
                self._compress_pdf(filepath, output_path, preset)
                compressed_size = os.path.getsize(output_path)
                self.file_done.emit(idx, original_size, compressed_size)
            except Exception as e:
                traceback.print_exc()
                self.file_error.emit(idx, str(e))

        self.all_done.emit()

    def _get_output_path(self, filepath: str) -> str:
        """원본 폴더 하위 compressed/ 디렉토리에 저장"""
        parent = Path(filepath).parent
        compressed_dir = parent / "compressed"
        compressed_dir.mkdir(exist_ok=True)
        return str(compressed_dir / Path(filepath).name)

    def _compress_pdf(self, input_path: str, output_path: str, preset: dict):
        """pikepdf + Pillow로 PDF 내 이미지를 압축"""
        max_dim = preset["max_dimension"]
        jpeg_quality = preset["jpeg_quality"]

        with pikepdf.Pdf.open(input_path) as pdf:
            for page in pdf.pages:
                self._compress_page_images(page, pdf, max_dim, jpeg_quality)

            pdf.save(
                output_path,
                linearize=True,
                object_stream_mode=pikepdf.ObjectStreamMode.generate,
            )

    def _compress_page_images(
        self, page, pdf, max_dim: int, jpeg_quality: int
    ):
        """페이지 내 모든 이미지를 찾아 압축"""
        if "/Resources" not in page:
            return
        resources = page["/Resources"]
        if "/XObject" not in resources:
            return

        xobjects = resources["/XObject"]

        for key in list(xobjects.keys()):
            if self._cancelled:
                return

            xobj = xobjects[key]
            if not isinstance(xobj, pikepdf.Stream):
                continue
            if xobj.get("/Subtype") != "/Image":
                continue

            # 이미지 마스크는 건너뜀 (1bit 스텐실 마스크)
            if xobj.get("/ImageMask", False):
                continue

            try:
                new_stream = self._make_compressed_image(
                    xobj, pdf, max_dim, jpeg_quality
                )
                if new_stream is not None:
                    # 기존 XObject를 새 스트림으로 완전 교체
                    xobjects[key] = new_stream
            except Exception:
                # 압축 실패 시 원본 이미지 유지
                continue

    def _make_compressed_image(
        self, xobj, pdf, max_dim: int, jpeg_quality: int
    ):
        """이미지 XObject를 압축한 새 Stream을 반환. 실패 시 None."""
        width = int(xobj.get("/Width", 0))
        height = int(xobj.get("/Height", 0))

        if width == 0 or height == 0:
            return None

        # 마스크 참조를 미리 저장 (MRC 등에서 필수)
        original_mask = xobj.get("/Mask")
        original_smask = xobj.get("/SMask")

        # 이미지 데이터 추출
        pil_image = self._extract_image(xobj)
        if pil_image is None:
            return None

        # 리사이즈
        pil_image = self._resize_image(pil_image, max_dim)

        # RGB 변환
        new_width, new_height = pil_image.size
        pil_image = self._convert_to_rgb(pil_image)

        # JPEG 인코딩
        buf = io.BytesIO()
        pil_image.save(buf, format="JPEG", quality=jpeg_quality, optimize=True)
        jpeg_data = buf.getvalue()

        # 완전히 새로운 스트림 생성 (기존 속성 오염 방지)
        new_stream = pdf.make_stream(jpeg_data)
        new_stream["/Type"] = pikepdf.Name.XObject
        new_stream["/Subtype"] = pikepdf.Name.Image
        new_stream["/Filter"] = pikepdf.Name.DCTDecode
        new_stream["/Width"] = new_width
        new_stream["/Height"] = new_height
        new_stream["/ColorSpace"] = pikepdf.Name.DeviceRGB
        new_stream["/BitsPerComponent"] = 8

        # 마스크 참조 복원 (MRC 구조 유지)
        if original_mask is not None:
            new_stream["/Mask"] = original_mask
        if original_smask is not None:
            new_stream["/SMask"] = original_smask

        return new_stream

    def _extract_image(self, xobj) -> Image.Image | None:
        """XObject에서 PIL Image를 추출 (pikepdf.PdfImage 활용)"""
        try:
            pdf_image = pikepdf.PdfImage(xobj)
            return pdf_image.as_pil_image()
        except Exception:
            return None

    def _convert_to_rgb(self, pil_image: Image.Image) -> Image.Image:
        """모든 이미지 모드를 RGB로 변환"""
        if pil_image.mode == "RGB":
            return pil_image

        if pil_image.mode in ("RGBA", "PA"):
            background = Image.new("RGB", pil_image.size, (255, 255, 255))
            background.paste(pil_image, mask=pil_image.split()[-1])
            return background

        if pil_image.mode == "P":
            pil_image = pil_image.convert("RGBA")
            background = Image.new("RGB", pil_image.size, (255, 255, 255))
            background.paste(pil_image, mask=pil_image.split()[-1])
            return background

        if pil_image.mode == "LA":
            pil_image = pil_image.convert("RGBA")
            background = Image.new("RGB", pil_image.size, (255, 255, 255))
            background.paste(pil_image, mask=pil_image.split()[-1])
            return background

        # L, CMYK, I, F 등 기타 모드
        return pil_image.convert("RGB")

    def _resize_image(self, img: Image.Image, max_dim: int) -> Image.Image:
        """최대 크기 제한에 맞게 리사이즈"""
        w, h = img.size
        if w <= max_dim and h <= max_dim:
            return img

        ratio = min(max_dim / w, max_dim / h)
        new_w = int(w * ratio)
        new_h = int(h * ratio)
        return img.resize((new_w, new_h), Image.Resampling.LANCZOS)
