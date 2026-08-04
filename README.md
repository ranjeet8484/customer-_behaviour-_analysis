# Customer Shopping Behavior Dashboard (Streamlit)

An interactive Streamlit dashboard version of the Customer Shopping Behavior Analysis project — replicates the Power BI dashboard (KPIs, subscription split, revenue/sales by category and age group) plus deep-dive tabs for all 10 SQL business questions, computed live from the CSV with pandas.

## Files in this folder
- `app.py` — the Streamlit app (entry point)
- `requirements.txt` — Python dependencies
- `customer_shopping_behavior.csv` — the dataset (must sit next to `app.py`)

## Why your original attempt failed
Streamlit Cloud needs a `.py` script as the entry point — it can't run a `.ipynb` notebook directly. `app.py` above is that entry point; it contains the same cleaning/analysis logic as your notebook, rewritten as a Streamlit app.

## Run locally first (recommended)
```bash
pip install -r requirements.txt
streamlit run app.py
```
It should open at `http://localhost:8501`.

## Deploy to Streamlit Community Cloud (free)
1. **Create a GitHub repo** (e.g. `customer-shopping-behavior-dashboard`) and push these three files to the repo root:
   ```bash
   git init
   git add app.py requirements.txt customer_shopping_behavior.csv
   git commit -m "Streamlit dashboard for customer shopping behavior"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   ```
2. Go to **https://share.streamlit.io** and sign in with GitHub.
3. Click **"New app"** → select your repo, branch `main`, and set **Main file path** to `app.py`.
4. Click **Deploy**. Streamlit Cloud installs `requirements.txt` automatically and launches the app.
5. You'll get a public URL like `https://<your-app-name>.streamlit.app` you can share or link on your resume/GitHub profile.

### Common deployment errors and fixes
| Error | Fix |
|---|---|
| `FileNotFoundError: customer_shopping_behavior.csv` | Make sure the CSV is committed to the repo in the **same folder** as `app.py` (not `.gitignore`'d). GitHub free repos support files up to 25 MB, this CSV is ~400 KB, so it's fine to commit directly. |
| "Main module does not exist" | In the Streamlit Cloud app settings, double check **Main file path** is exactly `app.py`. |
| `ModuleNotFoundError: plotly` | Confirm `requirements.txt` is in the repo root and lists `plotly`. |

## Notes on the data pipeline
`app.py` reproduces the cleaning steps from your notebook:
- Column names standardized to snake_case
- Missing `review_rating` values filled with the median rating per category
- `age_group` engineered via binning (Young Adult / Adult / Middle-Aged / Senior)
- `customer_segment` engineered (New / Returning / Loyal) using the same thresholds as your SQL `Q7`

All 10 SQL business questions from `Customer-Shopping-Behavior-sql_queries.sql` are reproduced as interactive tabs using pandas instead of a live MySQL connection — this keeps the deployed app self-contained (no database server needed on Streamlit Cloud).
