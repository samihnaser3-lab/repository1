# Local AI Chatbot

A local AI chatbot built with Python, Streamlit, and Ollama using the `qwen3:0.6b` model, with conversation memory and local JSON session storage.

## Setup & Run

1. Install and start [Ollama](https://ollama.com/), then pull the model:
   ```bash
   ollama pull qwen3:0.6b
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py
