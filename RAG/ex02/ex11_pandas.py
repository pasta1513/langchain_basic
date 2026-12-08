import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parents[1] / 'sample_data/csv'
sample_csv = BASE_DIR / 'sample_1.csv'
df = pd.read_csv(sample_csv, encoding='utf-8-sig')
print(df.head(1))

sample_csv2 = BASE_DIR / 'sample_2.csv'
df2 = pd.read_csv(sample_csv2, encoding='utf-8-sig')
print(df2.head(1))
print(len(df), len(df2))

df3 = pd.concat([df, df2], ignore_index=True)   # df, df2를 합쳐놔서 겹치는 인덱스가 발생하니 재정렬을 해줘야 함
print(len(df3))
print(df3.loc[0])

csv_file = sorted(BASE_DIR.glob('*.csv'))
print(csv_file)

df = pd.read_csv(sample_csv, encoding='utf-8-sig').assign(source=sample_csv.name)
print(df.columns)
print(df.head(1))
print(df['category'])