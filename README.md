# 📊 Professional Survey Analytics Dashboard

An intermediate-to-advanced data analytics web application built with **Python**, **Flask**, and **Chart.js**. This project transforms raw, inconsistent survey data into a high-performance, interactive command center with cross-filtering capabilities.

## ✨ Key Features

* **Interactive Cross-Filtering**: Selection-based filtering across multiple dimensions (Province, Score, Age Group). Clicking a data point updates the entire dashboard instantly.
* **Dynamic Analytics Engine**: Real-time KPI calculations (Mean, Min, Max) handled in the browser for zero-latency exploration.
* **Automated Insights**: A heuristic-driven "Smart Insight" system that automatically identifies top-performing regions and hardware performance bottlenecks.
* **Premium Glassmorphism UI**: A modern, responsive interface using dark-mode aesthetics, backdrop blurs, and **FontAwesome 6** iconography.
* **Robust Data Cleaning**: A backend pipeline that standardizes province names, handles text-to-numeric score conversions, and sanitizes outliers.

## 🛠️ Tech Stack

* **Backend**: Python 3.x, Flask, Pandas (ETL & Data Sanitization)
* **Frontend**: JavaScript (ES6+), HTML5, CSS3 (Glassmorphism)
* **Visualizations**: Chart.js 4.4.4
* **Fonts & Icons**: Inter (Google Fonts), FontAwesome 6

## 🚀 Getting Started

1. **Install Dependencies**:

   ```bash
   pip install flask pandas matplotlib
   ```

2. **Run the Application**:

   ```bash
   python app2.py
   ```

3. **Access the Dashboard**:
   Open `http://localhost:5000` in your browser.

## 📂 Project Structure

* `app2.py`: The core Flask server and data processing engine.
* `templates/index_v2.html`: Responsive dashboard template with the JS filtering engine.
* `survey_responses.csv`: Source of truth containing 170+ cleaned survey entries.
* `scratch/generate_data.py`: Utility script for expanding the dataset with realistic sample responses.
