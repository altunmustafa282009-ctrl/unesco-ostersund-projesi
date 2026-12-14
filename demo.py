from pathlib import Path
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
import re
BASE = Path(__file__).resolve().parent
# Only a local fictional test page, not TripAdvisor.
driver = webdriver.Chrome()
try:
    driver.get((BASE / 'sentetik_demo.html').as_uri())
    while driver.find_elements(By.ID, 'more'):
        driver.execute_script('window.scrollTo(0, document.body.scrollHeight)')
        driver.find_element(By.ID, 'more').click()
    soup = BeautifulSoup(driver.page_source, 'html.parser')
finally:
    driver.quit()
rows = []
for card in soup.select('article'):
    rows.append([card['data-restaurant'], card['data-date'], card['data-rating'], card.select_one('p').get_text(' ', strip=True), 'SYNTHETIC_TEST'])
df = pd.DataFrame(rows, columns=['restaurant_name','review_date','rating','review_text','data_status'])
df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
df['review_text'] = df['review_text'].str.replace(r'\s+', ' ', regex=True).str.strip()
df = df.dropna(subset=['rating']).loc[lambda x: x.rating.between(1,5) & x.review_text.ne('')].drop_duplicates()
df.to_csv(BASE / 'sentetik_yorumlar.csv', index=False, encoding='utf-8-sig')
print(df.to_string(index=False))
