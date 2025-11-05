from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time

# Setup Chrome driver
driver = webdriver.Chrome()

# Load the page
driver.get("https://www.doesthedogdie.com/media/1031561")

# Wait for content to load
time.sleep(3)  # or use WebDriverWait for specific elements

# Get the page source after JavaScript has run
html = driver.page_source
soup = BeautifulSoup(html, 'html.parser')

print(soup.prettify())

# Close the browser
driver.quit()