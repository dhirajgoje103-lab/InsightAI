# ✨ InsightAI — AI-Powered Data Analysis Web Application

**InsightAI** is a modern, professional, dark-themed business intelligence and data analytics web dashboard built with **Python**, **Streamlit**, **Pandas**, and **Plotly**, with native integration for **Google Gemini API**.

---

## 🌟 Key Features

1. **Multi-Format Ingestion**: Upload any `.csv`, `.xlsx`, or `.xls` file, or explore immediately using the built-in **E-Commerce Demo Dataset**.
2. **Interactive Dataset Preview**:
   - Filter rows (`Head`, `Tail`, `Random Sample`) and customize row limits.
   - Dynamic column selector and one-click filtered CSV export.
3. **Data Health & Quality Inspector**:
   - High-impact KPI cards for Total Rows, Attributes, Missing Cells, and Duplicate Records.
   - Column-level memory profile, data type breakdown, and duplicate row viewer.
   - Missing value distribution charts.
4. **Automated Statistical Summaries**:
   - Comprehensive numerical distribution table (Mean, Std, Median, Min, Max, Skewness, Kurtosis, IQR).
   - Categorical summary (Unique count, Mode frequency, Dominance percentage, least common values).
   - Single-column deep dive with automatic histogram/density plots and value-count breakdowns.
5. **Interactive Visual Analytics Studio**:
   - Powered by **Plotly Dark**:
     - 🔥 **Correlation Heatmaps** with diverging color maps
     - 🔵 **Scatter & Bubble Plots** with dynamic color, size, and hover dimensions
     - 📊 **Grouped & Aggregated Bar Charts** (Sum, Mean, Median, Count)
     - 📈 **Time-Series / Line Charts** with series breakdown
     - 📉 **Histograms & Density Curves** with customizable bins and marginal box/violin plots
     - 📦 **Box & Outlier Plots** for category group distributions
     - 🍩 **Pie / Donut Charts** for categorical share and value sums
6. **Heuristic Trend & Pattern Detection Engine**:
   - Automatically detects strong positive and inverse linear correlations ($|r| \ge 0.65$).
   - Flags severe outliers using the Interquartile Range (IQR) method.
   - Identifies distribution skewness and long-tail variables.
   - Alerts on dominant category imbalance ($>75\%$ dominance).
   - Signals high-missingness columns and dataset redundancy.
7. **AI-Powered Insights & Gemini Copilot**:
   - **Mode A (Out-of-the-Box)**: Automated algorithmic executive intelligence report (Strategic Summary, Strengths, Vulnerabilities, Action Roadmap) without requiring an API key.
   - **Mode B (Live Gemini AI)**: Enter your Google Gemini API key to unlock natural language conversational Q&A and AI-generated executive briefings powered by `gemini-1.5-flash`, `gemini-1.5-pro`, or `gemini-2.0-flash`.

---

## 📁 Project Structure

```text
InsightAI/
│
├── app.py                  # Main Streamlit web application
├── requirements.txt        # Python package dependencies
├── sample_data.csv         # Realistic e-commerce sales demo dataset
├── run.bat                 # 1-Click launcher script for Windows
├── README.md               # Documentation and execution guide
└── .streamlit/
    └── config.toml         # Custom dark theme configuration
```

---

## 🚀 How to Run Locally on Windows

### Prerequisites
Make sure **Python 3.10+** is installed on your Windows machine. If you do not have Python installed yet:
1. Download Python from [python.org/downloads](https://www.python.org/downloads/)
2. ⚠️ **Important:** During installation, check the box: **"Add Python to PATH"**.

---

### Option 1: 1-Click Launch (Easiest)
Navigate to the `InsightAI` folder and simply **double-click** `run.bat`.  
The batch script will:
- Check for Python
- Install all required libraries from `requirements.txt`
- Launch the Streamlit application in your default web browser at `http://localhost:8501`

---

### Option 2: Run via Terminal / Command Prompt / PowerShell

1. **Open PowerShell or Command Prompt** and navigate to the project directory:
   ```powershell
   cd "C:\Users\Lenovo\.gemini\antigravity\scratch\InsightAI"
   ```

2. **(Optional but recommended) Create and activate a virtual environment**:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install the required packages**:
   ```powershell
   pip install -r requirements.txt
   ```

4. **Launch the application**:
   ```powershell
   streamlit run app.py
   ```

5. The dashboard will automatically open in your browser at:
   ```text
   http://localhost:8501
   ```

---

## 🔑 Activating Live Google Gemini AI (Optional)

1. Get a free API key from [Google AI Studio](https://aistudio.google.com).
2. Launch **InsightAI** and select **🤖 AI Insights & Copilot** from the sidebar navigation.
3. Open the **"🔑 Gemini API Settings"** dropdown at the top.
4. Paste your API key and select your preferred model (e.g. `gemini-1.5-flash`).
5. Ask any business question about your dataset in natural language to receive instant AI-driven answers!
