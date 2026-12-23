 Resume Job Matcher

An AI-powered resume analysis application that helps users identify their skills and discover suitable job roles based on their resumes.

Upload your resume in PDF or DOCX format, analyze the extracted skills, and explore job role recommendations that align with your professional profile.

 Features

- Resume Upload: Upload resumes in PDF or DOCX format.
- Skill Analysis:Extract and analyze skills from uploaded resumes.
- Job Role Recommendations* Suggest relevant job roles based on the identified skills.
- Interactive Interface: Use a simple, user-friendly Streamlit application.
- Local Database: Uses SQLite for lightweight local data storage.

 Tech Stack

- Programming Language: Python
- Frontend: Streamlit
- Database: SQLite
- Document Formats:PDF, DOCX

 Getting Started

Follow these steps to run the project locally.

 1. Clone the Repository

```bash
git clone https://github.com/Affan-Khan311/resume-job-matcher.git
cd resume-job-matcher
```
 2. Create a Virtual Environment

```bash
python -m venv venv
```

 3. Activate the Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

macOS / Linux:

```bash
source venv/bin/activate
```

 4. Install Dependencies

```bash
pip install -r requirements.txt
```

 5. Run the Application

```bash
streamlit run app.py
```

Open the following URL in your browser:

`http://localhost:8501`

## Deployment

The application can be deployed using [Streamlit Community Cloud](https://share.streamlit.io/).

1. Sign in using your GitHub account.
2. Select **New App**.
3. Choose the Resume Job Matcher repository.
4. Set `app.py` as the main application file.
5. Click **Deploy**.

## Database & Storage Considerations

This project currently uses SQLite for local database storage.

**Important:** Streamlit Community Cloud uses ephemeral local storage. Database files and uploaded resumes stored locally may be lost when the application restarts or is redeployed.

For a production-ready deployment, consider:

- **Database:** Supabase (PostgreSQL) or Turso.
- **File Storage:** AWS S3 or Cloudinary.

For demonstration and local development purposes, the current SQLite setup is suitable.

## Future Improvements

Potential enhancements include:

- More advanced resume parsing.
- Improved skill extraction and matching.
- Job description-based resume matching.
- Match scores and personalized recommendations.
- Integration with external job listing APIs.
- Persistent cloud database and file storage.

#Project Purpose

Resume Job Matcher explores how Python and AI-related technologies can help simplify resume analysis and career exploration by connecting users' existing skills with relevant job opportunities.

---

Developed by Muhammad Affan Rasheed Khan

[GitHub Profile](https://github.com/Affan-Khan311)
