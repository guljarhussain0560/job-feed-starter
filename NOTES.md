**What broke:**
- `normalize_city` used case-sensitive alias lookup; `min_years` took `nums[-1]` instead of `min(nums)`.
- `dedupe` keyed on raw `(company, title, city)` without normalizing case or city aliases.
- Data paired `"Senior Software Engineer"` with `"0-2 yrs"`/`"Fresher"`, leaking senior roles into fresher results.
**What changed:**
- Fixed `normalize_city`, `min_years`, and `dedupe` in `jobfeed/feed.py` (tests untouched).
- Added `search()` (newest-first, senior-title filter for `fresher_only=True`, `city="all"/"any"`, `difflib` fuzzy fallback) and `GET /jobs` via FastAPI in `app.py`.
**What was thrown away / omitted:**
- Skipped external fuzzy-search dependencies and frontend UI (Backend track).