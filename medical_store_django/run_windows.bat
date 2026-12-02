@echo off
py -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt
py manage.py migrate
py manage.py runserver
pause
