from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pandas as pd
import time
import os
import re

# Create output folder if it doesn't exist
if not os.path.exists("output"):
    os.makedirs("output")

# Function to sanitize filenames for Windows/Linux
def sanitize_filename(url):
    # Replace invalid characters with underscore
    return re.sub(r'[<>:"/\\|?*]', '_', url)

def scrape_website(url):
    """Scrapes text, links, and images from a website using Selenium"""
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")  # run in background
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    try:
        driver.get(url)
        time.sleep(5)  # wait for JS content to load

        html = driver.page_source
        soup = BeautifulSoup(html, "html.parser")

        # Extract text
        texts = [t.strip() for t in soup.stripped_strings if t.strip()]

        # Extract links
        links = [a.get("href") for a in soup.find_all("a", href=True)]

        # Extract images (including lazy-loaded)
        images = []
        for img in soup.find_all("img"):
            src = img.get("src") or img.get("data-src") or img.get("data-a-dynamic-image")
            if src:
                images.append(src)

        # Save CSV
        max_len = max(len(texts), len(links), len(images))
        df = pd.DataFrame({
            "Text": texts + [""]*(max_len - len(texts)),
            "Links": links + [""]*(max_len - len(links)),
            "Images": images + [""]*(max_len - len(images))
        })

        # Sanitize URL for filename
        csv_filename = sanitize_filename(url)
        csv_path = f"output/{csv_filename}.csv"
        df.to_csv(csv_path, index=False)

        return {
            "url": url,
            "texts": texts,
            "links": links,
            "images": images,
            "csv_path": csv_path
        }
    finally:
        driver.quit()
