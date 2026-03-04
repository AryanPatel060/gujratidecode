# =====================================================
# Gujarati Legacy (SULEKH) PDF → Unicode Converter
# =====================================================

import fitz  # PyMuPDF
import re
from pdfminer.high_level import extract_text


# -----------------------------------------------------
# 1. Detect Fonts
# -----------------------------------------------------
def detect_fonts(pdf_path):
    doc = fitz.open(pdf_path)
    fonts_found = set()

    for page in doc:
        blocks = page.get_text("dict")["blocks"]
        for block in blocks:
            if "lines" in block:
                for line in block["lines"]:
                    for span in line["spans"]:
                        fonts_found.add(span["font"])

    return fonts_found


# -----------------------------------------------------
# 2. SULEKH Legacy → Unicode Mapping (Starter)
# -----------------------------------------------------
# SULEKH_MAP = {
#     "Í": "પ",
#     "r": "ર",
#     "Ø": "ષ",
#     "Ñ": "મ",

#     # matras
#     "ç": "ુ",
#     "í": "ો",
#     "â": "ા",

#     # conjunct helper
#     "^": "ત્ત",
# }
SULEKH_MAP = {
    # vowels / basics
    "á": "અ",

    # consonants
    "Í": "પ",
    "r": "ર",
    "Ø": "ષ",
    "Ñ": "મ",
    "»": "ક",
    "½": "ગ",
    "Ã": "ટ",
    "Á": "જ",
    "Ì": "ન",
    "Ò": "ય",

    # matras
    "ç": "ુ",
    "í": "ો",
    "â": "ા",
    "ä": "ી",
    "ï": "ં",
    "æ": "ૈ",

    # conjuncts
    "ý": "્ર",
    "^": "ત્ત",

    # special vowel forms
    "ã": "િ",
    # "õ": "ર્",
    "ñ": ";",

    # numbers
    "0": "૦",
    "1": "૧",
}


# -----------------------------------------
# Handle pre-base Gujarati 'િ'
# ã + consonant  → consonant + િ
# -----------------------------------------
def handle_prebase_i(text):
    result = []
    i = 0

    while i < len(text):

        # detect pre-base marker
        if text[i] == "ã" and i + 1 < len(text):
            next_char = text[i + 1]

            # reorder: consonant + િ
            result.append(next_char + "િ")
            i += 2
        else:
            result.append(text[i])
            i += 1

    return "".join(result)


# def handle_reph(text):

#     result = []
#     i = 0

#     while i < len(text):

#         if text[i] == "õ" and result:

#             # find start of previous consonant cluster
#             j = len(result) - 1

#             # Gujarati matras that belong to consonant
#             MATRAS = ["ા", "િ", "ી", "ુ", "ૂ", "ે", "ૈ", "ો", "ૌ", "ં", "ઃ"]

#             # move backward over matras
#             while j >= 0 and result[j] in MATRAS:
#                 j -= 1

#             # insert ર્ before consonant
#             result.insert(j, "્ર")

#             i += 1
#         else:
#             result.append(text[i])
#             i += 1

#     return "".join(result)


def handle_reph(text):

    result = []
    i = 0

    MATRAS = ["ા", "િ", "ી", "ુ", "ૂ", "ે", "ૈ", "ો", "ૌ", "ં", "ઃ"]

    while i < len(text):

        if text[i] == "õ" and result:

            j = len(result) - 1

            # skip matras
            while j >= 0 and result[j] in MATRAS:
                j -= 1

            # -------- CASE 1: YA cluster (કર્યા case) --------
            if j >= 0 and result[j] == "ય":
                result.insert(j, "ર્")

            # -------- CASE 2: true conjunct (ક્ર, પ્ર, ત્ર) --------
            else:
                result[j] = result[j] + "્ર"

            i += 1
        else:
            result.append(text[i])
            i += 1

    return "".join(result)
# -----------------------------------------------------
# 3. Conversion Engine (FAST)
# -----------------------------------------------------
# def convert_sulekh(text):
#     pattern = re.compile("|".join(map(re.escape, SULEKH_MAP.keys())))
#     return pattern.sub(lambda m: SULEKH_MAP[m.group()], text)
# def convert_sulekh(text):

#     # STEP 1 — fix pre-base matra
#     text = handle_prebase_i(text)

#     # STEP 2 — normal mapping
#     pattern = re.compile(
#         "|".join(sorted(map(re.escape, SULEKH_MAP.keys()),
#                         key=len,
#                         reverse=True))
#     )

#     return pattern.sub(lambda m: SULEKH_MAP[m.group()], text)

def convert_sulekh(text):

    # STEP 1 — fix pre-base matra (ã → િ)
    text = handle_prebase_i(text)

    # STEP 2 — apply legacy → unicode mapping
    pattern = re.compile(
        "|".join(sorted(map(re.escape, SULEKH_MAP.keys()),
                        key=len,
                        reverse=True))
    )

    text = pattern.sub(lambda m: SULEKH_MAP[m.group()], text)

    # STEP 3 — fix reph position (્ર)
    text = handle_reph(text)

    return text

# -----------------------------------------------------
# 4. Convert PDF
# -----------------------------------------------------
def convert_pdf(pdf_path, output_file):

    print("\n🔍 Detecting fonts...")
    fonts = detect_fonts(pdf_path)
    print("Fonts Found:", fonts)

    print("\n📄 Extracting legacy text...")
    legacy_text = extract_text(pdf_path)

    # custom_text = "ÍçrØí^âÑ Íý½Ãä, »Òâõ ãÌÁÁÌÌâï »âÁñ"
    print("🔄 Converting SULEKH → Unicode...")
    unicode_text = convert_sulekh(legacy_text)

    print("\n💾 Saving Unicode file...")
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(unicode_text)

    print("\n✅ Conversion Complete!")
    print("Output:", output_file)


# -----------------------------------------------------
# 5. Run Script
# -----------------------------------------------------
if __name__ == "__main__":

    pdf_path = "temp.pdf"        # CHANGE THIS
    output_file = "output.txt"    # OUTPUT FILE

    convert_pdf(pdf_path, output_file)