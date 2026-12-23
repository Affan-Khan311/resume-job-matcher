# Resume Job Matcher

An AI-powered resume analysis and career platform built with **Python and Streamlit**. It helps users evaluate their resumes, discover relevant job opportunities, build professional profiles, and connect with other users.

## Overview

Resume Job Matcher goes beyond basic resume screening. Users can upload their resumes, receive job-match recommendations, review their strengths and weaknesses through AI-powered evaluation, and manage their professional profiles in one place.

The platform also includes networking and messaging functionality to support career development and professional connections.

## Features

### 1. User Authentication
- User registration and login.
- Individual user accounts.
- Personalized access to profile and resume-related features.

### 2. Resume Upload and Analysis
- Upload resumes in PDF and DOCX formats.
- Extract text from uploaded resumes.
- Analyze resume content and identify relevant skills.
- Generate job-match recommendations.
- Display the top five matching job results.

### 3. AI-Powered Resume Evaluation
- AI-assisted resume evaluation using the Groq API.
- Resume summary and evaluation.
- Identification of strengths and weaknesses.
- Suggestions for improving resume quality.
- Evaluation criteria and matching insights.

*Note: AI evaluation requires a configured Groq API key. Standard job matching is available independently.*

### 4. Professional Profile Builder
- Create and manage a professional profile.
- Add skills and personal information.
- Add, edit, and delete work experience.
- Add, edit, and delete educational qualifications.
- Add and manage projects.
- Match profile information with relevant job opportunities.

### 5. Career Progress Tracking
- Update current employment information.
- Record when a user gets hired.
- Maintain professional experience information.

### 6. Professional Networking
- Discover other users.
- Send connection requests.
- Accept or reject incoming requests.
- View existing connections.
- Remove connections.

### 7. Messaging System
- Send messages to connected users.
- View conversations.
- Communicate through the platform.

### 8. Resume and Profile Export
- Generate downloadable DOCX documents.
- Export professional profile information.

### 9. Resume History
- View previously saved resume records.
- Access resume-related information through the application.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web interface |
| Groq API | AI-powered resume evaluation |
| SQLite / Storage Module | Application data management |
| PDF and DOCX Processing | Resume text extraction |
| Python-Docx | DOCX document generation |

## Project Structure

The application is organized into separate modules for authentication, resume processing, job matching, AI evaluation, profile management, networking, messaging, and document generation.

```text
Resume-Job-Matcher/
│
├── app.py
├── auth.py
├── resume_parser.py
├── job_matcher.py
├── ai_evaluator.py
├── storage.py
├── profile_storage.py
├── connections.py
├── messaging.py
├── resume_export.py
│
├── requirements.txt
├── README.md
└── .streamlit/
    └── secrets.toml
```

*The structure above represents the application's main modules. Keep your actual filenames and folders consistent with your repository.*

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
cd YOUR_PROJECT_FOLDER
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Groq API Key (Optional)

Create a `.streamlit/secrets.toml` file:

```toml
GROQ_API_KEY = "YOUR_GROQ_API_KEY"
```

Never upload your actual API key or secrets file to GitHub.

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## Application Workflow

1. Register or log in to your account.
2. Upload a resume in PDF or DOCX format.
3. Let the application extract and analyze resume information.
4. View the top five job matches.
5. Generate an AI-powered resume evaluation when the API key is configured.
6. Build and manage your professional profile.
7. Connect with other users and exchange messages.
8. Export your professional profile as a DOCX document.

## Future Improvements

- Integration with external job listing platforms.
- More advanced resume-to-job matching.
- Improved data persistence and cloud storage.
- Additional career analytics and reporting.
- Enhanced deployment and scalability.

## Author

**Muhammad Affan**

Artificial Intelligence Undergraduate | Python Developer

- GitHub: [Affan-Khan311](https://github.com/Affan-Khan311)

---

*Developed as an academic project to explore AI-assisted resume evaluation, job matching, professional profile management, and career networking.*
