import re
from config import Config
from pathlib import Path
from docx import Document
from pypdf import PdfReader

class InputProcessor:

    def process(self, input_data):
        input_type = self.detect_type(input_data)
        if input_type == "text":
            return self.parse_text(input_data)
        return self.parse_file(input_data)

    def detect_type(self, input_data):
        if isinstance(input_data, str):
            path = Path(input_data)
            if path.exists():
                return "file"
            return "text"
        if isinstance(input_data, Path):
            return "file"
        raise ValueError("不支持的输入类型")

    def parse_text(self, text):
        text = text.strip()
        text = re.sub(r"\s+", " ", text)
        text = text[:Config.MAX_INPUT_LENGTH]
        return text

    def parse_file(self, file_path):
        file_path = Path(file_path)
        suffix = file_path.suffix.lower()

        if suffix == ".txt":
            text = self._parse_txt(file_path)
        elif suffix == ".pdf":
            text = self._parse_pdf(file_path)
        elif suffix == ".docx":
            text = self._parse_docx(file_path)
        else:
            raise ValueError(f"不支持的文件类型: {suffix}")

        return self.parse_text(text)

    def _parse_txt(self, file_path):
        with open(
                file_path,
                "r",
                encoding="utf-8"
        ) as f:
            return f.read()

    def _parse_docx(self, file_path):
        doc = Document(file_path)
        paragraphs = []
        for p in doc.paragraphs:
            paragraphs.append(p.text)
        return "\n".join(paragraphs)

    def _parse_pdf(self, file_path):
        reader = PdfReader(file_path)
        pages = []
        for page in reader.pages:
            content = page.extract_text()
            if content:
                pages.append(content)
        return "\n".join(pages)

if __name__ == "__main__":
    processor = InputProcessor()
    print(processor.parse_text("   人工智能\
\
\
 发展趋势"))