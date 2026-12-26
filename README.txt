JOY AI CHATBOT — SETUP
======================

1. Extract this ZIP file.
2. Open the extracted AI_Chatbot folder in VS Code.
3. Open .streamlit/secrets.toml and replace PASTE_YOUR_GEMINI_API_KEY_HERE
   with your own Gemini API key. Keep this file private; do not upload it to GitHub.
4. Open Terminal > New Terminal in VS Code.
5. Run:

   python -m pip install -r requirements.txt
   streamlit run app.py

6. Your browser should open the Joy AI chatbot.

IMPORTANT:
- This project does not include an API key. API keys are private credentials
  and must be created in your own Google AI Studio account.
- Never use or share your friend's API key.
- The chatbot uses Streamlit, so do not use Live Server / Go Live.
