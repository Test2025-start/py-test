@echo off
chcp 65001 >nul
echo ====================================
echo Starting LineageWeb Application
echo ====================================
echo.
echo This will start the Streamlit web interface.
echo Please wait...
echo.

:: Run the application using Python
D:\App\pycharm\python-3.13.2\python.exe -m streamlit run tools\lineage\lineage_web_app.py --server.port 8501 --server.address 0.0.0.0

pause
