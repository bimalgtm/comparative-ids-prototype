# Comparative IDS Prototype for Cloud Security

This prototype was built to support a dissertation comparing a **traditional intrusion detection approach** with an **AI-driven intrusion detection approach** in a cloud-security style workflow.

## What the prototype does

The prototype includes:

- a **traditional rule-based IDS module**
- an **AI-based IDS module** using a Random Forest model
- a **shared preprocessing pipeline**
- **comparative metrics** including accuracy, precision, recall, F1-score, and false positive rate
- a **Streamlit dashboard** for visual analysis
- a **sample benchmark-like dataset** so the project runs immediately without external downloads
- CSV report export for dissertation evidence and screenshots

## Project structure

```text
comparative_ids_prototype/
├── app.py
├── run_analysis.py
├── run_app.bat
├── requirements.txt
├── README.md
├── data/
│   └── sample_network_traffic.csv
├── models/
├── reports/
├── src/
│   ├── config.py
│   ├── data_utils.py
│   ├── traditional_ids.py
│   ├── ml_detector.py
│   ├── evaluator.py
│   ├── reporting.py
│   └── pipeline.py
└── tests/
    └── test_smoke.py
```

## Required Python version

Python **3.9+** is recommended.

## Step-by-step setup on Windows using VS Code

### 1. Extract the ZIP file
Extract the project folder anywhere you want, for example:

```text
C:\Users\YourName\Desktop\comparative_ids_prototype
```

### 2. Open the folder in VS Code
Open VS Code and choose **File > Open Folder**.

### 3. Open the terminal in VS Code
Use:

```text
Terminal > New Terminal
```

### 4. Create a virtual environment
Run:

```bash
python -m venv .venv
```

### 5. Activate the virtual environment
For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

For Command Prompt:

```cmd
.venv\Scripts\activate
```

### 6. Install the required packages
Run:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 7. Run the dashboard
Run:

```bash
python -m streamlit run app.py
```

A browser tab should open automatically. If it does not, copy the local URL shown in the terminal and open it manually.

## Quick one-click option on Windows

You can also double-click:

```text
run_app.bat
```

This installs dependencies and starts the Streamlit app.

## Optional command-line run

If you want a quick console result instead of the dashboard, run:

```bash
python run_analysis.py
```

This prints the main metrics in the terminal and saves a timestamped CSV report in the `reports` folder.

## Required columns for custom dataset upload

If you upload your own CSV in the dashboard, it must contain these columns exactly:

- duration
- src_bytes
- dst_bytes
- count
- srv_count
- serror_rate
- same_srv_rate
- dst_host_count
- dst_host_srv_count
- dst_host_same_src_port_rate
- label

Where:
- `label = 0` means benign traffic
- `label = 1` means attack traffic

## How the two approaches work

### Traditional IDS module
The traditional module uses transparent rules such as:
- high server error rate
- unusually high connection count
- abnormal service request count
- suspicious byte patterns
- repeated source-port reuse
- broad host-distribution patterns

This makes the model easy to explain during supervision or viva.

### AI-based IDS module
The AI module uses a Random Forest classifier trained on the selected features after preprocessing. It outputs:
- predicted class
- attack probability
- feature importance values

## Reports and outputs

The dashboard provides:
- a comparative metrics table
- AI feature importance chart
- sample predictions table
- downloadable CSV results

A timestamped CSV report is automatically saved in:

```text
reports/
```

## Recommended dissertation screenshots

Take screenshots of:
- the Streamlit dashboard home screen
- the comparative metrics table
- the AI feature importance chart
- the predictions table
- the generated reports folder

## Troubleshooting

### If `streamlit` is not recognized
Run:

```bash
python -m streamlit run app.py
```

### If package installation fails
Make sure your virtual environment is activated, then run:

```bash
python -m pip install -r requirements.txt
```

### If the model does not exist yet
That is normal on the first run. The prototype trains the AI model automatically and saves it in the `models` folder.

## Academic note

This prototype is intended for **controlled academic comparison** and not for direct enterprise deployment. It is deliberately designed to match the dissertation methodology: shared preprocessing, traditional detection path, AI detection path, metrics evaluation, and reporting.
