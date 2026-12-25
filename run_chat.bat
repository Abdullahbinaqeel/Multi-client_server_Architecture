@echo off
rem ONE LAPTOP: starts everything and opens two terminal chat windows.
cd /d "%~dp0"
call "%~dp0run_server.bat"
start "Client 1" cmd /k python client.py
start "Client 2" cmd /k python client.py
