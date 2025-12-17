#!/bin/bash
# Navigate to the directory containing this script
cd "$(dirname "$0")"

# Path to streamlit executable found in environment
STREAMLIT_PATH="/opt/anaconda3/bin/streamlit"

# Run the app
echo "Starting Excel Deduplication Tool..."
"$STREAMLIT_PATH" run app.py

# Keep terminal open if it crashes to see errors
read -p "Press any key to close..."
