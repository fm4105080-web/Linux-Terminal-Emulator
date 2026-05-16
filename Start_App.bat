@echo off
cd /d "%~dp0"
echo Starting Linux Simulator...
:: بنجرب نشغل باستخدام محرك py
start "" py app.py
:: استنى 5 ثواني عشان نضمن ان السيرفر قام
timeout /t 5
start "" http://127.0.0.1:5000
exit