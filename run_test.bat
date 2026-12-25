@echo off
rem Runs the speed test and draws the graphs. Close any chat server first.
cd /d "%~dp0"
python -c "import matplotlib" 2>nul || python -m pip install matplotlib
python benchmark.py && python plot.py
pause
