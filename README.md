# 🎬 Movie Database Analysis Project

A full end-to-end data analytics project covering data acquisition, exploratory analysis in Excel, data cleaning in Python, and interactive visualization in Power BI — using a real-world movie dataset sourced from Kaggle.

---

## 📁 Project Structure

```
movie-analysis-project/
│
├── rawmoviedb.csv          # Raw dataset downloaded from Kaggle
├── cleaned_moviedb.xlsx    # Cleaned and transformed dataset (output of app.py)
├── app.py                  # Python data cleaning script
└── NetflixDashboard.pbix   # Power BI dashboard file
```

---

## 🔄 Project Workflow

```
Kaggle (Data Source)
        ↓
Excel (Quick Exploration & Profiling)
        ↓
Python / pandas (Data Cleaning & Transformation)
        ↓
Power BI (Interactive Dashboard & Insights)
```

---

## 1. 📥 Data Acquisition — Kaggle

The dataset was sourced from **Kaggle**, a popular platform for open datasets and data science competitions.

**Dataset overview:**

| Property | Details |
|---|---|
| Source | Kaggle — TMDB Movie Database |
| File | `rawmoviedb.csv` |
| Total Records | 9,828 movies |
| Total Columns | 9 |

**Raw columns in the dataset:**

| Column | Description |
|---|---|
| `Release_Date` | The date the movie was released (stored as string) |
| `Title` | Movie title |
| `Overview` | Plot summary / synopsis |
| `Popularity` | TMDB popularity score (float) |
| `Vote_Count` | Number of user votes |
| `Vote_Average` | Average rating out of 10 (stored as string/mixed type) |
| `Original_Language` | ISO language code (e.g., `en`, `fr`, `ja`) |
| `Genre` | Comma-separated list of genres |
| `Poster_Url` | URL to the movie poster image on TMDB |

---

## 2. 📊 Quick Exploration — Excel

Before writing any code, a preliminary exploratory analysis was done in **Microsoft Excel** on the raw CSV file to get an intuitive feel for the data.

### What was checked in Excel:

- **Row and column counts** — Confirmed 9,828 rows and 9 columns.
- **Data types** — Noted that `Vote_Average` was stored as text (mixed with numeric values), and `Release_Date` was a plain string rather than an Excel date.
- **Missing values** — Used filters to spot blanks across columns. Found sparse nulls scattered across several fields (1–2 nulls per column), with `Poster_Url` having the most (2 nulls).
- **Genre column format** — Identified that `Genre` held multiple values in a single comma-separated cell (e.g., `"Action, Adventure, Science Fiction"`), which would need to be exploded for proper analysis.
- **Distribution sense-check** — Scrolled through `Popularity` scores to notice a heavily skewed distribution, with most movies scoring between 13–35 but extreme outliers like Spider-Man: No Way Home at 5,083.
- **Language variety** — Filtered `Original_Language` to see that the dataset spans dozens of languages, with English (`en`) dominating.

### Key raw data issues identified in Excel:

1. `Vote_Average` column is typed as `object` (string) — not numeric, cannot be used in calculations as-is.
2. `Release_Date` is a plain string — needs parsing to a proper date format.
3. `Genre` is a multi-value field in one cell — needs splitting and exploding.
4. Columns like `Overview`, `Original_Language`, and `Poster_Url` are not useful for quantitative analysis.
5. Null values are present across several columns and need to be handled.

---

## 3. 🐍 Data Cleaning — Python (`app.py`)

After the initial exploration in Excel, all cleaning and transformation was performed in **Python** using the `pandas` library.

### Running the script

```bash
pip install pandas numpy
python app.py
```

The script reads `rawmoviedb.csv` and writes the final cleaned output to `cleaned_moviedb.csv`.

### Cleaning steps explained

#### Step 1 — Initial inspection
```python
print(df.info())
print(df.isnull().sum())
print(df.columns)
```
Confirmed column names, data types, and null counts programmatically, matching what was observed in Excel.

#### Step 2 — Drop irrelevant columns
```python
df = df.drop(columns=['Overview', 'Original_Language', 'Poster_Url'])
```
Removed three columns that add no analytical value:
- `Overview` — long free text, not useful for aggregation or visualization.
- `Original_Language` — not the focus of this analysis.
- `Poster_Url` — just a URL string, irrelevant for numerical or categorical analysis.

#### Step 3 — Standardize column names
```python
df.columns = df.columns.str.replace(' ', '_').str.lower().str.strip()
```
Normalized all column headers to lowercase snake_case for consistency and easier programmatic access (e.g., `Release_Date` → `release_date`).

#### Step 4 — Parse and format dates
```python
df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
df['release_date'] = df['release_date'].dt.strftime('%Y-%m-%d')
```
Converted the `release_date` string column to a proper datetime object, then reformatted it as `YYYY-MM-DD` — an ISO 8601 standard format that Power BI parses correctly.

#### Step 5 — Fix numeric types
```python
df['vote_average'] = pd.to_numeric(df['vote_average'], errors='coerce')
df['popularity'] = df['popularity'].round(2)
```
Cast `vote_average` from string to float (any non-parseable values become `NaN`). Rounded `popularity` to 2 decimal places for cleaner display.

#### Step 6 — Fill missing values
```python
df['genre'] = df['genre'].fillna(df['genre'].mode()[0])
df['release_date'] = df['release_date'].fillna(df['release_date'].mode()[0])

cols_to_fill = ['popularity', 'vote_count', 'vote_average']
for col in cols_to_fill:
    df[col] = df[col].fillna(df[col].median())
```
- **Categorical columns** (`genre`, `release_date`): filled with the **mode** (most frequent value) to preserve the distribution.
- **Numerical columns** (`popularity`, `vote_count`, `vote_average`): filled with the **median** to avoid skewing caused by extreme outliers in the popularity distribution.

#### Step 7 — Explode multi-value Genre column
```python
df['genre'] = df['genre'].str.split(', ')
df_exploded = df.explode('genre')
df_exploded['genre'] = df_exploded['genre'].str.strip()
```
Split the comma-separated `genre` string into a Python list, then exploded it so each movie-genre pair gets its own row. This is essential for accurate genre-level aggregations in Power BI (a movie tagged `"Action, Adventure"` now contributes a count to both genres independently).

#### Step 8 — Export cleaned data
```python
df_exploded.to_csv('cleaned_moviedb.csv', encoding='utf-8-sig', index=False)
```
Saved the final cleaned and exploded dataset as a CSV with UTF-8 BOM encoding (`utf-8-sig`) — this ensures special characters (e.g., accented titles) render correctly when opened in Excel or Power BI.

### Before vs. After Cleaning Summary

| Metric | Raw Data | Cleaned Data |
|---|---|---|
| Rows | 9,828 | ~26,000+ (due to genre explode) |
| Columns | 9 | 6 |
| Null values | Present across 7 cols | 0 |
| `vote_average` type | String (object) | Float64 |
| `release_date` type | String | Formatted date string (YYYY-MM-DD) |
| `genre` format | Comma-separated string | One genre per row |

---

## 4. 📈 Data Visualization — Power BI (`NetflixDashboard.pbix`)

The cleaned dataset was loaded into **Microsoft Power BI** to build an interactive dashboard for stakeholder-friendly exploration.

### How to open the dashboard

1. Download and install [Power BI Desktop](https://powerbi.microsoft.com/en-us/desktop/) (free).
2. Open `NetflixDashboard.pbix`.
3. If prompted to refresh the data source, point it to the local path of `cleaned_moviedb.xlsx`.

### Dashboard visuals

The Power BI report was designed around the following visuals:

- **Popularity Leaderboard** — Bar chart of top movies by TMDB popularity score.
- **Genre Distribution** — Bar/pie chart showing how many movies belong to each genre.
- **Average Rating by Genre** — Clustered bar chart comparing `vote_average` across genres.
- **Movies Released by Year** — Line/bar chart showing the count of movies per release year.
- **Vote Count vs. Rating Scatter** — Scatter plot to explore the relationship between audience engagement and quality ratings.
- **Slicers / Filters** — Interactive filters for `genre`, `release_date` year, and `vote_average` range.

---

## 5. 🔍 Insights & Analysis

The following insights were gathered from the full analysis pipeline.

### 🎭 Genre Landscape

- **Drama** is the most prevalent genre with **3,744 tagged entries**, followed by Comedy (3,031) and Action (2,686).
- **Thriller** (2,488) and **Adventure** (1,853) round out the top five.
- Despite being the loudest genre culturally, **Action** is only the 3rd most common — **Drama dominates** the catalog in sheer volume.
- Niche genres like **War** (308) and **History** (427) are significantly underrepresented, suggesting the dataset skews toward mainstream entertainment.

### ⭐ Ratings Distribution

- The overall **average rating** across all movies is approximately **6.4 / 10**, suggesting audiences tend to rate most movies slightly above average.
- Highly regarded classics dominate the top-rated list when filtered by a minimum vote threshold:
  - *The Shawshank Redemption* — 8.7 (20,911 votes)
  - *The Godfather* — 8.7 (15,614 votes)
  - *Schindler's List* — 8.6 (12,474 votes)
- **Vote count and rating show a weak positive correlation** — movies with more votes tend to trend toward a "regression to the mean" around 7.0–7.5, while extreme ratings (very high or very low) cluster among films with few votes.

### 🔥 Popularity vs. Rating — A Key Insight

- **Popularity ≠ Quality.** The most popular movie in the dataset, *Spider-Man: No Way Home* (popularity: 5,083), holds a strong 8.3 rating — but many other highly popular films have mediocre ratings (6.3–6.6), suggesting **marketing, franchise recognition, and recency drive TMDB popularity scores** more than critical reception.
- Several films in the top 10 by popularity had **fewer than 200 votes** (e.g., *No Exit*, *Kimi*, *The Commando*), indicating they were trending at the time of the data snapshot rather than having built lasting audiences.

### 📅 Release Year Trends

- The dataset is heavily weighted toward **recent releases**, with 2021 accounting for the most movies (714 entries), followed by 2018 (530), 2017 (510), and 2019 (500).
- 2022 data was partial at collection time (208 movies), and 2023/2024 entries are minimal (8 and 1 respectively), confirming this is a snapshot dataset rather than a continuously updated one.
- Older movies that appear in the dataset tend to have **very high vote counts and ratings**, because only the most well-known classics have accumulated enough audience attention to be indexed.

### 🌍 Language & Accessibility

- The dataset is **heavily English-language** (`en` is the dominant `original_language` code), though non-English titles such as *Dilwale Dulhania Le Jayenge* (Bollywood), *Your Name* (Japanese anime), and *The Good, the Bad and the Ugly* (Italian) appear prominently in top-rated lists.
- This skew should be noted when drawing conclusions — the dataset represents TMDB's catalog, which is more Western-centric by user contribution volume.

### 🧹 Data Quality Notes

- The raw dataset was largely clean with **very few null values** (1–2 per column out of 9,828 rows, <0.02% missing rate), making it an excellent beginner-to-intermediate dataset.
- The most significant data quality issue was **structural** — the `genre` column encoding multiple values in a single comma-separated string, which required the explode transformation before any genre-level analysis was valid.

---

## 🛠️ Tools & Technologies

| Tool | Purpose |
|---|---|
| **Kaggle** | Dataset source and download |
| **Microsoft Excel** | Initial data exploration and profiling |
| **Python 3** | Data cleaning and transformation |
| **pandas** | DataFrame manipulation, null handling, type casting |
| **numpy** | Numerical support (rounding, median imputation) |
| **Power BI Desktop** | Interactive dashboard and final visualization |

---

## 📦 Requirements

To run the Python cleaning script:

```
Python 3.7+
pandas
numpy
```

Install dependencies:

```bash
pip install pandas numpy
```

---

## 🚀 How to Reproduce

1. Download `rawmoviedb.csv` from Kaggle and place it in the project root.
2. Run the cleaning script:
   ```bash
   python app.py
   ```
3. The output file `cleaned_moviedb.csv` will be generated in the same directory.
4. Open `NetflixDashboard.pbix` in Power BI Desktop.
5. Update the data source path to point to `cleaned_moviedb.xlsx` (or the CSV output).
6. Refresh the dataset and explore the dashboard.

---

## 📌 Notes

- The `cleaned_moviedb.xlsx` file loaded into Power BI is the **exploded version** of the dataset — each row represents one movie-genre pair. This means a movie with 3 genres will appear 3 times. Aggregations like total movie count should account for this by using `DISTINCTCOUNT` on the `title` field in Power BI DAX measures.
- The TMDB popularity score is **not a rating** — it is a time-sensitive metric that reflects recent search activity, social mentions, and platform engagement. It should not be used as a proxy for movie quality.
