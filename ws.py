#Flask application
from flask import Flask, render_template, request, jsonify, send_file
from scraper import scrape_flipkart, save_data
import threading
import time
import os
from datetime import datetime
import pandas as pd

# Your existing imports and functions here (bs4, requests, etc.)
# ... (copy all your existing code above main() function)

app = Flask(__name__)

# Global state
scrape_status = {"running": False, "progress": 0, "last_run": None}
last_results = []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/start_scrape', methods=['POST'])
def start_scrape():
    global scrape_status, last_results
    
    if scrape_status["running"]:
        return jsonify({"error": "Scraper already running"}), 400
    
    def run_scraper():
        global scrape_status, last_results
        scrape_status["running"] = True
        scrape_status["progress"] = 0
        
        try:
            all_products = []
            category_choice=input("Enter category:")
            categories = list(category_choice.values())
            total_cats = len(categories)
            
            for i, category in enumerate(categories):
                scrape_status["progress"] = ((i + 1) / total_cats) * 100
                prod = scrape_flipkart(category)
                all_products.extend(prod)
                time.sleep(1)  # Rate limiting
            
            save_data(all_products)
            last_results = all_products
            scrape_status["last_run"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
        except Exception as e:
            print(f"Scraper error: {e}")
        finally:
            scrape_status["running"] = False
            scrape_status["progress"] = 100
    
    threading.Thread(target=run_scraper, daemon=True).start()
    return jsonify({"status": "started"})

@app.route('/api/status')
def get_status():
    return jsonify(scrape_status)

@app.route('/api/results')
def get_results():
    if last_results:
        df = pd.DataFrame(last_results, columns=['category', 'name', 'price', 'link'])
        return df.to_json(orient='records')
    return jsonify([])

@app.route('/api/download_csv')
def download_csv():
    if os.path.exists('flipkart_prices.csv'):
        return send_file('flipkart_prices.csv', as_attachment=True)
    return jsonify({"error": "No CSV file found"}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)
