# Amazon Clone

A small Amazon-style storefront built with:

- Python + Flask backend
- SQLite SQL database
- HTML templates
- CSS frontend

## Run locally

Make sure Python 3 is installed and available from PowerShell. If `python` is not recognized, install it from [python.org](https://www.python.org/downloads/) and enable "Add Python to PATH" during installation.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Then open:

```text
http://127.0.0.1:5000
```

The database is created automatically at `amazon_clone.db` the first time the app starts.
