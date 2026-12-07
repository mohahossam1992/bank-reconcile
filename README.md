# Bank Reconcile

An English/Arabic review tool for accountants comparing bank transactions and general-ledger exports. Initial prototype prepared for Mohamed Hossam. No public adoption or eligibility for any sponsorship program is claimed.

## Run locally (Windows / macOS / Linux)
Install Python 3.10 or later. Extract this folder, open a terminal inside it, then run:

```sh
python -m venv .venv
```
Windows PowerShell: `.venv\Scripts\Activate.ps1`

macOS/Linux: `source .venv/bin/activate`

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local address printed in your terminal. Upload the two synthetic CSVs in examples to try it.

## Input format
One account and one currency per run. CSV must be UTF-8. XLSX reads the first sheet. Headers: `id,date,amount,reference`. Reference is optional. IDs must be nonempty and unique per file. Dates must be YYYY-MM-DD text; format Excel date columns as text before export. Amounts use a decimal point without thousands separators, at most two decimal places. Receipts are positive and payments negative on BOTH sides. Convert ledger debit/credit columns into this same bank-account movement convention first. Opening and closing balances are not transaction rows.

## Matching rules
Exact signed decimal amounts; configurable calendar-day tolerance. First pass requires equal nonempty references; second pass allows missing references. Conflicting nonempty references never match. A match is proposed only if each row has exactly one candidate on the other side in that pass. Repeated amounts remain for manual review where ambiguous. Every input row appears exactly once in the output, either in one matched pair or in one review row.

## Limits and privacy
This is a transaction review aid, not a completed bank reconciliation or accounting opinion. It does not post entries, verify statement completeness, reconcile opening/closing balances, or handle grouped/partial payments, foreign exchange or fuzzy matching. Zero-value rows are allowed. Blank or malformed rows reject the file. Candidate search is quadratic; use small files (a few thousand rows) for this prototype. Currency tolerances are not used. Review all matches and exceptions before taking action.

The code makes no external API calls. Streamlit runs a local web server by default; remote deployment processes files on that server. Do not upload real client data to a public demo or Git repository. No uploaded files are deliberately written to disk by this app.

## Validation
`python -m unittest discover -s tests -v`

Core matching tests and syntax compilation are included. The interactive interface needs a local smoke test after dependencies are installed. Dependencies are ranges, not a reproducible lockfile.

## Contribute
See CONTRIBUTING.md. Synthetic fixtures only. All contributions and usage evidence must be authentic.

## License
MIT; see LICENSE.
