"""Entrypoint untuk Vercel Python Runtime.

Vercel mencari instance FastAPI bernama `app` di file main.py/app.py/index.py
di root project. File ini hanya re-export app yang sudah didefinisikan di
running_coach/api/main.py, supaya struktur folder project tidak perlu diubah.
"""
from running_coach.api.main import app
