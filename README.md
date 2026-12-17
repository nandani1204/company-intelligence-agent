
# 🏢 Company Intelligence Agent

An AI-powered company research platform that automatically
collects and analyzes company information from websites.

## 🚀 Features

- Automated website crawling using Playwright
- Company information extraction
- AI-powered intelligence generation using Groq
- Structured output using Pydantic
- Founder and leadership discovery
- LinkedIn profile search using DuckDuckGo
- Streamlit interactive dashboard
- Company comparison and analytics
- JSON report generation

## 🛠️ Tech Stack

- Python
- Playwright
- BeautifulSoup
- Groq API
- Pydantic
- DuckDuckGo Search
- Streamlit
- Pandas

## 📁 Project Structure

company-intelligence-agent/
- main.py
- crawler.py
- extractor.py
- llm_processor.py
- linkedin_finder.py
- founder_extractor.py
- models.py
- config.py
- dashboard.py
- requirements.txt

## ⚙️ Installation

### 1. Clone the repository

git clone YOUR_GITHUB_REPOSITORY_URL

cd company-intelligence-agent

### 2. Create a virtual environment

python -m venv venv

### 3. Activate the environment

Windows:

venv\Scripts\activate

### 4. Install dependencies

pip install -r requirements.txt

### 5. Install Playwright browser

playwright install chromium

### 6. Configure environment variables

Create a .env file:

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b

Get your API key from:
https://console.groq.com/keys

## ▶️ Run the Agent

python main.py

## 📊 Launch Dashboard

streamlit run dashboard.py

## 🔐 Security

Never commit API keys, credentials, or private company data.

## 👨‍💻 Author

Nandani Neema
