"""Ponto de entrada da aplicação.

Desenvolvimento:   python run.py   (ou: flask --app run run --debug)
PythonAnywhere:    o arquivo WSGI importa `app` deste módulo (veja o README).
"""
import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "1") == "1")
