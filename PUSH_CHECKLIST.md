# Push Checklist (Sujit personally)
1. Unzip into ~/Downloads/github/european-delivery-strategy-real-core
2. Personally rebuild: pip install -r requirements.txt; python download_data.py;
   python build_warehouse.py; python run_queries.py; python analysis.py;
   python make_deliverables.py; python verify.py
3. Rehearse INTERVIEW_DEFENSE.md out loud, especially sampling caveat and modeled labels.
4. Visual QA dashboard/index.html and deck PDF desktop + mobile.
5. git init -b main; git add .; git commit -m "European delivery strategy real core"
   Confirm data/ and warehouse.db are NOT staged (git status).
6. gh repo create adhikarisujit01/european-delivery-strategy-real-core --public --source=. --remote=origin --push
7. Verify repo public, README renders, no raw data, CI green.
8. Then add proof line from PORTFOLIO_COPY.md to Uber packet / portfolio / LinkedIn Featured.
