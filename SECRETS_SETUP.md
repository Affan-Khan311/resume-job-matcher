# Groq API Key Setup (Secrets)

Ye app ki AI-Powered Review feature ek Groq API key use karti hai. Ye key **admin (tum)** ki taraf se app mein already set hoti hai — users ko khud koi key daalne ki zaroorat nahi.

## Local Testing (apne PC par)

1. `.streamlit/secrets.toml` file already project mein bani hui hai.
2. Usay kholo, aur `gsk_your_actual_key_here` ki jagah apni asal Groq key daal do:
   ```toml
   GROQ_API_KEY = "gsk_xxxxxxxxxxxxxxxxxxxxx"
   ```
3. Ye file **GitHub par kabhi upload nahi hogi** (`.gitignore` mein already excluded hai) — safe hai.

## Streamlit Cloud par Deployment (live karte waqt)

Jab app ko [share.streamlit.io](https://share.streamlit.io) par deploy karo:

1. Apni app ki settings mein jao → **"Secrets"** section dhoondo
2. Wahan exactly ye likho (apni asal key ke sath):
   ```toml
   GROQ_API_KEY = "gsk_xxxxxxxxxxxxxxxxxxxxx"
   ```
3. Save karo — app automatically restart ho kar is key ko use karegi

## Important

- Ye **ek hi key sab users** share karte hain (free Groq tier: roughly 40-50 AI reviews/day total)
- Agar key set nahi hai (ya ghalat hai), **Job Matching feature** phir bhi normally kaam karega — sirf "AI-Powered Review" section ek friendly message dikhayega ke abhi available nahi hai
- Apni key kabhi kisi ke sath share na karo ya code mein hardcode na karo
