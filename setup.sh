#!/bin/bash
echo "Setting up AI Digital Asset Manager..."

cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

echo "Setup complete! To run the backend:"
echo "cd backend"
echo "source venv/bin/activate"
echo "python main.py"
echo ""
echo "Then open frontend/index.html in your browser."
