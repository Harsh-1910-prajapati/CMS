"""Development entry point for the College Management System.

Usage:
    python run.py
Then open http://127.0.0.1:5000
"""
import os

from app import create_app

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('CMS_PORT', '5000'))
    debug = os.environ.get('CMS_DEBUG', '1') == '1'
    app.run(host='127.0.0.1', port=port, debug=debug, threaded=True)
