# Resume Job Matcher

Resume upload karo (PDF/DOCX), skills analyze hoti hain aur best matching job roles suggest hote hain.

## Local Setup (Virtual Environment)

```bash
# 1. Virtual environment banao
python -m venv venv

# 2. Activate karo
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate         # Windows

# 3. Dependencies install karo
pip install -r requirements.txt

# 4. App run karo
streamlit run app.py
```

Browser mein `http://localhost:8501` par app khul jayega.

## Deployment (Streamlit Community Cloud - Free)

1. Project ko GitHub repo par push karo (`.gitignore` already `venv/` aur `database.db` exclude karta hai)
2. [share.streamlit.io](https://share.streamlit.io) par jaake GitHub se sign in karo
3. "New app" → apna repo select karo → main file `app.py` select karo → Deploy

⚠️ **Note:** Streamlit Community Cloud ka file storage **ephemeral** hai — matlab jab bhi app restart/redeploy hoti hai, `database.db` aur uploaded resumes reset ho jate hain. Agar permanent data chahiye:
- SQLite ki jagah **Supabase (Postgres)** ya **Turso** free tier use karo
- Resume files ke liye **AWS S3** ya **Cloudinary** jaisi cloud storage use karo

Chhote/demo project ke liye abhi wala SQLite setup theek hai.
