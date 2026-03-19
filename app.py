import requests
import re
import uvicorn
import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

URL = "https://sokogakuen.org/grades26wi.html"

def fetch_grade_status():
    try:
        response = requests.get(URL, timeout=15)
        response.raise_for_status()
        clean_text = re.sub(r"<.*?>", "|", response.text)
        
        # Finding all Rustigan sections; B3WE is the last one
        matches = re.findall(r"Rustigan.*?\|([^|]+)\|", clean_text, re.IGNORECASE | re.DOTALL)
        
        is_released = False
        raw_data = matches[-1].strip().replace("&nbsp;", "").replace(")", "").strip() if matches else ""
        
        # If the cell contains digits, grades are posted
        if any(char.isdigit() for char in raw_data):
            is_released = True
            
        return {"status": "success", "released": is_released, "data": raw_data}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/check-grades")
def check_endpoint():
    return fetch_grade_status()

@app.get("/", response_class=HTMLResponse)
def index():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>B3WE Grade Watcher</title>
        <style>
            body { font-family: system-ui; background: #0d1117; color: #c9d1d9; display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0; }
            .card { background: #161b22; padding: 3rem; border-radius: 1rem; border: 1px solid #30363d; text-align: center; width: 350px; }
            .status { margin: 2rem 0; padding: 1.2rem; border-radius: 0.5rem; font-weight: bold; font-size: 1.1rem; }
            .waiting { background: #0d1117; color: #8b949e; border: 1px solid #30363d; }
            .active { background: #238636; color: #fff; border: 1px solid #2ea043; box-shadow: 0 0 20px rgba(35, 134, 54, 0.4); }
            button { background: #21262d; color: #c9d1d9; border: 1px solid #30363d; padding: 10px 20px; border-radius: 6px; cursor: pointer; }
        </style>
    </head>
    <body>
        <div class="card">
            <h2>B3WE Tracker</h2>
            <div id="st" class="status waiting">Syncing...</div>
            <button onclick="Notification.requestPermission()">Enable Notifications</button>
        </div>
        <script>
            async function check() {
                const res = await fetch('/check-grades');
                const data = await res.json();
                const el = document.getElementById('st');
                if(data.released) {
                    el.innerText = "GRADES OUT!";
                    el.className = "status active";
                    if(Notification.permission === 'granted') {
                        new Notification("B3WE Grades Released!", { body: data.data });
                    }
                } else {
                    el.innerText = "Still Waiting...";
                    el.className = "status waiting";
                }
            }
            setInterval(check, 900000);
            check();
        </script>
    </body>
    </html>
    """

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)