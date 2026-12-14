import pandas as pd
from bs4 import BeautifulSoup
import re
from pathlib import Path

columns = ['restaurant_name', 'review_date', 'rating', 'review_text']
def clean_text(value):
    if pd.isna(value):
        return ''
    return re.sub(r'\s+', ' ', BeautifulSoup(str(value), 'html.parser').get_text(' ', strip=True)).strip()

def clean(df):
    df = df[columns].copy()
    for col in ['restaurant_name', 'review_text']:
        df[col] = df[col].map(clean_text)
    df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
    df['review_date'] = pd.to_datetime(df['review_date'], errors='coerce').dt.strftime('%Y-%m-%d')
    df = df.dropna(subset=['rating', 'review_date'])
    return df[df.rating.between(1, 5) & df.restaurant_name.ne('') & df.review_text.ne('')].drop_duplicates()

if __name__ == '__main__':
    base = Path(__file__).resolve().parent
    source = base / 'ham_yorumlar.csv'
    if not source.exists():
        raise SystemExit('Izinli ham_yorumlar.csv dosyasi gerekli.')
    result = clean(pd.read_csv(source))
    if result.empty:
        raise SystemExit('Gecerli yorum bulunamadi.')
    result.to_csv(base / 'ostersund_yorumlar.csv', index=False, encoding='utf-8-sig')
    print(result.to_string(index=False))
