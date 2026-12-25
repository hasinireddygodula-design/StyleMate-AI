# StyleMate AI — Personal Fashion Recommendation Website

A responsive full-stack starter project for a personal styling website for men and women.

## Features included
- Login and signup with password hashing
- Personal details: name, date of birth, gender and age
- Manual body-shape selection: Hourglass, Pear, Apple, Rectangle, Inverted triangle, or Not sure
- Optional photo upload (JPG, JPEG, PNG or WEBP; max 5 MB)
- Style, occasion and colour preferences
- Personalised outfit inspiration cards with pictures, similar-shopping links and image-search links
- SQLite database and Flask API
- Responsive layout for desktop and mobile

## Important prototype note
The optional photo is uploaded and stored locally, but this starter version does **not** automatically detect body shape from the photo. Manual body-shape selection is always available and is used by the profile/recommendation flow. The recommendation engine is a simple preference-matching prototype, not a trained AI model. Product links open retailer/category searches; exact products, prices and stock are not guaranteed.

## Run on Windows
1. Install Python 3.10 or newer.
2. Extract the ZIP file.
3. Open the extracted `StyleMate_AI` folder in VS Code.
4. Open the VS Code terminal and run:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

5. Open **http://127.0.0.1:5000** in your browser.
6. Create an account and follow the steps.

If PowerShell blocks activation, run this once in the terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```
Then activate the virtual environment again.

## Project structure
```text
StyleMate_AI/
├── app.py
├── requirements.txt
├── README.md
├── stylemate.db       # created automatically on first run
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── app.js
└── uploads/            # uploaded profile photos are stored here
```

## Before public deployment
- Set a strong random `SECRET_KEY` environment variable.
- Use HTTPS and secure cookie settings.
- Add CSRF protection, rate limiting, email verification and password reset.
- Add a privacy notice, consent and a way to delete uploaded photos/account data.
- Replace the demo recommendation catalogue with verified products and retailer affiliate links.
- Implement and test image analysis only with clear user consent and manual correction.
