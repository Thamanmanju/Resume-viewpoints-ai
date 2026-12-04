import json
import os
from html import escape

import streamlit as st
from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, AuthenticationError, OpenAI, RateLimitError

from src.resume_insights.analyzer import analyze_resume
from src.resume_insights.document_parser import extract_text

load_dotenv()

st.set_page_config(
    page_title="Resume Insights AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
      html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
      .stApp { background: #f5f7fb; }
      [data-testid="stSidebar"] { background: #111827; }
      [data-testid="stSidebar"] * { color: #e5e7eb !important; }
      .hero {
        padding: 2rem 2.2rem; border-radius: 22px;
        background: linear-gradient(120deg, #111827 0%, #253b63 55%, #315c83 100%);
        color: white; margin-bottom: 1.5rem;
      }
      .hero h1 { font-family: 'Manrope', sans-serif; font-size: 2.25rem; margin: 0; color: white; }
      .hero p { color: #d5e1f0; margin: .55rem 0 0 0; font-size: 1.02rem; }
      .eyebrow { color: #9cc5ff; text-transform: uppercase; letter-spacing: .12em; font-size: .72rem; font-weight: 700; }
      .section-title { font-family: 'Manrope', sans-serif; color: #172033; font-size: 1.2rem; font-weight: 800; margin: .4rem 0 .8rem; }
      .tag { display: inline-block; padding: .35rem .65rem; margin: .18rem .18rem .18rem 0;
             border-radius: 999px; background: #e8efff; color: #244b8f; font-size: .82rem; font-weight: 600; }
      .soft-card { background: white; border: 1px solid #e7ebf2; border-radius: 16px; padding: 1rem 1.15rem; }
      .muted { color: #64748b; font-size: .9rem; }
      div.stButton > button[kind="primary"] { background: #315cce; border: 0; border-radius: 10px; font-weight: 700; }
      div[data-testid="stMetric"] { background: white; border: 1px solid #e7ebf2; padding: 1rem; border-radius: 14px; }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## ✦ Resume Insights AI")
    st.caption("AI-powered resume review workspace")
    st.divider()
    st.markdown("**Workflow**")
    st.markdown("1. Upload a resume")
    st.markdown("2. Add an optional job description")
    st.markdown("3. Generate structured insights")
    st.divider()
    st.caption("Your uploaded file is processed in memory and is not saved by this starter app.")
    st.caption("OpenAI API usage may incur charges.")

st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">Career intelligence workspace</div>
      <h1>Make your next application stronger.</h1>
      <p>Extract resume details, understand your strengths, and compare your profile with a target role.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

left, right = st.columns([1, 1], gap="large")
with left:
    st.markdown('<div class="section-title">01 · Upload your resume</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Choose a resume file",
        type=["pdf", "docx", "txt"],
        help="Supported formats: PDF, Word (.docx), and plain text. Maximum size: 10 MB.",
    )
    st.markdown('<p class="muted">Supported: PDF · DOCX · TXT</p>', unsafe_allow_html=True)

with right:
    st.markdown('<div class="section-title">02 · Target job (optional)</div>', unsafe_allow_html=True)
    job_description = st.text_area(
        "Paste the job description",
        height=155,
        placeholder="Paste the role responsibilities and requirements here to get a job-match analysis...",
        label_visibility="collapsed",
    )

analyze_clicked = st.button("✦  Analyze resume", type="primary", use_container_width=True)

if analyze_clicked:
    if uploaded_file is None:
        st.warning("Please upload a resume before starting the analysis.")
    elif not os.getenv("OPENAI_API_KEY"):
        st.error("OPENAI_API_KEY is missing. Add your key to the .env file, then restart the app.")
    else:
        try:
            with st.spinner("Reading your resume and generating insights..."):
                resume_text = extract_text(uploaded_file.getvalue(), uploaded_file.name)
                if len(resume_text.strip()) < 40:
                    raise ValueError(
                        "Very little text could be extracted. If this is a scanned PDF, run OCR on it first and upload a searchable PDF."
                    )
                result = analyze_resume(
                    resume_text=resume_text,
                    job_description=job_description.strip(),
                    client=OpenAI(),
                    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
                )
                st.session_state["resume_analysis"] = result
                st.session_state["source_filename"] = uploaded_file.name
        except AuthenticationError:
            st.error("OpenAI rejected the API key. Check that OPENAI_API_KEY in your .env file is correct.")
        except RateLimitError:
            st.error("The OpenAI API rate limit or available quota was reached. Check your API billing and limits, then try again.")
        except APIConnectionError:
            st.error("Could not connect to the OpenAI API. Check your internet connection and try again.")
        except APIStatusError as exc:
            st.error(f"OpenAI API returned an error (HTTP {exc.status_code}). Check the model name and API account.")
        except (ValueError, json.JSONDecodeError) as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(f"Unexpected error: {exc}")

result = st.session_state.get("resume_analysis")
if result:
    st.divider()
    st.markdown('<div class="section-title">03 · Resume insights</div>', unsafe_allow_html=True)
    st.caption(f"Analyzed file: {st.session_state.get('source_filename', 'Resume')}")

    name = result.get("candidate_name") or "Candidate"
    st.subheader(name)
    contact = " · ".join(
        value for value in [result.get("email", ""), result.get("phone", ""), result.get("location", "")]
        if value
    )
    st.caption(contact or "No contact details were identified in the document.")

    c1, c2, c3 = st.columns(3)
    c1.metric("Skills identified", len(result.get("skills", [])))
    c2.metric("Experience entries", len(result.get("experience", [])))
    c3.metric("Education entries", len(result.get("education", [])))

    st.markdown("#### Professional summary")
    st.write(result.get("professional_summary") or "No summary was identified.")

    st.markdown("#### Skills")
    skills = result.get("skills", [])
    if skills:
        st.markdown("".join(f'<span class="tag">{escape(str(s))}</span>' for s in skills), unsafe_allow_html=True)
    else:
        st.info("No skills were identified.")

    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        st.markdown("#### Work experience")
        experiences = result.get("experience", [])
        if experiences:
            for item in experiences:
                title = item.get("job_title") or "Role not specified"
                company = item.get("company") or "Company not specified"
                duration = item.get("duration") or ""
                with st.expander(f"{title} · {company} {('· ' + duration) if duration else ''}", expanded=True):
                    for bullet in item.get("highlights", []):
                        st.markdown(f"- {bullet}")
        else:
            st.info("No work experience entries were identified.")

    with col_b:
        st.markdown("#### Education")
        education = result.get("education", [])
        if education:
            for item in education:
                degree = item.get("degree") or "Qualification not specified"
                institution = item.get("institution") or "Institution not specified"
                year = item.get("year") or ""
                st.markdown(f"**{degree}**  \n{institution}  \n{year}")
        else:
            st.info("No education entries were identified.")

    st.markdown("#### Certifications and projects")
    p1, p2 = st.columns(2)
    with p1:
        st.markdown("**Certifications**")
        for item in result.get("certifications", []) or ["None identified"]:
            st.markdown(f"- {item}")
    with p2:
        st.markdown("**Projects**")
        projects = result.get("projects", [])
        if projects:
            for project in projects:
                st.markdown(f"**{project.get('name') or 'Project'}** — {project.get('description', '')}")
        else:
            st.write("None identified")

    st.markdown("#### Strengths and improvement suggestions")
    s1, s2 = st.columns(2)
    with s1:
        st.markdown("**Strengths**")
        for item in result.get("strengths", []) or ["No strengths identified"]:
            st.markdown(f"- {item}")
    with s2:
        st.markdown("**Suggestions**")
        for item in result.get("improvement_suggestions", []) or ["No suggestions generated"]:
            st.markdown(f"- {item}")

    match = result.get("job_match") or {}
    if job_description.strip():
        st.divider()
        st.markdown("#### Job description match")
        score = match.get("match_score")
        m1, m2, m3 = st.columns(3)
        m1.metric("Estimated match", f"{score}%" if isinstance(score, (int, float)) else "N/A")
        m2.metric("Matching skills", len(match.get("matching_skills", [])))
        m3.metric("Potential skill gaps", len(match.get("missing_skills", [])))
        if isinstance(score, (int, float)):
            st.progress(max(0, min(100, int(score))) / 100)
        st.write(match.get("summary") or "No match summary was returned.")
        mc1, mc2 = st.columns(2)
        with mc1:
            st.markdown("**Matching skills**")
            for item in match.get("matching_skills", []) or ["None identified"]:
                st.markdown(f"- {item}")
        with mc2:
            st.markdown("**Potential gaps**")
            for item in match.get("missing_skills", []) or ["None identified"]:
                st.markdown(f"- {item}")
        st.caption("The match score is an AI-generated estimate, not an official ATS score or a hiring decision.")

    st.download_button(
        "Download analysis as JSON",
        data=json.dumps(result, indent=2, ensure_ascii=False),
        file_name="resume_insights.json",
        mime="application/json",
    )
