# Sales Analyzer -- Streamlit App (Phase 5)

Interactive sales dashboard with PDF export, caching, and a path to
deploying it as a real shareable link.

## What's new in Phase 5

- **PDF report export.** Click "Generate PDF report" to get a downloadable
  summary: KPIs, charts, and breakdown tables, built with `reportlab`.
  Lives in `sales_analyzer/report.py` and reuses the same chart logic as
  the rest of the package -- no duplicated charting code.
- **Caching.** Loading + cleaning a file is wrapped in `@st.cache_data`,
  keyed on the file's actual bytes. Changing a filter (date range, region,
  category) no longer re-reads and re-cleans the file from scratch --
  only the cheap groupby step re-runs. Upload the same file twice and the
  second time is instant.
- **9 passing tests** in the Phase 3 package now, including 2 that verify
  the PDF report is valid (openable, right page count, right sections
  present/absent based on available columns).

## Run it

```bash
cd streamlit_app
pip install -r requirements.txt
streamlit run app.py
# Windows, if 'streamlit' isn't recognized:
python -m streamlit run app.py
```

## Deploying it for real (Streamlit Community Cloud -- free)

Running it locally only works while your machine is on and the terminal is
open. To get a real shareable link:

1. **Push this folder to a GitHub repo.** Create a new repo, add these
   files (`app.py`, `requirements.txt`, `sales_analyzer/`, `sample_data/`),
   commit, push. If you don't have git set up yet: `git init`,
   `git add .`, `git commit -m "sales analyzer app"`, then follow GitHub's
   instructions to create and push to a new repo.
2. **Go to** [share.streamlit.io](https://share.streamlit.io) **and sign
   in with GitHub.**
3. **Click "New app"**, pick your repo/branch, and set the main file path
   to `streamlit_app/app.py` (or just `app.py` if that's your repo root).
4. **Deploy.** First build takes a couple of minutes while it installs
   `requirements.txt`. You'll get a public URL like
   `yourname-sales-analyzer.streamlit.app`.
5. **Every future `git push` to that branch redeploys automatically.**

A few things to know before sharing the link publicly:
- Anyone with the URL can upload files to it. Don't deploy it with
  anything sensitive in `sample_data/` if the repo is public.
- Free tier apps sleep after inactivity and wake on the next visit (a
  ~30 second delay), which is normal.

## Structure

```
streamlit_app/
    app.py                       # UI + caching + PDF export trigger
    sales_analyzer/
        report.py                # NEW: PDF report builder
        ... (unchanged from Phase 3/4)
    sample_data/sales_data.csv
    requirements.txt
```

## What's next

At this point you have: a script (Phase 1), a notebook for exploration
(Phase 2), a tested reusable module (Phase 3), an interactive app (Phase
4), and export + caching + a deployment path (Phase 5). Reasonable next
steps if you want to keep going:

- Swap the static charts for `plotly` so users can hover/zoom in the app
- Add authentication if you deploy it somewhere the data shouldn't be public
- Add a second file uploader for month-over-month or year-over-year comparison
- Package `sales_analyzer` properly with a `pyproject.toml` so it's
  `pip install`-able instead of copy-pasted between projects
