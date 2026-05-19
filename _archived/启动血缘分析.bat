@echo off
echo ====================================
echo LineageWeb Application Launcher
echo ====================================
echo.
echo Starting application, please wait...
echo After startup, visit: http://localhost:8501
echo.
D:\App\pycharm\python-3.13.2\python.exe -m streamlit run tools\lineage\lineage_web_app.py --server.port 8501 --server.address 0.0.0.0
pause