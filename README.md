# IMDB Database Project

## How to run

1. Start the database (see docker_setup.md)
2. Install dependencies: pip3 install -r requirements.txt
3. Put the 3 TSV files in the project folder
4. Load the data: python3 ingest.py
5. Run the queries: python3 queries.py
6. Start the web app: python3 frontend/app.py
   Then open http://127.0.0.1:5000 in your browser
