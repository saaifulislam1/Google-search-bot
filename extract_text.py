import os
import json
from PIL import Image, ImageOps
import pytesseract

SCREENSHOT_DIR = "screenshots"
OUTPUT_JSON = "image-text.json"

# Load existing output if exists
if os.path.exists(OUTPUT_JSON):
    try:
        with open(OUTPUT_JSON, "r", encoding="utf-8") as f:
            extracted_data = json.load(f)
    except json.JSONDecodeError:
        extracted_data = {}
else:
    extracted_data = {}

# Loop through screenshots
for filename in os.listdir(SCREENSHOT_DIR):
    if filename.lower().endswith((".png", ".jpg", ".jpeg")):
        keyword = filename.split("_suggestions_")[0]
        filepath = os.path.join(SCREENSHOT_DIR, filename)

        print(f"🔍 Extracting text from {filename}...")

        # Open and preprocess image
        img = Image.open(filepath)
        img = ImageOps.grayscale(img)
        img = ImageOps.autocontrast(img)
        img = img.resize((img.width * 2, img.height * 2))  # upscale for better OCR

        # OCR: English + Bangla + Japanese
        text = pytesseract.image_to_string(img, lang="eng+ben+jpn", config="--psm 6")

        # Clean lines
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        clean_lines = []
        for line in lines:
            if len(line) < 2:  # skip very short lines
                continue
            alpha_count = sum(1 for c in line if c.isalnum())
            if alpha_count / len(line) < 0.4:  # skip lines with mostly symbols
                continue
            clean_lines.append(line)

        # Save to extracted_data
        if keyword not in extracted_data:
            extracted_data[keyword] = []
        for line in clean_lines:
            if line not in extracted_data[keyword]:
                extracted_data[keyword].append(line)

# Save all extracted text
with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(extracted_data, f, ensure_ascii=False, indent=2)

print(f"✅ All extracted text saved to {OUTPUT_JSON}")
