@echo off
echo 检查通知表...
call venv\Scripts\activate.bat
python tests\check_notifications_table.py
pause
