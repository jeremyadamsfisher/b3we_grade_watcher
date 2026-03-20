import requests
import re
import uvicorn
import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

URL = "https://sokogakuen.org/grades26wi.html"

def get_status():
    try:
        response = requests.get(URL, timeout=15)
        response.raise_for_status()
        
        # Strip HTML to plain text
        clean_text = re.sub(r"<.*?>", "|", response.text)
        
        # Find all Rustigan entries; B3WE is the last one in the file
        matches = re.findall(r"Rustigan.*?\|([^|]+)\|", clean_text, re.IGNORECASE | re.DOTALL)
        
        if matches:
            # Clean the last match: remove parens and spaces
            grade_cell = matches[-1].strip().replace("&nbsp;", "").replace(")", "").strip()
            # If there's a number, grades are out
            if any(char.isdigit() for char in grade_cell):
                return True
        return False
    except Exception:
        return False

@app.get("/", response_class=HTMLResponse)
def index():
    released = get_status()
    
    # Logic for the box appearance
    bg_color = "#238636" if released else "#161b22"
    text_color = "white" if released else "#484f58"
    label = "GRADES RELEASED" if released else "Waiting for B3WE..."
    border = "none" if released else "1px solid #30363d"

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>B3WE Status</title>
        <meta http-equiv="refresh" content="900"> <style>
            body {{ 
                margin: 0; background: #0d1117; display: flex; 
                align-items: center; justify-content: center; height: 100vh; 
                font-family: sans-serif; 
            }}
            .box {{ 
                width: 300px; height: 200px; display: flex; 
                align-items: center; justify-content: center; border-radius: 20px; 
                font-weight: bold; font-size: 1.5rem; text-align: center;
                background: {bg_color}; color: {text_color}; border: {border};
            }}
        </style>
    </head>
    <body>
        <div class="box">{label}</div>
    </body>
    </html>
    """

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)