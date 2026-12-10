@echo off
cd /d "%~dp0"
echo Membuka Sobat Pengadaan Studio (Streamlit)...
python -m streamlit run app.py
if errorlevel 1 (
  echo Mencoba dengan py -3...
  py -3 -m streamlit run app.py
)
pause
