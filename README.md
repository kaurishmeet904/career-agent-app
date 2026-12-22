# AI Personal Career Agent

An all-in-one AI career companion for students and freshers. Built as an MCA minor project.

**Live app:** https://ishmeet-career-agent.streamlit.app

![Dashboard](dashboard.png)

![Application Tracker](tracker.png)

## Features
- **AI Chat:** ask career questions and get short, practical advice
- **Resume Builder:** 3 templates (Modern, Classic, ATS-Friendly) with a resume optimizer and ATS score
- **Mock Interview:** AI-generated questions read aloud, answer by typing or voice, instant score and feedback
- **Application Tracker:** add, update and delete job applications
- **Skills and Tasks:** track skill levels and career to-dos
- **Dashboard:** cards, charts and profile completion at a glance

## Tech Stack
Python, Streamlit, Google Gemini API, SQLite, pandas, gTTS

## How It Works
1. The user types or speaks in the Streamlit interface.
2. The app builds a prompt and sends it to the Gemini API.
3. The AI reply is shown on screen.
4. Applications, skills, tasks and interview scores are stored in SQLite, and the dashboard reads from it.

## Run Locally
1. Install the libraries: `pip install -r requirements.txt`
2. Create `.streamlit/secrets.toml` and add: `GEMINI_API_KEY = "your-key"`
3. Start the app: `streamlit run app.py`

## Limitations
- No login yet; each visitor gets a temporary session and the data resets on refresh
- AI answers can sometimes be inaccurate

## Future Scope
User login, cloud database, resume PDF download, real job listings, email reminders

## Author
Ishmeet Kaur · [LinkedIn](https://www.linkedin.com/in/ishmeet-kaur-b32606273)
