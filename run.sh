#!/bin/bash
echo "============================================"
echo " St Mark Vocational Secondary School App"
echo "============================================"
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt
echo ""
echo "Starting the application..."
echo ""
echo "Open your browser at: http://localhost:5000"
echo "Admin panel at:       http://localhost:5000/stmarkadmin"
echo "Admin password:       StMark@Admin2024!"
echo ""
python app.py
