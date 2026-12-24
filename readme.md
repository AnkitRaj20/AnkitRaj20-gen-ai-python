
## Create virtual environment
# python -m venv .venv


## To activate venv in powershell
# .\.venv\Scripts\Activate.ps1


Upgrade pip (recommended)
python -m pip install --upgrade pip

✅ Step 6: Install packages

Example:

pip install flask

✅ Step 7: Save dependencies (best practice)
pip freeze > requirements.txt

✅ Step 8: Next time (how to reuse)

Activate again:

PowerShell:

.\.venv\Scripts\Activate.ps1

✅ Step 9: Deactivate (exit venv)
deactivate
