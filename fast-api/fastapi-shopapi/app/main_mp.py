# app/main_mp.py
# Punto de entrada estable para uvicorn/gunicorn: `uvicorn app.main_mp:app_mp`.
# La app en sí vive en la capa de presentación (Frameworks & Drivers).
from app.presentation.main_mp import app_mp  # noqa: F401
