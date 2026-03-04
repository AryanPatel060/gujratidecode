import fitz  # PyMuPDF

def detect_fonts(pdf_path):
    doc = fitz.open(pdf_path)
    fonts_found = set()

    for page in doc:
        blocks = page.get_text("dict")["blocks"]

        for b in blocks:
            if "lines" in b:
                for line in b["lines"]:
                    for span in line["spans"]:
                        fonts_found.add(span["font"])

    return fonts_found


fonts = detect_fonts("E:/AI/temp.pdf")
print(fonts)