import pandas as pd
import numpy as np

df = pd.read_csv('rawmoviedb.csv')

print(df.info())
print(df.isnull().sum())
print(df.columns)

df = df.drop(columns=['Overview', 'Original_Language', 'Poster_Url'])


df.columns = df.columns.str.replace(' ', '_').str.lower().str.strip()
print(df.columns)

df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
df['release_date'] = df['release_date'].dt.strftime('%Y-%m-%d')

df['vote_average'] = pd.to_numeric(df['vote_average'], errors='coerce')
df['popularity'] = df['popularity'].round(2)


df['genre'] = df['genre'].fillna(df['genre'].mode()[0])
df['release_date'] = df['release_date'].fillna(df['release_date'].mode()[0])


cols_to_fill = ['popularity', 'vote_count', 'vote_average']
for col in cols_to_fill:
    df[col] = df[col].fillna(df[col].median())

df['genre'] = df['genre'].str.split(', ')
df_exploded = df.explode('genre')
df_exploded['genre'] = df_exploded['genre'].str.strip()


df_exploded.to_csv('cleaned_moviedb.csv', encoding='utf-8-sig', index=False)
