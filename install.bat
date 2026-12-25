@echo off
rem RUN THIS FIRST, once on the main laptop. It needs the internet.
rem It installs everything the project needs: Python and matplotlib.
cd /d "%~dp0"

echo [1/3] Checking Python...
python -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul && goto packages

echo Python 3.9 or newer was not found. Installing Python 3.11...
winget install -e --id Python.Python.3.11 --source winget --accept-source-agreements --accept-package-agreements --override "/passive PrependPath=1"
rem Let this window find the new Python without a restart
set "PATH=%LocalAppData%\Programs\Python\Python311;%PATH%"
python --version >nul 2>nul || goto nopython

:packages
python --version
echo.
echo [2/3] Installing the packages in requirements.txt. This can take a few minutes...
python -m pip install --disable-pip-version-check -r requirements.txt || goto nopackages

echo.
echo [3/3] Checking that everything works...
python -c "import matplotlib.pyplot, server, web_server; print('matplotlib', matplotlib.__version__, 'is ready')" || goto nopackages
echo.
echo ALL DONE. Now double-click run_server.bat to start the chat.
pause
exit /b 0

:nopython
echo.
echo Python could not be installed automatically.
echo Get it from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
echo Then run this file again.
pause
exit /b 1

:nopackages
echo.
echo Something went wrong. Check your internet, then run this file again.
pause
exit /b 1
