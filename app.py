import hashlib

import streamlit as st
from resume_parser import extract_resume_text
from job_matcher import match_jobs
from storage import save_resume_record, load_records
from ai_evaluator import evaluate_resume_ai
from auth import signup, login
from profile_storage import (
    get_profile, save_profile, add_experience, get_experience, delete_experience,
    update_experience, add_education, get_education, delete_education, update_education,
    add_project, get_projects, delete_project, update_project,
    profile_to_text, get_current_experience, mark_hired,
)
from connections import (
    list_other_users, get_connection_status, send_connection_request,
    respond_to_request, get_pending_received_requests, get_my_connections,
    remove_connection,
)
from messaging import send_message, get_conversation
from resume_export import generate_resume_docx

st.set_page_config(
    page_title="Resume Job Matcher",
    page_icon="📄",
    layout="centered",
)

# ---------------- Session State Init ----------------
if "user" not in st.session_state:
    st.session_state.user = None
if "last_file_hash" not in st.session_state:
    st.session_state.last_file_hash = None
if "cached_resume_text" not in st.session_state:
    st.session_state.cached_resume_text = ""
if "cached_matches" not in st.session_state:
    st.session_state.cached_matches = []
import hashlib

import streamlit as st
from resume_parser import extract_resume_text
from job_matcher import match_jobs
from storage import save_resume_record, load_records
from ai_evaluator import evaluate_resume_ai
from auth import signup, login
from profile_storage import (
    get_profile, save_profile, add_experience, get_experience, delete_experience,
    update_experience, add_education, get_education, delete_education, update_education,
    add_project, get_projects, delete_project, update_project,
    profile_to_text, get_current_experience, mark_hired,
)
from connections import (
    list_other_users, get_connection_status, send_connection_request,
    respond_to_request, get_pending_received_requests, get_my_connections,
    remove_connection,
)
from messaging import send_message, get_conversation
from resume_export import generate_resume_docx

st.set_page_config(
    page_title="Resume Job Matcher",
    page_icon="📄",
    layout="centered",
)

# ---------------- Session State Initialization ----------------
if "user" not in st.session_state:
    st.session_state.user = None
if "last_file_hash" not in st.session_state:
    st.session_state.last_file_hash = None
if "cached_resume_text" not in st.session_state:
    st.session_state.cached_resume_text = ""
if "cached_matches" not in st.session_state:
    st.session_state.cached_matches = []


def show_auth_screen():
    """Displays the login and signup forms when the user is not logged in."""
    st.title("📄 Resume Job Matcher")
    st.write("Continue karne ke liye login ya account banayein.")

    tab_login, tab_signup = st.tabs(["🔑 Login", "📝 Sign Up"])

    with tab_login:
        with st.form("login_form"):
            identifier = st.text_input("Username ya Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", type="primary")

            if submitted:
                success, message, user = login(identifier, password)
                if success:
                    st.session_state.user = user
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

    with tab_signup:
        with st.form("signup_form"):
            new_username = st.text_input("Username")
            new_email = st.text_input("Email")
            new_password = st.text_input("Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            submitted = st.form_submit_button("Sign Up", type="primary")

            if submitted:
                if new_password != confirm_password:
                    st.error("Passwords match nahi kar rahe.")
                else:
                    success, message = signup(new_username, new_email, new_password)
                    if success:
                        st.success(message + " Upar 'Login' tab mein jaa kar login karein.")
                    else:
                        st.error(message)


def run_job_matching_and_review(resume_text: str, groq_api_key: str, source_label: str):
    """
    Performs job matching and provides an AI-powered review option using
    resume text obtained either from an uploaded file or the user's profile.

    This shared function is reused by both the 'Upload Resume' and
    'My Profile' tabs.
    """
    if not resume_text.strip():
        st.warning(f"{source_label} mein abhi tak koi content nahi hai.")
        return

    matches = match_jobs(resume_text, top_n=5)

    st.subheader("🎯 Top Job Matches")
    if matches:
        for m in matches:
            with st.expander(f"**{m['job']}** — Match Score: {m['score']}%"):
                st.progress(min(int(m["score"]), 100))
                st.write(f"**Matched Skills ({m['matched_count']}/{m['total_skills']}):**")
                if m["matched_skills"]:
                    st.write(", ".join(m["matched_skills"]))
    else:
        st.info("Koi strong job match nahi mila. AI-powered review try karein neeche.")

    st.divider()
    st.subheader("🤖 AI-Powered HR Review")

    if not groq_api_key:
        st.info(
            "AI-Powered Review abhi available nahi hai (app admin ne AI key configure nahi ki). "
            "Job Matching normally kaam karta rahega."
        )
        return

    if st.button("Get AI-Powered Score", type="primary", key=f"ai_btn_{source_label}"):
        with st.spinner("AI HR review kar raha hai... (thoda time lagega)"):
            try:
                evaluation = evaluate_resume_ai(resume_text, groq_api_key)

                score = evaluation.get("overall_score", 0)
                st.metric("Overall HR Score", f"{score} / 10")
                st.progress(min(score / 10, 1.0))
                st.write(f"**Summary:** {evaluation.get('summary', '')}")

                col1, col2 = st.columns(2)
                with col1:
                    st.write("**✅ Strengths**")
                    for s in evaluation.get("strengths", []):
                        st.write(f"- {s}")
                with col2:
                    st.write("**⚠️ Weaknesses**")
                    for w in evaluation.get("weaknesses", []):
                        st.write(f"- {w}")

                st.write("**💡 Improvement Suggestions**")
                for sug in evaluation.get("improvement_suggestions", []):
                    st.write(f"- {sug}")

                with st.expander("📊 Detailed Criteria Breakdown"):
                    criteria = evaluation.get("criteria_scores", {})
                    for key, val in criteria.items():
                        label = key.replace("_", " ").title()
                        st.write(f"**{label}:** {val}/10")
                        st.progress(min(val / 10, 1.0))

            except ValueError as e:
                st.error(str(e))
            except Exception as e:
                st.error(f"AI evaluation mein masla hua: {e}")


def show_upload_resume_tab(user, groq_api_key):
    """Handles resume uploads, job matching, and AI-powered reviews."""
    st.write(
        "Apna resume upload karein (PDF ya DOCX). Hum usay analyze kar ke "
        "batayenge ke aapke liye konsi jobs best suit karti hain."
    )

    uploaded_file = st.file_uploader("Resume upload karein", type=["pdf", "docx"])

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        file_hash = hashlib.md5(file_bytes).hexdigest()

        is_new_file = file_hash != st.session_state.last_file_hash

        if is_new_file:
            with st.spinner("Resume analyze ho raha hai..."):
                try:
                    uploaded_file.seek(0)
                    resume_text = extract_resume_text(uploaded_file)
                except Exception as e:
                    st.error(f"Resume parse karne mein masla hua: {e}")
                    resume_text = ""

            if resume_text.strip():
                matches = match_jobs(resume_text, top_n=5)
                save_resume_record(
                    user_id=user["id"],
                    name=uploaded_file.name,
                    file_bytes=file_bytes,
                    resume_text=resume_text,
                    top_matches=matches,
                )
                st.session_state.last_file_hash = file_hash
                st.session_state.cached_resume_text = resume_text
                st.session_state.cached_matches = matches
            else:
                st.session_state.last_file_hash = None
                st.session_state.cached_resume_text = ""
                st.session_state.cached_matches = []

        resume_text = st.session_state.cached_resume_text

        if resume_text.strip():
            st.success("Resume successfully analyze ho gaya! ✅")
            run_job_matching_and_review(resume_text, groq_api_key, "resume_upload")

            with st.expander("📋 Resume se extract hua text dekhein"):
                st.text_area("Extracted Text", resume_text, height=300)
        else:
            st.warning("Resume se koi text extract nahi ho saka. File check karein.")


def show_profile_tab(user, groq_api_key):
    """Displays the LinkedIn-style profile builder with skills, experience, and education."""
    st.write("Apni career profile banayein — bilkul LinkedIn ki tarah. Isay bhi job-matching ke liye use kiya ja sakta hai.")

    profile = get_profile(user["id"])

    if profile["full_name"]:
        try:
            resume_bytes = generate_resume_docx(user["id"])
            safe_name = "".join(c for c in profile["full_name"] if c.isalnum() or c == " ").strip().replace(" ", "_")
            st.download_button(
                "📄 Export Profile as Word Resume",
                data=resume_bytes,
                file_name=f"{safe_name or 'resume'}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                type="primary",
            )
        except Exception as e:
            st.caption(f"Resume export abhi available nahi hai: {e}")

    with st.expander("✏️ Basic Info & Skills", expanded=not profile["full_name"]):
        with st.form("profile_form"):
            full_name = st.text_input("Full Name", value=profile["full_name"])
            headline = st.text_input("Headline (jaise 'AI Student' ya 'Software Engineer')", value=profile["headline"])
            summary = st.text_area("Professional Summary", value=profile["summary"])
            phone = st.text_input("Phone", value=profile["phone"])
            location = st.text_input("Location", value=profile["location"])
            skills_text = st.text_area(
                "Skills (comma se separate karein)",
                value=", ".join(profile["skills"]),
                help="Jaise: Python, Chatbot Development, WordPress"
            )
            submitted = st.form_submit_button("Save Profile", type="primary")

            if submitted:
                skills_list = [s.strip() for s in skills_text.split(",") if s.strip()]
                save_profile(user["id"], full_name, headline, summary, phone, location, skills_list)
                st.success("Profile save ho gayi! ✅")
                st.rerun()

    st.divider()

    # ---------------- I Got Hired: Automatic Experience Update ----------------
    current_job = get_current_experience(user["id"])

    st.subheader("🎉 I Got Hired!")
    if current_job:
        st.caption(f"Abhi ka status: **{current_job['title']}** at **{current_job['company']}** (since {current_job['start_date']})")
    else:
        st.caption("Abhi koi 'current' job set nahi hai.")

    with st.expander("➕ Naya job mila? Yahan update karo"):
        st.write(
            "Ye form bharne se purani 'current' job automatically **close** ho jayegi "
            "(end date set ho jayegi) aur ye naya role turant profile mein current ban jayega."
        )
        with st.form("hired_form", clear_on_submit=True):
            hired_title = st.text_input("Naya Job Title")
            hired_company = st.text_input("Naya Company")
            hired_start = st.text_input("Start Date (e.g. 2026-08)")
            hired_description = st.text_area("Responsibilities (optional)")
            hired_submitted = st.form_submit_button("🎉 Confirm — Profile Update Karo", type="primary")

            if hired_submitted:
                if not hired_title or not hired_company or not hired_start:
                    st.error("Job Title, Company, aur Start Date zaroori hain.")
                else:
                    mark_hired(user["id"], hired_title, hired_company, hired_start, hired_description)
                    st.success("🎉 Mubarak ho! Profile automatically update ho gayi.")
                    st.rerun()

    st.divider()

    # ---------------- Work Experience Section ----------------
    st.subheader("💼 Work Experience")

    with st.expander("➕ Add New Experience"):
        with st.form("experience_form", clear_on_submit=True):
            title = st.text_input("Job Title")
            company = st.text_input("Company")
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.text_input("Start Date (e.g. 2026-03)")
            with col2:
                is_current = st.checkbox("Currently working here")
                end_date = "" if is_current else st.text_input("End Date (e.g. 2026-08)")
            description = st.text_area("Description")
            exp_submitted = st.form_submit_button("Add Experience", type="primary")

            if exp_submitted:
                if not title or not company:
                    st.error("Job Title aur Company zaroori hain.")
                else:
                    add_experience(user["id"], title, company, start_date, end_date, is_current, description)
                    st.success("Experience add ho gaya! ✅")
                    st.rerun()

    experiences = get_experience(user["id"])
    if experiences:
        for exp in experiences:
            edit_key = f"editing_exp_{exp['id']}"
            if edit_key not in st.session_state:
                st.session_state[edit_key] = False

            with st.container(border=True):
                if st.session_state[edit_key]:
                    # ---- Edit Mode ----
                    with st.form(f"edit_exp_form_{exp['id']}"):
                        e_title = st.text_input("Job Title", value=exp["title"])
                        e_company = st.text_input("Company", value=exp["company"])
                        col1, col2 = st.columns(2)
                        with col1:
                            e_start = st.text_input("Start Date", value=exp["start_date"] or "")
                        with col2:
                            e_is_current = st.checkbox("Currently working here", value=bool(exp["is_current"]))
                            e_end = "" if e_is_current else st.text_input("End Date", value=exp["end_date"] or "")
                        e_desc = st.text_area("Description", value=exp["description"] or "")

                        col_save, col_cancel = st.columns(2)
                        with col_save:
                            save_clicked = st.form_submit_button("💾 Save", type="primary")
                        with col_cancel:
                            cancel_clicked = st.form_submit_button("Cancel")

                        if save_clicked:
                            update_experience(exp["id"], user["id"], e_title, e_company, e_start, e_end, e_is_current, e_desc)
                            st.session_state[edit_key] = False
                            st.success("Updated! ✅")
                            st.rerun()
                        if cancel_clicked:
                            st.session_state[edit_key] = False
                            st.rerun()
                else:
                    # ---- View Mode ----
                    end_label = "Present" if exp["is_current"] else (exp["end_date"] or "—")
                    col1, col2, col3 = st.columns([5, 1, 1])
                    with col1:
                        st.markdown(f"**{exp['title']}** — {exp['company']}")
                        st.caption(f"{exp['start_date']} → {end_label}")
                        if exp["description"]:
                            st.write(exp["description"])
                    with col2:
                        if st.button("✏️ Edit", key=f"edit_btn_exp_{exp['id']}"):
                            st.session_state[edit_key] = True
                            st.rerun()
                    with col3:
                        if st.button("🗑️ Delete", key=f"del_exp_{exp['id']}"):
                            delete_experience(exp["id"], user["id"])
                            st.rerun()
    else:
        st.caption("Abhi tak koi experience add nahi hui.")

    st.divider()

    # ---------------- Projects Section ----------------
    st.subheader("🚀 Projects")

    with st.expander("➕ Add New Project"):
        with st.form("project_form", clear_on_submit=True):
            proj_title = st.text_input("Project Title")
            tech_stack = st.text_input("Tech Stack (e.g. Python, Flask, SQL)")
            proj_description = st.text_area("Description — kya banaya, kaise kaam karta hai")
            proj_submitted = st.form_submit_button("Add Project", type="primary")

            if proj_submitted:
                if not proj_title:
                    st.error("Project Title zaroori hai.")
                else:
                    add_project(user["id"], proj_title, proj_description, tech_stack)
                    st.success("Project add ho gaya! ✅")
                    st.rerun()

    projects = get_projects(user["id"])
    if projects:
        for proj in projects:
            edit_key = f"editing_proj_{proj['id']}"
            if edit_key not in st.session_state:
                st.session_state[edit_key] = False

            with st.container(border=True):
                if st.session_state[edit_key]:
                    # ---- Edit Mode ----
                    with st.form(f"edit_proj_form_{proj['id']}"):
                        p_title = st.text_input("Project Title", value=proj["title"])
                        p_tech = st.text_input("Tech Stack", value=proj["tech_stack"] or "")
                        p_desc = st.text_area("Description", value=proj["description"] or "")

                        col_save, col_cancel = st.columns(2)
                        with col_save:
                            save_clicked = st.form_submit_button("💾 Save", type="primary")
                        with col_cancel:
                            cancel_clicked = st.form_submit_button("Cancel")

                        if save_clicked:
                            update_project(proj["id"], user["id"], p_title, p_desc, p_tech)
                            st.session_state[edit_key] = False
                            st.success("Updated! ✅")
                            st.rerun()
                        if cancel_clicked:
                            st.session_state[edit_key] = False
                            st.rerun()
                else:
                    # ---- View Mode ----
                    col1, col2, col3 = st.columns([5, 1, 1])
                    with col1:
                        st.markdown(f"**{proj['title']}**")
                        if proj["tech_stack"]:
                            st.caption(f"Tech: {proj['tech_stack']}")
                        if proj["description"]:
                            st.write(proj["description"])
                    with col2:
                        if st.button("✏️ Edit", key=f"edit_btn_proj_{proj['id']}"):
                            st.session_state[edit_key] = True
                            st.rerun()
                    with col3:
                        if st.button("🗑️ Delete", key=f"del_proj_{proj['id']}"):
                            delete_project(proj["id"], user["id"])
                            st.rerun()
    else:
        st.caption("Abhi tak koi project add nahi hua.")

    st.divider()

    # ---------------- Education Section ----------------
    st.subheader("🎓 Education")

    with st.expander("➕ Add New Education"):
        with st.form("education_form", clear_on_submit=True):
            degree = st.text_input("Degree (e.g. BS Artificial Intelligence)")
            institute = st.text_input("Institute")
            col1, col2 = st.columns(2)
            with col1:
                start_year = st.text_input("Start Year")
            with col2:
                end_year = st.text_input("End Year (ya 'In Progress')")
            edu_submitted = st.form_submit_button("Add Education", type="primary")

            if edu_submitted:
                if not degree or not institute:
                    st.error("Degree aur Institute zaroori hain.")
                else:
                    add_education(user["id"], degree, institute, start_year, end_year)
                    st.success("Education add ho gayi! ✅")
                    st.rerun()

    educations = get_education(user["id"])
    if educations:
        for edu in educations:
            edit_key = f"editing_edu_{edu['id']}"
            if edit_key not in st.session_state:
                st.session_state[edit_key] = False

            with st.container(border=True):
                if st.session_state[edit_key]:
                    # ---- Edit Mode ----
                    with st.form(f"edit_edu_form_{edu['id']}"):
                        e_degree = st.text_input("Degree", value=edu["degree"])
                        e_institute = st.text_input("Institute", value=edu["institute"])
                        col1, col2 = st.columns(2)
                        with col1:
                            e_start_year = st.text_input("Start Year", value=edu["start_year"] or "")
                        with col2:
                            e_end_year = st.text_input("End Year", value=edu["end_year"] or "")

                        col_save, col_cancel = st.columns(2)
                        with col_save:
                            save_clicked = st.form_submit_button("💾 Save", type="primary")
                        with col_cancel:
                            cancel_clicked = st.form_submit_button("Cancel")

                        if save_clicked:
                            update_education(edu["id"], user["id"], e_degree, e_institute, e_start_year, e_end_year)
                            st.session_state[edit_key] = False
                            st.success("Updated! ✅")
                            st.rerun()
                        if cancel_clicked:
                            st.session_state[edit_key] = False
                            st.rerun()
                else:
                    # ---- View Mode ----
                    col1, col2, col3 = st.columns([5, 1, 1])
                    with col1:
                        st.markdown(f"**{edu['degree']}** — {edu['institute']}")
                        st.caption(f"{edu['start_year']} → {edu['end_year']}")
                    with col2:
                        if st.button("✏️ Edit", key=f"edit_btn_edu_{edu['id']}"):
                            st.session_state[edit_key] = True
                            st.rerun()
                    with col3:
                        if st.button("🗑️ Delete", key=f"del_edu_{edu['id']}"):
                            delete_education(edu["id"], user["id"])
                            st.rerun()
    else:
        st.caption("Abhi tak koi education add nahi hui.")

    # ---------------- Job Matching Based on Profile ----------------
    if profile["full_name"] or experiences or projects:
        st.divider()
        st.subheader("🎯 Is Profile ke liye Job Matches")
        profile_text = profile_to_text(user["id"])
        run_job_matching_and_review(profile_text, groq_api_key, "profile")


def show_connections_tab(user):
    """Provides LinkedIn-style connection features, including requests and messaging."""
    st.write("Doosre users ke sath connect karein — requests bhejein, accept/reject karein.")

    tab_people, tab_requests, tab_mine, tab_messages = st.tabs(
        ["🔍 People", "📥 Requests", "🤝 My Connections", "💬 Messages"]
    )

    # ---------------- People: Display All Users and Connection Options ----------------
    with tab_people:
        others = list_other_users(user["id"])
        if not others:
            st.caption("Abhi tak koi aur user register nahi hua.")
        for person in others:
            status = get_connection_status(user["id"], person["id"])
            display_name = person["full_name"] or person["username"]

            with st.container(border=True):
                col1, col2 = st.columns([4, 2])
                with col1:
                    st.markdown(f"**{display_name}** (@{person['username']})")
                    if person["headline"]:
                        st.caption(person["headline"])
                with col2:
                    if status == "none":
                        if st.button("➕ Connect", key=f"connect_{person['id']}"):
                            send_connection_request(user["id"], person["id"])
                            st.rerun()
                    elif status == "pending_sent":
                        st.caption("⏳ Request bheji hui hai")
                    elif status == "pending_received":
                        st.caption("📥 Aapko request mili hai — 'Requests' tab dekhein")
                    elif status == "connected":
                        st.caption("✅ Connected")

    # ---------------- Received Connection Requests ----------------
    with tab_requests:
        if st.button("🔄 Refresh", key="refresh_requests"):
            st.rerun()

        pending = get_pending_received_requests(user["id"])
        if not pending:
            st.caption("Koi pending request nahi hai.")
        for req in pending:
            display_name = req["full_name"] or req["username"]
            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(f"**{display_name}** (@{req['username']})")
                    if req["headline"]:
                        st.caption(req["headline"])
                with col2:
                    if st.button("✅ Accept", key=f"accept_{req['connection_id']}"):
                        respond_to_request(user["id"], req["user_id"], accept=True)
                        st.rerun()
                with col3:
                    if st.button("❌ Reject", key=f"reject_{req['connection_id']}"):
                        respond_to_request(user["id"], req["user_id"], accept=False)
                        st.rerun()

    # ---------------- My Connections ----------------
    with tab_mine:
        my_connections = get_my_connections(user["id"])
        if not my_connections:
            st.caption("Abhi tak koi connection nahi hai.")
        for conn in my_connections:
            display_name = conn["full_name"] or conn["username"]
            with st.container(border=True):
                col1, col2 = st.columns([4, 2])
                with col1:
                    st.markdown(f"**{display_name}** (@{conn['username']})")
                    if conn["headline"]:
                        st.caption(conn["headline"])
                with col2:
                    if st.button("🗑️ Remove", key=f"remove_{conn['user_id']}"):
                        remove_connection(user["id"], conn["user_id"])
                        st.rerun()


    # ---------------- Messaging: Chat with Connections ----------------
    with tab_messages:
        if st.button("🔄 Refresh", key="refresh_messages"):
            st.rerun()

        my_connections = get_my_connections(user["id"])

        if not my_connections:
            st.caption("Message karne ke liye pehle kisi se connect karein.")
        else:
            options = {f"{c['full_name'] or c['username']} (@{c['username']})": c["user_id"] for c in my_connections}
            selected_label = st.selectbox("Kis se baat karni hai?", list(options.keys()))
            other_user_id = options[selected_label]

            # Display the conversation history
            convo = get_conversation(user["id"], other_user_id)
            chat_container = st.container(height=350)
            with chat_container:
                if not convo:
                    st.caption("Abhi tak koi message nahi. Neeche se baat shuru karein!")
                for m in convo:
                    role = "user" if m["sender_id"] == user["id"] else "assistant"
                    with st.chat_message(role):
                        st.write(m["content"])

            # Send a new message using a form to ensure reliable behavior inside tabs
            with st.form(key=f"send_msg_form_{other_user_id}", clear_on_submit=True):
                new_message = st.text_input("Message likhein", placeholder=f"{selected_label} ko kya kehna hai...", label_visibility="collapsed")
                send_clicked = st.form_submit_button("📤 Send", type="primary")

                if send_clicked and new_message:
                    success, msg = send_message(user["id"], other_user_id, new_message)
                    if not success:
                        st.error(msg)
                    st.rerun()


def show_main_app():
    """Displays the complete application for logged-in users."""
    user = st.session_state.user

    # ---------------- Sidebar ----------------
    with st.sidebar:
        st.write(f"👋 **{user['username']}**")
        if st.button("Logout"):
            st.session_state.user = None
            st.rerun()

        st.divider()
        st.header("📂 Upload History")
        records = load_records(user["id"])
        if records:
            for r in reversed(records[-10:]):
                st.markdown(f"**{r['original_filename']}**")
                st.caption(r["uploaded_at"][:19].replace("T", " "))
                if r["top_matches"]:
                    top_job = r["top_matches"][0]
                    st.write(f"Top Match: {top_job['job']} ({top_job['score']}%)")
                st.markdown("---")
        else:
            st.write("Abhi tak koi resume upload nahi hua.")

    # The Groq API key is retrieved from the application's Streamlit Secrets.
    # Users do not need to provide their own API key.
    # See SECRETS_SETUP.md for configuration instructions.
    try:
        groq_api_key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        groq_api_key = ""

    st.title("📄 Resume Job Matcher")

    tab_upload, tab_profile, tab_connections = st.tabs(["📤 Upload Resume", "👤 My Profile", "🤝 Connections"])

    with tab_upload:
        show_upload_resume_tab(user, groq_api_key)

    with tab_profile:
        show_profile_tab(user, groq_api_key)

    with tab_connections:
        show_connections_tab(user)


# ---------------- Main Application Router ----------------
if st.session_state.user is None:
    show_auth_screen()
else:
    show_main_app()



def show_auth_screen():
    """Login/Signup form dikhata hai jab tak user logged in na ho."""
    st.title("📄 Resume Job Matcher")
    st.write("Continue karne ke liye login ya account banayein.")

    tab_login, tab_signup = st.tabs(["🔑 Login", "📝 Sign Up"])

    with tab_login:
        with st.form("login_form"):
            identifier = st.text_input("Username ya Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", type="primary")

            if submitted:
                success, message, user = login(identifier, password)
                if success:
                    st.session_state.user = user
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

    with tab_signup:
        with st.form("signup_form"):
            new_username = st.text_input("Username")
            new_email = st.text_input("Email")
            new_password = st.text_input("Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            submitted = st.form_submit_button("Sign Up", type="primary")

            if submitted:
                if new_password != confirm_password:
                    st.error("Passwords match nahi kar rahe.")
                else:
                    success, message = signup(new_username, new_email, new_password)
                    if success:
                        st.success(message + " Upar 'Login' tab mein jaa kar login karein.")
                    else:
                        st.error(message)


def run_job_matching_and_review(resume_text: str, groq_api_key: str, source_label: str):
    """
    Shared logic: resume text (chahe file se ho ya profile se) ko job-match karta hai
    aur AI-powered review ka option deta hai. Dono 'Upload Resume' aur 'My Profile'
    tabs isay reuse karte hain.
    """
    if not resume_text.strip():
        st.warning(f"{source_label} mein abhi tak koi content nahi hai.")
        return

    matches = match_jobs(resume_text, top_n=5)

    st.subheader("🎯 Top Job Matches")
    if matches:
        for m in matches:
            with st.expander(f"**{m['job']}** — Match Score: {m['score']}%"):
                st.progress(min(int(m["score"]), 100))
                st.write(f"**Matched Skills ({m['matched_count']}/{m['total_skills']}):**")
                if m["matched_skills"]:
                    st.write(", ".join(m["matched_skills"]))
    else:
        st.info("Koi strong job match nahi mila. AI-powered review try karein neeche.")

    st.divider()
    st.subheader("🤖 AI-Powered HR Review")

    if not groq_api_key:
        st.info(
            "AI-Powered Review abhi available nahi hai (app admin ne AI key configure nahi ki). "
            "Job Matching normally kaam karta rahega."
        )
        return

    if st.button("Get AI-Powered Score", type="primary", key=f"ai_btn_{source_label}"):
        with st.spinner("AI HR review kar raha hai... (thoda time lagega)"):
            try:
                evaluation = evaluate_resume_ai(resume_text, groq_api_key)

                score = evaluation.get("overall_score", 0)
                st.metric("Overall HR Score", f"{score} / 10")
                st.progress(min(score / 10, 1.0))
                st.write(f"**Summary:** {evaluation.get('summary', '')}")

                col1, col2 = st.columns(2)
                with col1:
                    st.write("**✅ Strengths**")
                    for s in evaluation.get("strengths", []):
                        st.write(f"- {s}")
                with col2:
                    st.write("**⚠️ Weaknesses**")
                    for w in evaluation.get("weaknesses", []):
                        st.write(f"- {w}")

                st.write("**💡 Improvement Suggestions**")
                for sug in evaluation.get("improvement_suggestions", []):
                    st.write(f"- {sug}")

                with st.expander("📊 Detailed Criteria Breakdown"):
                    criteria = evaluation.get("criteria_scores", {})
                    for key, val in criteria.items():
                        label = key.replace("_", " ").title()
                        st.write(f"**{label}:** {val}/10")
                        st.progress(min(val / 10, 1.0))

            except ValueError as e:
                st.error(str(e))
            except Exception as e:
                st.error(f"AI evaluation mein masla hua: {e}")


def show_upload_resume_tab(user, groq_api_key):
    """Existing feature: CV upload karo, job matching + AI review milta hai."""
    st.write(
        "Apna resume upload karein (PDF ya DOCX). Hum usay analyze kar ke "
        "batayenge ke aapke liye konsi jobs best suit karti hain."
    )

    uploaded_file = st.file_uploader("Resume upload karein", type=["pdf", "docx"])

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        file_hash = hashlib.md5(file_bytes).hexdigest()

        is_new_file = file_hash != st.session_state.last_file_hash

        if is_new_file:
            with st.spinner("Resume analyze ho raha hai..."):
                try:
                    uploaded_file.seek(0)
                    resume_text = extract_resume_text(uploaded_file)
                except Exception as e:
                    st.error(f"Resume parse karne mein masla hua: {e}")
                    resume_text = ""

            if resume_text.strip():
                matches = match_jobs(resume_text, top_n=5)
                save_resume_record(
                    user_id=user["id"],
                    name=uploaded_file.name,
                    file_bytes=file_bytes,
                    resume_text=resume_text,
                    top_matches=matches,
                )
                st.session_state.last_file_hash = file_hash
                st.session_state.cached_resume_text = resume_text
                st.session_state.cached_matches = matches
            else:
                st.session_state.last_file_hash = None
                st.session_state.cached_resume_text = ""
                st.session_state.cached_matches = []

        resume_text = st.session_state.cached_resume_text

        if resume_text.strip():
            st.success("Resume successfully analyze ho gaya! ✅")
            run_job_matching_and_review(resume_text, groq_api_key, "resume_upload")

            with st.expander("📋 Resume se extract hua text dekhein"):
                st.text_area("Extracted Text", resume_text, height=300)
        else:
            st.warning("Resume se koi text extract nahi ho saka. File check karein.")


def show_profile_tab(user, groq_api_key):
    """LinkedIn-jaisa profile builder — skills, experience, education."""
    st.write("Apni career profile banayein — bilkul LinkedIn ki tarah. Isay bhi job-matching ke liye use kiya ja sakta hai.")

    profile = get_profile(user["id"])

    if profile["full_name"]:
        try:
            resume_bytes = generate_resume_docx(user["id"])
            safe_name = "".join(c for c in profile["full_name"] if c.isalnum() or c == " ").strip().replace(" ", "_")
            st.download_button(
                "📄 Export Profile as Word Resume",
                data=resume_bytes,
                file_name=f"{safe_name or 'resume'}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                type="primary",
            )
        except Exception as e:
            st.caption(f"Resume export abhi available nahi hai: {e}")

    with st.expander("✏️ Basic Info & Skills", expanded=not profile["full_name"]):
        with st.form("profile_form"):
            full_name = st.text_input("Full Name", value=profile["full_name"])
            headline = st.text_input("Headline (jaise 'AI Student' ya 'Software Engineer')", value=profile["headline"])
            summary = st.text_area("Professional Summary", value=profile["summary"])
            phone = st.text_input("Phone", value=profile["phone"])
            location = st.text_input("Location", value=profile["location"])
            skills_text = st.text_area(
                "Skills (comma se separate karein)",
                value=", ".join(profile["skills"]),
                help="Jaise: Python, Chatbot Development, WordPress"
            )
            submitted = st.form_submit_button("Save Profile", type="primary")

            if submitted:
                skills_list = [s.strip() for s in skills_text.split(",") if s.strip()]
                save_profile(user["id"], full_name, headline, summary, phone, location, skills_list)
                st.success("Profile save ho gayi! ✅")
                st.rerun()

    st.divider()

    # ---------------- I Got Hired (Auto Experience Update) ----------------
    current_job = get_current_experience(user["id"])

    st.subheader("🎉 I Got Hired!")
    if current_job:
        st.caption(f"Abhi ka status: **{current_job['title']}** at **{current_job['company']}** (since {current_job['start_date']})")
    else:
        st.caption("Abhi koi 'current' job set nahi hai.")

    with st.expander("➕ Naya job mila? Yahan update karo"):
        st.write(
            "Ye form bharne se purani 'current' job automatically **close** ho jayegi "
            "(end date set ho jayegi) aur ye naya role turant profile mein current ban jayega."
        )
        with st.form("hired_form", clear_on_submit=True):
            hired_title = st.text_input("Naya Job Title")
            hired_company = st.text_input("Naya Company")
            hired_start = st.text_input("Start Date (e.g. 2026-08)")
            hired_description = st.text_area("Responsibilities (optional)")
            hired_submitted = st.form_submit_button("🎉 Confirm — Profile Update Karo", type="primary")

            if hired_submitted:
                if not hired_title or not hired_company or not hired_start:
                    st.error("Job Title, Company, aur Start Date zaroori hain.")
                else:
                    mark_hired(user["id"], hired_title, hired_company, hired_start, hired_description)
                    st.success("🎉 Mubarak ho! Profile automatically update ho gayi.")
                    st.rerun()

    st.divider()

    # ---------------- Experience Section ----------------
    st.subheader("💼 Work Experience")

    with st.expander("➕ Add New Experience"):
        with st.form("experience_form", clear_on_submit=True):
            title = st.text_input("Job Title")
            company = st.text_input("Company")
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.text_input("Start Date (e.g. 2026-03)")
            with col2:
                is_current = st.checkbox("Currently working here")
                end_date = "" if is_current else st.text_input("End Date (e.g. 2026-08)")
            description = st.text_area("Description")
            exp_submitted = st.form_submit_button("Add Experience", type="primary")

            if exp_submitted:
                if not title or not company:
                    st.error("Job Title aur Company zaroori hain.")
                else:
                    add_experience(user["id"], title, company, start_date, end_date, is_current, description)
                    st.success("Experience add ho gaya! ✅")
                    st.rerun()

    experiences = get_experience(user["id"])
    if experiences:
        for exp in experiences:
            edit_key = f"editing_exp_{exp['id']}"
            if edit_key not in st.session_state:
                st.session_state[edit_key] = False

            with st.container(border=True):
                if st.session_state[edit_key]:
                    # ---- Edit mode ----
                    with st.form(f"edit_exp_form_{exp['id']}"):
                        e_title = st.text_input("Job Title", value=exp["title"])
                        e_company = st.text_input("Company", value=exp["company"])
                        col1, col2 = st.columns(2)
                        with col1:
                            e_start = st.text_input("Start Date", value=exp["start_date"] or "")
                        with col2:
                            e_is_current = st.checkbox("Currently working here", value=bool(exp["is_current"]))
                            e_end = "" if e_is_current else st.text_input("End Date", value=exp["end_date"] or "")
                        e_desc = st.text_area("Description", value=exp["description"] or "")

                        col_save, col_cancel = st.columns(2)
                        with col_save:
                            save_clicked = st.form_submit_button("💾 Save", type="primary")
                        with col_cancel:
                            cancel_clicked = st.form_submit_button("Cancel")

                        if save_clicked:
                            update_experience(exp["id"], user["id"], e_title, e_company, e_start, e_end, e_is_current, e_desc)
                            st.session_state[edit_key] = False
                            st.success("Updated! ✅")
                            st.rerun()
                        if cancel_clicked:
                            st.session_state[edit_key] = False
                            st.rerun()
                else:
                    # ---- View mode ----
                    end_label = "Present" if exp["is_current"] else (exp["end_date"] or "—")
                    col1, col2, col3 = st.columns([5, 1, 1])
                    with col1:
                        st.markdown(f"**{exp['title']}** — {exp['company']}")
                        st.caption(f"{exp['start_date']} → {end_label}")
                        if exp["description"]:
                            st.write(exp["description"])
                    with col2:
                        if st.button("✏️ Edit", key=f"edit_btn_exp_{exp['id']}"):
                            st.session_state[edit_key] = True
                            st.rerun()
                    with col3:
                        if st.button("🗑️ Delete", key=f"del_exp_{exp['id']}"):
                            delete_experience(exp["id"], user["id"])
                            st.rerun()
    else:
        st.caption("Abhi tak koi experience add nahi hui.")

    st.divider()

    # ---------------- Projects Section ----------------
    st.subheader("🚀 Projects")

    with st.expander("➕ Add New Project"):
        with st.form("project_form", clear_on_submit=True):
            proj_title = st.text_input("Project Title")
            tech_stack = st.text_input("Tech Stack (e.g. Python, Flask, SQL)")
            proj_description = st.text_area("Description — kya banaya, kaise kaam karta hai")
            proj_submitted = st.form_submit_button("Add Project", type="primary")

            if proj_submitted:
                if not proj_title:
                    st.error("Project Title zaroori hai.")
                else:
                    add_project(user["id"], proj_title, proj_description, tech_stack)
                    st.success("Project add ho gaya! ✅")
                    st.rerun()

    projects = get_projects(user["id"])
    if projects:
        for proj in projects:
            edit_key = f"editing_proj_{proj['id']}"
            if edit_key not in st.session_state:
                st.session_state[edit_key] = False

            with st.container(border=True):
                if st.session_state[edit_key]:
                    # ---- Edit mode ----
                    with st.form(f"edit_proj_form_{proj['id']}"):
                        p_title = st.text_input("Project Title", value=proj["title"])
                        p_tech = st.text_input("Tech Stack", value=proj["tech_stack"] or "")
                        p_desc = st.text_area("Description", value=proj["description"] or "")

                        col_save, col_cancel = st.columns(2)
                        with col_save:
                            save_clicked = st.form_submit_button("💾 Save", type="primary")
                        with col_cancel:
                            cancel_clicked = st.form_submit_button("Cancel")

                        if save_clicked:
                            update_project(proj["id"], user["id"], p_title, p_desc, p_tech)
                            st.session_state[edit_key] = False
                            st.success("Updated! ✅")
                            st.rerun()
                        if cancel_clicked:
                            st.session_state[edit_key] = False
                            st.rerun()
                else:
                    # ---- View mode ----
                    col1, col2, col3 = st.columns([5, 1, 1])
                    with col1:
                        st.markdown(f"**{proj['title']}**")
                        if proj["tech_stack"]:
                            st.caption(f"Tech: {proj['tech_stack']}")
                        if proj["description"]:
                            st.write(proj["description"])
                    with col2:
                        if st.button("✏️ Edit", key=f"edit_btn_proj_{proj['id']}"):
                            st.session_state[edit_key] = True
                            st.rerun()
                    with col3:
                        if st.button("🗑️ Delete", key=f"del_proj_{proj['id']}"):
                            delete_project(proj["id"], user["id"])
                            st.rerun()
    else:
        st.caption("Abhi tak koi project add nahi hua.")

    st.divider()

    # ---------------- Education Section ----------------
    st.subheader("🎓 Education")

    with st.expander("➕ Add New Education"):
        with st.form("education_form", clear_on_submit=True):
            degree = st.text_input("Degree (e.g. BS Artificial Intelligence)")
            institute = st.text_input("Institute")
            col1, col2 = st.columns(2)
            with col1:
                start_year = st.text_input("Start Year")
            with col2:
                end_year = st.text_input("End Year (ya 'In Progress')")
            edu_submitted = st.form_submit_button("Add Education", type="primary")

            if edu_submitted:
                if not degree or not institute:
                    st.error("Degree aur Institute zaroori hain.")
                else:
                    add_education(user["id"], degree, institute, start_year, end_year)
                    st.success("Education add ho gayi! ✅")
                    st.rerun()

    educations = get_education(user["id"])
    if educations:
        for edu in educations:
            edit_key = f"editing_edu_{edu['id']}"
            if edit_key not in st.session_state:
                st.session_state[edit_key] = False

            with st.container(border=True):
                if st.session_state[edit_key]:
                    # ---- Edit mode ----
                    with st.form(f"edit_edu_form_{edu['id']}"):
                        e_degree = st.text_input("Degree", value=edu["degree"])
                        e_institute = st.text_input("Institute", value=edu["institute"])
                        col1, col2 = st.columns(2)
                        with col1:
                            e_start_year = st.text_input("Start Year", value=edu["start_year"] or "")
                        with col2:
                            e_end_year = st.text_input("End Year", value=edu["end_year"] or "")

                        col_save, col_cancel = st.columns(2)
                        with col_save:
                            save_clicked = st.form_submit_button("💾 Save", type="primary")
                        with col_cancel:
                            cancel_clicked = st.form_submit_button("Cancel")

                        if save_clicked:
                            update_education(edu["id"], user["id"], e_degree, e_institute, e_start_year, e_end_year)
                            st.session_state[edit_key] = False
                            st.success("Updated! ✅")
                            st.rerun()
                        if cancel_clicked:
                            st.session_state[edit_key] = False
                            st.rerun()
                else:
                    # ---- View mode ----
                    col1, col2, col3 = st.columns([5, 1, 1])
                    with col1:
                        st.markdown(f"**{edu['degree']}** — {edu['institute']}")
                        st.caption(f"{edu['start_year']} → {edu['end_year']}")
                    with col2:
                        if st.button("✏️ Edit", key=f"edit_btn_edu_{edu['id']}"):
                            st.session_state[edit_key] = True
                            st.rerun()
                    with col3:
                        if st.button("🗑️ Delete", key=f"del_edu_{edu['id']}"):
                            delete_education(edu["id"], user["id"])
                            st.rerun()
    else:
        st.caption("Abhi tak koi education add nahi hui.")

    # ---------------- Job Matching from Profile ----------------
    if profile["full_name"] or experiences or projects:
        st.divider()
        st.subheader("🎯 Is Profile ke liye Job Matches")
        profile_text = profile_to_text(user["id"])
        run_job_matching_and_review(profile_text, groq_api_key, "profile")


def show_connections_tab(user):
    """LinkedIn-jaisa Connect feature — requests bhejo, accept/reject karo, connections dekho."""
    st.write("Doosre users ke sath connect karein — requests bhejein, accept/reject karein.")

    tab_people, tab_requests, tab_mine, tab_messages = st.tabs(
        ["🔍 People", "📥 Requests", "🤝 My Connections", "💬 Messages"]
    )

    # ---------------- People (sab users, connect button) ----------------
    with tab_people:
        others = list_other_users(user["id"])
        if not others:
            st.caption("Abhi tak koi aur user register nahi hua.")
        for person in others:
            status = get_connection_status(user["id"], person["id"])
            display_name = person["full_name"] or person["username"]

            with st.container(border=True):
                col1, col2 = st.columns([4, 2])
                with col1:
                    st.markdown(f"**{display_name}** (@{person['username']})")
                    if person["headline"]:
                        st.caption(person["headline"])
                with col2:
                    if status == "none":
                        if st.button("➕ Connect", key=f"connect_{person['id']}"):
                            send_connection_request(user["id"], person["id"])
                            st.rerun()
                    elif status == "pending_sent":
                        st.caption("⏳ Request bheji hui hai")
                    elif status == "pending_received":
                        st.caption("📥 Aapko request mili hai — 'Requests' tab dekhein")
                    elif status == "connected":
                        st.caption("✅ Connected")

    # ---------------- Requests (jo mujhe mili hain) ----------------
    with tab_requests:
        if st.button("🔄 Refresh", key="refresh_requests"):
            st.rerun()

        pending = get_pending_received_requests(user["id"])
        if not pending:
            st.caption("Koi pending request nahi hai.")
        for req in pending:
            display_name = req["full_name"] or req["username"]
            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(f"**{display_name}** (@{req['username']})")
                    if req["headline"]:
                        st.caption(req["headline"])
                with col2:
                    if st.button("✅ Accept", key=f"accept_{req['connection_id']}"):
                        respond_to_request(user["id"], req["user_id"], accept=True)
                        st.rerun()
                with col3:
                    if st.button("❌ Reject", key=f"reject_{req['connection_id']}"):
                        respond_to_request(user["id"], req["user_id"], accept=False)
                        st.rerun()

    # ---------------- My Connections ----------------
    with tab_mine:
        my_connections = get_my_connections(user["id"])
        if not my_connections:
            st.caption("Abhi tak koi connection nahi hai.")
        for conn in my_connections:
            display_name = conn["full_name"] or conn["username"]
            with st.container(border=True):
                col1, col2 = st.columns([4, 2])
                with col1:
                    st.markdown(f"**{display_name}** (@{conn['username']})")
                    if conn["headline"]:
                        st.caption(conn["headline"])
                with col2:
                    if st.button("🗑️ Remove", key=f"remove_{conn['user_id']}"):
                        remove_connection(user["id"], conn["user_id"])
                        st.rerun()


    # ---------------- Messages (chat with connections) ----------------
    with tab_messages:
        if st.button("🔄 Refresh", key="refresh_messages"):
            st.rerun()

        my_connections = get_my_connections(user["id"])

        if not my_connections:
            st.caption("Message karne ke liye pehle kisi se connect karein.")
        else:
            options = {f"{c['full_name'] or c['username']} (@{c['username']})": c["user_id"] for c in my_connections}
            selected_label = st.selectbox("Kis se baat karni hai?", list(options.keys()))
            other_user_id = options[selected_label]

            # Chat history dikhao
            convo = get_conversation(user["id"], other_user_id)
            chat_container = st.container(height=350)
            with chat_container:
                if not convo:
                    st.caption("Abhi tak koi message nahi. Neeche se baat shuru karein!")
                for m in convo:
                    role = "user" if m["sender_id"] == user["id"] else "assistant"
                    with st.chat_message(role):
                        st.write(m["content"])

            # Naya message bhejo (form use kiya taake tabs ke andar reliably kaam kare)
            with st.form(key=f"send_msg_form_{other_user_id}", clear_on_submit=True):
                new_message = st.text_input("Message likhein", placeholder=f"{selected_label} ko kya kehna hai...", label_visibility="collapsed")
                send_clicked = st.form_submit_button("📤 Send", type="primary")

                if send_clicked and new_message:
                    success, msg = send_message(user["id"], other_user_id, new_message)
                    if not success:
                        st.error(msg)
                    st.rerun()


def show_main_app():
    """Poora app, sirf logged-in users ke liye. Do tabs: Upload Resume, My Profile."""
    user = st.session_state.user

    # ---------------- Sidebar ----------------
    with st.sidebar:
        st.write(f"👋 **{user['username']}**")
        if st.button("Logout"):
            st.session_state.user = None
            st.rerun()

        st.divider()
        st.header("📂 Upload History")
        records = load_records(user["id"])
        if records:
            for r in reversed(records[-10:]):
                st.markdown(f"**{r['original_filename']}**")
                st.caption(r["uploaded_at"][:19].replace("T", " "))
                if r["top_matches"]:
                    top_job = r["top_matches"][0]
                    st.write(f"Top Match: {top_job['job']} ({top_job['score']}%)")
                st.markdown("---")
        else:
            st.write("Abhi tak koi resume upload nahi hua.")

    # AI-Powered Review ke liye Groq key app ke apne "Secrets" se aati hai,
    # user se mangwane ki zaroorat nahi (dekho: SECRETS_SETUP.md)
    try:
        groq_api_key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        groq_api_key = ""

    st.title("📄 Resume Job Matcher")

    tab_upload, tab_profile, tab_connections = st.tabs(["📤 Upload Resume", "👤 My Profile", "🤝 Connections"])

    with tab_upload:
        show_upload_resume_tab(user, groq_api_key)

    with tab_profile:
        show_profile_tab(user, groq_api_key)

    with tab_connections:
        show_connections_tab(user)


# ---------------- Main Router ----------------
if st.session_state.user is None:
    show_auth_screen()
else:
    show_main_app()
