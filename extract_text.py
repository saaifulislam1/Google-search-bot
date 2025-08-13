import os
import json
import pytesseract
from PIL import Image

SCREENSHOT_DIR = "screenshots"
OUTPUT_JSON = "image-text.json"

# Load existing data
if os.path.exists(OUTPUT_JSON):
    try:
        with open(OUTPUT_JSON, "r", encoding="utf-8") as f:
            extracted_data = json.load(f)
    except json.JSONDecodeError:
        extracted_data = {}
else:
    extracted_data = {}

# Process screenshots
for filename in os.listdir(SCREENSHOT_DIR):
    if filename.lower().endswith((".png", ".jpg", ".jpeg")):
        keyword = filename.split("_suggestions_")[0]
        filepath = os.path.join(SCREENSHOT_DIR, filename)

        print(f"🔍 Extracting text from {filename}...")
        img = Image.open(filepath)
        text = pytesseract.image_to_string(img)
        lines = [line.strip() for line in text.split("\n") if line.strip()]

        if keyword not in extracted_data:
            extracted_data[keyword] = []
        for line in lines:
            if line not in extracted_data[keyword]:
                extracted_data[keyword].append(line)

# Save results
with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(extracted_data, f, ensure_ascii=False, indent=2)

print(f"✅ All extracted text saved to {OUTPUT_JSON}")
