#  Netflix Movie and TV Shows Analysis Project

A full end-to-end data analytics project covering data acquisition, exploratory analysis in Excel, data cleaning in Python, and interactive visualization in Power BI - using a real-world movie dataset sourced from Kaggle.

---

##  Project Structure

```
movie-analysis-project/
│
├── rawmoviedb.csv          # Raw dataset downloaded from Kaggle
├── cleaned_moviedb.xlsx    # Cleaned and transformed dataset (output of app.py)
├── app.py                  # Python data cleaning script
├──NetflixDashboard.pbix    # Power BI dashboard file
└── Dashboard.png   
```

---

##  Project Workflow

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

## 1. Data Acquisition 

The dataset was sourced from **Kaggle**

**Dataset overview:**

| Property | Details |
|---|---|
| Source | Kaggle - Netflix Movies and TV Shows Data Analysis |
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

## 2. Quick Exploration - Excel

Before writing any code, a preliminary exploratory analysis was done in **Microsoft Excel** on the raw CSV file to get an intuitive feel for the data.

### What was checked in Excel:

- **Row and column counts** - Confirmed 9,828 rows and 9 columns.
- **Data types** - Noted that `Vote_Average` was stored as text (mixed with numeric values), and `Release_Date` was a plain string rather than an Excel date.
- **Missing values** - Used filters to spot blanks across columns. Found sparse nulls scattered across several fields (1–2 nulls per column), with `Poster_Url` having the most (2 nulls).
- **Genre column format** - Identified that `Genre` held multiple values in a single comma-separated cell (e.g., `"Action, Adventure, Science Fiction"`), which would need to be exploded for proper analysis.
- **Distribution sense-check** - Scrolled through `Popularity` scores to notice a heavily skewed distribution, with most movies scoring between 13–35 but extreme outliers like Spider-Man: No Way Home at 5,083.
- **Language variety** - Filtered `Original_Language` to see that the dataset spans dozens of languages, with English (`en`) dominating.

### Key raw data issues identified in Excel:

1. `Vote_Average` column is typed as `object` (string) - not numeric, cannot be used in calculations as-is.
2. `Release_Date` is a plain string - needs parsing to a proper date format.
3. `Genre` is a multi-value field in one cell - needs splitting and exploding.
4. Columns like `Overview`, `Original_Language`, and `Poster_Url` are not useful for quantitative analysis.
5. Null values are present across several columns and need to be handled.

---

## 3. Data Cleaning - Python (`app.py`)

After the initial exploration in Excel, all cleaning and transformation was performed in **Python** using the `pandas` library.


### Cleaning steps explained

#### Step 1 - Initial inspection
```python
print(df.info())
print(df.isnull().sum())
print(df.columns)
```
Confirmed column names, data types, and null counts programmatically, matching what was observed in Excel.

#### Step 2 - Drop irrelevant columns
```python
df = df.drop(columns=['Overview', 'Original_Language', 'Poster_Url'])
```
Removed three columns that add no analytical value:
- `Overview` - long free text, not useful for aggregation or visualization.
- `Original_Language` - not the focus of this analysis.
- `Poster_Url` - just a URL string, irrelevant for numerical or categorical analysis.

#### Step 3 - Standardize column names
```python
df.columns = df.columns.str.replace(' ', '_').str.lower().str.strip()
```
Normalized all column headers to lowercase snake_case for consistency and easier programmatic access (e.g., `Release_Date` → `release_date`).

#### Step 4 - Parse and format dates
```python
df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
df['release_date'] = df['release_date'].dt.strftime('%Y-%m-%d')
```
Converted the `release_date` string column to a proper datetime object, then reformatted it as `YYYY-MM-DD` - an ISO 8601 standard format that Power BI parses correctly.

#### Step 5 - Fix numeric types
```python
df['vote_average'] = pd.to_numeric(df['vote_average'], errors='coerce')
df['popularity'] = df['popularity'].round(2)
```
Cast `vote_average` from string to float. Rounded `popularity` to 2 decimal places for cleaner display.

#### Step 6 - Fill missing values
```python
df['genre'] = df['genre'].fillna(df['genre'].mode()[0])
df['release_date'] = df['release_date'].fillna(df['release_date'].mode()[0])

cols_to_fill = ['popularity', 'vote_count', 'vote_average']
for col in cols_to_fill:
    df[col] = df[col].fillna(df[col].median())
```
- **Categorical columns** (`genre`, `release_date`): filled with the **mode** (most frequent value) to preserve the distribution.
- **Numerical columns** (`popularity`, `vote_count`, `vote_average`): filled with the **median** to avoid skewing caused by extreme outliers in the popularity distribution.

#### Step 7 - Explode multi-value Genre column
```python
df['genre'] = df['genre'].str.split(', ')
df_exploded = df.explode('genre')
df_exploded['genre'] = df_exploded['genre'].str.strip()
```
Split the comma-separated `genre` string into a Python list, then exploded it so each movie-genre pair gets its own row. This is essential for accurate genre-level aggregations in Power BI (a movie tagged `"Action, Adventure"` now contributes a count to both genres independently).

#### Step 8 - Export cleaned data
```python
df_exploded.to_csv('cleaned_moviedb.csv', encoding='utf-8-sig', index=False)
```
Saved the final cleaned and exploded dataset as a CSV with UTF-8 BOM encoding (`utf-8-sig`) - this ensures special characters (e.g., accented titles) render correctly when opened in Excel or Power BI.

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

## 4. Data Visualization - Power BI (`NetflixDashboard.pbix`)

The cleaned dataset was loaded into **Microsoft Power BI** to build an interactive dashboard for stakeholder-friendly exploration.

### How to open the dashboard

1. Download and install [Power BI Desktop](https://powerbi.microsoft.com/en-us/desktop/) (free).
2. Open `NetflixDashboard.pbix`.
3. If prompted to refresh the data source, point it to the local path of `cleaned_moviedb.xlsx`.

### Dashboard visuals
![Result](Dashboard.png)

The Power BI report was designed around the following visuals:

- **Genre Slicer** - Interactive tile-style filter listing all 19 genres (Action, Horror, Drama, etc.) plus a "Select all" option, allowing viewers to filter every visual on the page by genre.
- **Release Date Slicer** - A date range slider, letting users narrow down the data to a specific time period.
- **KPI Cards** - Four summary metrics displayed at the top: Total Movies (9.512K), Avg Rating (6.48), Avg Popularity (42.0), and Total Genre (19).
- **Movies by Genre** - Horizontal bar chart showing Drama leads with 3.7K movies, followed by Comedy (3.0K), Action (2.6K), and Thriller (2.4K).
- **Genre Share %** - Donut chart breaking down the percentage share of each genre.
- **Top 10 Highest Rated Movies by Vote Count** - Horizontal bar chart ranking the top 10 movies by average rating filtered by vote count.
- **Popularity Trend Over Time** - Line chart tracking average popularity score from 1902 to 2024.

---

## 5.  Insights & Analysis

The following insights were gathered from the full analysis pipeline.

###  Genre Landscape

- **Drama** is the most prevalent genre with **3,744 tagged entries**, followed by Comedy (3,031) and Action (2,686).
- **Thriller** (2,488) and **Adventure** (1,853) round out the top five.
- Despite being the loudest genre culturally, **Action** is only the 3rd most common - **Drama dominates** the catalog in sheer volume.
- Niche genres like **War** (308) and **History** (427) are significantly underrepresented, suggesting the dataset skews toward mainstream entertainment.

###  Ratings Distribution

- The overall **average rating** across all movies is approximately **6.4 / 10**, suggesting audiences tend to rate most movies slightly above average.
- Highly regarded modern blockbusters dominate the top 10 when filtered by highest vote count: The Dark Knight - 8.5, Inception - 8.4, Interstellar - 8.4
- Christopher Nolan dominates the list with 4 movies in the top 10 (The Dark Knight, Inception, Interstellar, The Dark Knight Rises)

###  Release Year Trends

- The dataset is heavily weighted toward **recent releases**, with 2021 accounting for the most movies (713 entries), followed by 2018 (529), 2017 (509), and 2019 (499).
- 2022 data was partial at collection time (209 movies), and 2023/2024 entries are minimal (8 and 1 respectively), confirming this is a snapshot dataset rather than a continuously updated one.
- Older movies that appear in the dataset tend to have **very high vote counts and ratings**, because only the most well-known classics have accumulated enough audience attention to be indexed.


---

##  Tools & Technologies

| Tool | Purpose |
|---|---|
| **Kaggle** | Dataset source and download |
| **Microsoft Excel** | Initial data exploration and profiling |
| **Python** | Data cleaning and transformation |
| **pandas** | DataFrame manipulation, null handling, type casting |
| **numpy** | Numerical support (rounding, median imputation) |
| **Power BI Desktop** | Interactive dashboard and final visualization |

---

## Author

Made by Rui Manalo · [LinkedIn](https://www.linkedin.com/in/rui-manalo-71350a376), [Portfolio](https://www.datascienceportfol.io/ruicourse3)
