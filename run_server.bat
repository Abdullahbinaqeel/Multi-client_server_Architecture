@echo off
rem MAIN LAPTOP: starts the chat server and the web page.
rem The page opens in your browser. Phones and laptops can open the same link.
cd /d "%~dp0"
echo 1 = without thread pool
echo 2 = with thread pool
set choice=1
set /p choice=Type 1 or 2 and press Enter: 
set mode=threads
if "%choice%"=="2" set mode=pool
start "Chat Server" cmd /k python server.py %mode%
ping -n 3 127.0.0.1 >nul
start "Web Page" cmd /k python web_server.py
