# FocusDesk — Desktop Streamlit Workspace

A clean, desktop-first Streamlit application built to demonstrate modular architecture, restrained UI design, and instant deployment on Streamlit Community Cloud.

> **Note:** Uses synthetic demo data stored in `st.session_state`. Refreshing the browser resets changes unless connected to an external database.

## Local Setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
