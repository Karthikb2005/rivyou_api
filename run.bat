@echo off
echo ============================================
echo    RIVYOU PRODUCT SEARCH API - SETUP
echo ============================================
echo.

call .venv\Scripts\activate

echo [1/4] Installing dependencies...
pip install -r requirements.txt -q
echo Done!
echo.

echo [2/4] Running migrations...
python manage.py makemigrations
python manage.py migrate
echo Done!
echo.

echo [3/4] Loading product data from CSV...
python manage.py load_products --csv products_data.csv
echo Done!
echo.

echo ============================================
echo    STARTING SERVER
echo ============================================
echo.
echo Server running at: http://127.0.0.1:8000/
echo.
echo To test the API, open a NEW terminal and run:
echo    python test_api.py
echo.
echo To run unit tests:
echo    python manage.py test products
echo.
echo Press Ctrl+C to stop the server.
echo ============================================
echo.
python manage.py runserver
