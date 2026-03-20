import requests
import re
import uvicorn
import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

URL = "https://sokogakuen.org/grades26wi.html"

@app.get("/", response_class=HTMLResponse)
def index():
    released = True
    
    # UI Logic
    bg_color = "#238636" if released else "#161b22"
    text_color = "white" if released else "#8b949e"
    label = "GRADES RELEASED" if released else "Waiting for B3WE..."
    border = "none" if released else "1px solid #30363d"

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>B3WE Status</title>
        <meta http-equiv="refresh" content="900">
        <style>
            body {{ 
                margin: 0; background: #0d1117; display: flex; 
                flex-direction: column; align-items: center; 
                justify-content: center; height: 100vh; 
                font-family: -apple-system, sans-serif; 
            }}
            .box {{ 
                width: 320px; height: 180px; display: flex; 
                align-items: center; justify-content: center; border-radius: 16px; 
                font-weight: bold; font-size: 1.4rem; text-align: center;
                background: {bg_color}; color: {text_color}; border: {border};
                margin-bottom: 20px;
            }}
            .btn {{
                padding: 12px 24px;
                background: #21262d;
                color: #c9d1d9;
                text-decoration: none;
                border-radius: 6px;
                border: 1px solid #30363d;
                font-size: 0.9rem;
                transition: background 0.2s;
            }}
            .btn:hover {{
                background: #30363d;
            }}
        </style>
    </head>
    <body>
        <div class="box">{label}</div>
        <a href="{URL}" class="btn" target="_blank">Open Soko Gakuen Site</a>
    </body>
    </html>
    """

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)