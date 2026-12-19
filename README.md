# IAM Login Anomaly Detection

A small identity-and-access-management (IAM) security analytics project that
uses **Isolation Forest** to flag unusual login activity. An optional
**Google Gemini** integration explains flagged events and suggests
investigation steps. A Streamlit dashboard lets you inspect the dataset.

> A flagged event is a lead for investigation, not proof of compromise.
> Validate findings against your identity provider's sign-in and audit logs.

## Project structure

```text
iam_anomaly_detection_project/
├── app.py                    # Streamlit dashboard
├── anomaly_detector.py       # Isolation Forest model
├── gemini_analyzer.py        # Optional Gemini explanations
├── gemini_test.py            # Gemini connectivity test
├── list_models.py            # List available Gemini models
├── login_anomaly_dataset.csv # Sample login telemetry
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Dataset fields

| Field | Meaning |
|---|---|
| `login_hour` | Hour of login, 0–23 |
| `failed_attempts` | Failed authentication attempts associated with the event |
| `location_change` | 1 if the location differs from the baseline; otherwise 0 |
| `unknown_device` | 1 if the device is unrecognized; otherwise 0 |
| `session_duration` | Session duration in minutes |

The sample dataset contains 20 rows. The model uses the five numeric features
above and, with `contamination=0.25` and `random_state=42`, is configured to
flag approximately 25% of records as anomalies.

## Run on Windows (PowerShell)

Open PowerShell in this project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Run the command-line detector:

```powershell
python anomaly_detector.py
```

Run the Streamlit dashboard:

```powershell
python -m streamlit run app.py
```

## Optional Gemini setup

The machine-learning detector and dashboard work without a Gemini API key.
To enable AI explanations, create your own key through Google AI Studio and
set it in the current PowerShell session:

```powershell
$env:GEMINI_API_KEY="YOUR_NEW_API_KEY"
$env:GEMINI_MODEL="gemini-3.5-flash-lite"
python gemini_test.py
```

Do not paste your API key into Python files, README files, screenshots, or
Git commits. `.env` and Streamlit secrets are ignored by Git. If you choose
to use a local `.env` file, copy `.env.example` to `.env` and load it with
`python-dotenv` (never commit `.env`).

## Push to GitHub

1. Create a **new empty repository** on GitHub (do not initialize it with a
   README, license, or `.gitignore`).
2. In PowerShell, change directory to this project folder.
3. Run:

```powershell
git init
git add .
git status
git commit -m "Add IAM login anomaly detection project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your repository's HTTPS URL. If Git asks you to
authenticate, complete the browser sign-in flow.

### Before pushing

```powershell
git status
git check-ignore .env
```

Confirm no API key, `.env`, virtual environment, or personal/company data is
staged. Only use synthetic or approved-to-share data in a public repository.
