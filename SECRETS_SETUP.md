
# Groq API Key Setup (Secrets)

The app's **AI-Powered Review** feature uses a Groq API key. The administrator configures this key in the application, so users do not need to provide their own API keys.

## Local Setup (Development)

1. The `.streamlit/secrets.toml` file is already included in the project.
2. Open the file and replace `gsk_your_actual_key_here` with your actual Groq API key:

   ```toml
   GROQ_API_KEY = "gsk_xxxxxxxxxxxxxxxxxxxxx"
   ```

3. This file is excluded from GitHub through `.gitignore`, so your API key will not be uploaded to the repository.

## Streamlit Cloud Deployment

When deploying the application to [Streamlit Community Cloud](https://share.streamlit.io):

1. Open your application's settings.
2. Navigate to the **Secrets** section.
3. Add the following configuration using your actual API key:

   ```toml
   GROQ_API_KEY = "gsk_xxxxxxxxxxxxxxxxxxxxx"
   ```

4. Save the configuration. Streamlit Cloud will restart the application and make the key available.

## Important Notes

- All users share the same administrator-configured API key.
- Groq's free-tier usage limits apply to the entire application. Actual limits depend on the selected model and Groq's current rate limits.
- If the API key is missing or invalid, the **Job Matching** feature will continue to work normally. Only the **AI-Powered Review** feature will be unavailable and display an appropriate message.
- Never share your API key publicly or hardcode it directly into your source code.
