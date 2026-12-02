# Trillionaire POS Data Transformation

## Files
- `main.py`: Fake Trillionaire source API (REST + SOAP), port 5000.
- `ingestion.py`: Retrieves items through REST and orders through SOAP.
- `models.py`: Unified SQLAlchemy model with `sku_id` stored as a String.
- `etl_core.py`: Normalizes data and prefixes SKU values with `SPTBG-`.
- `unified_app.py`: Unified API and ETL trigger, port 8080.
- `reflection.md`: Assignment reflection.

## Setup
Use Python 3.12 if possible because Spyne may have compatibility issues with Python 3.13.

In PowerShell, from this project folder:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If activation is blocked:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Run and test the source API
PowerShell window 1:
```powershell
python .\main.py
```
Keep it running.

PowerShell window 2:
```powershell
.\.venv\Scripts\Activate.ps1
curl.exe http://127.0.0.1:5000/items
curl.exe http://127.0.0.1:5000/orders
```

## Run the unified API
In PowerShell window 2:
```powershell
python .\unified_app.py
```
It listens on port 8080.

PowerShell window 3:
```powershell
.\.venv\Scripts\Activate.ps1
curl.exe -X POST http://127.0.0.1:8080/api/unified/trigger-etl
curl.exe "http://127.0.0.1:8080/api/unified/records?source_type=items"
curl.exe "http://127.0.0.1:8080/api/unified/records?source_type=orders"
```
Check that both item and order records show values such as `"SPTBG-1"` and `"SPTBG-74"`.

## Database schema changes
If an old database exists from a previous run, stop the unified API and remove the old SQLite database before restarting:
```powershell
Remove-Item .\instance\unified_pos.db -ErrorAction SilentlyContinue
Remove-Item .\unified_pos.db -ErrorAction SilentlyContinue
```
Then restart `unified_app.py` and trigger the ETL again.

## GitHub
Create a repository named `UNIFIED-API-POS-DATA-TRANSFORMATION`, then run:
```powershell
git init
git add main.py ingestion.py models.py etl_core.py unified_app.py requirements.txt README.md reflection.md
git commit -m "Complete unified POS ETL SKU transformation"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/UNIFIED-API-POS-DATA-TRANSFORMATION.git
git push -u origin main
```
Replace `YOUR-USERNAME` with your GitHub username.
