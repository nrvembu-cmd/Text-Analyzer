# LexiLab — Text Document & Vocabulary Analyzer

A futuristic dark-themed Flask web app for analyzing uploaded .txt documents.

## Features
- Upload .txt files up to 2 MB
- Count characters, words, sentences and unique words
- View the 10 most frequent words
- Search for any word and view its frequency
- Download a CSV report with all word frequencies
- Responsive interface with a futuristic visual style

## Render deployment
- Runtime: Python 3
- Build: `pip install -r requirements.txt`
- Start: `gunicorn app:app`
