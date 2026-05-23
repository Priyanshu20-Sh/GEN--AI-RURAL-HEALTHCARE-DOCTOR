# GEN--AI-RURAL-HEALTHCARE-DOCTOR
# Rural Healthcare AI Doctor

A lot of people in rural areas don't have easy access to doctors. This project is my attempt to do something about that — an AI assistant that helps people understand their symptoms, figure out how serious they are, and find help nearby.

It's not a replacement for a real doctor. But when the nearest clinic is hours away, having something that can help you think through what's happening matters.

---

## What it does

- Talks to patients conversationally to understand their symptoms
- Figures out how urgent the situation is
- Detects emergencies and flags them immediately
- Suggests nearby hospitals and clinics
- Checks drug information and interactions
- Generates a simple medical summary report
- Remembers past sessions so patients don't have to repeat themselves

---

## Built with

 Streamlit for the interface
 Groq for the language model
 Hugging Face for embeddings
 RAG pipeline for pulling in real medical knowledge
 FastAPI for the backend

---

## Running it locally

Clone the repo, install requirements, add your API keys to a `.env` file, and run:

bash
streamlit run streamlit_app.py

## Disclaimer

This is a tool to help people think, not a medical diagnosis system. Always see a real doctor when you can. If it's an emergency, call emergency services immediately.

Built because rural healthcare access is a real problem worth solving.

You'll need a Groq API key and a Hugging Face token in your `.env`:
