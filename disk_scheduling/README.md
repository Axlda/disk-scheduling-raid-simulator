Disk scheduling algos

## Running the project UI on Windows

### First-time setup

Clone the repository, open the project folder in VS Code, and run these
commands in the PowerShell terminal.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Start the UI

Once `app.py` is available, run this from the project folder.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed in the terminal. Keep the terminal running
while using the app. Press Ctrl+C to stop it.
