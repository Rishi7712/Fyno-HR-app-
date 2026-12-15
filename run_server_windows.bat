@echo off
rem Run the Fyno HR app on a Windows server/PC so colleagues can open it from their browsers.
rem Colleagues open  http://THIS-COMPUTER-NAME:5050  (or the IP address). Allow port 5050 in Windows Firewall:
rem   netsh advfirewall firewall add rule name="Fyno HR" dir=in action=allow protocol=TCP localport=5050
set HOST=0.0.0.0
set NO_BROWSER=1
call "%~dp0run_windows.bat"
