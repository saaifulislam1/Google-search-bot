import os
import time
import random
import json
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
# version 1 ok

SCREENSHOT_DIR = "screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)
SUGGESTIONS_FILE = "suggestions.json"

# Load existing suggestions
if os.path.exists(SUGGESTIONS_FILE):
    try:
        with open(SUGGESTIONS_FILE, "r", encoding="utf-8") as f:
            suggestions_data = json.load(f)
    except json.JSONDecodeError:
        suggestions_data = {}
else:
    suggestions_data = {}

keyword = input("Enter keyword to search: ").strip()
if not keyword:
    print("No keyword entered. Exiting.")
    exit()

# Setup Chrome
chrome_options = Options()
chrome_options.add_argument("--start-maximized")
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option('useAutomationExtension', False)
user_agent = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 " \
             "(KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
chrome_options.add_argument(f"user-agent={user_agent}")

driver = webdriver.Chrome(options=chrome_options)
driver.execute_cdp_cmd(
    'Page.addScriptToEvaluateOnNewDocument',
    {'source': 'Object.defineProperty(navigator, "webdriver", {get: () => undefined});'}
)

try:
    driver.get("https://www.google.com/")
    time.sleep(random.uniform(1, 2))

    search_box = driver.find_element(By.NAME, "q")
    search_box.send_keys(keyword)
    time.sleep(random.uniform(1, 2))

    # Wait until at least one suggestion <li> is visible
    suggestion_box = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "ul[role='listbox']"))
    )

    # Take screenshot of suggestions for reference
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    screenshot_path = os.path.join(SCREENSHOT_DIR, f"{keyword}_suggestions_{timestamp}.png")
    suggestion_box.screenshot(screenshot_path)
    print(f"📸 Suggestions screenshot saved: {screenshot_path}")

    # Extract text directly from suggestion items
    suggestion_elements = suggestion_box.find_elements(By.CSS_SELECTOR, "li span")
    clean_lines = [elem.text.strip() for elem in suggestion_elements if elem.text.strip()]

    # Save to suggestions.json
    if keyword not in suggestions_data:
        suggestions_data[keyword] = []
    for line in clean_lines:
        if line not in suggestions_data[keyword]:
            suggestions_data[keyword].append(line)

    with open(SUGGESTIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(suggestions_data, f, ensure_ascii=False, indent=2)

    print(f"✅ Clean suggestions for '{keyword}' saved to {SUGGESTIONS_FILE}")

finally:
    driver.quit()
