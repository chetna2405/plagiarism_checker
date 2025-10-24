import streamlit as st
import os
from utils.file_loader import load_file
from utils.plagiarism import check_plagiarism
from utils.report import save_html_report

st.set_page_config(page_title="AI Plagiarism Checker", layout="wide")
st.title("📄 AI-Powered Plagiarism Checker")

st.sidebar.header("Reference Documents")
uploaded_refs = st.sidebar.file_uploader("Upload reference files (TXT, PDF, DOCX)", accept_multiple_files=True)

st.sidebar.header("Submissions")
uploaded_subs = st.sidebar.file_uploader("Upload submission files (TXT, PDF, DOCX)", accept_multiple_files=True)

threshold = st.sidebar.slider("Similarity Threshold", 0.5, 1.0, 0.65, 0.01)

if st.button("Check Plagiarism"):
    if not uploaded_subs or not uploaded_refs:
        st.warning("Please upload both reference and submission files.")
    else:
        os.makedirs("data/references", exist_ok=True)
        os.makedirs("data/submissions", exist_ok=True)
        os.makedirs("reports", exist_ok=True)

        # Load references
        reference_texts, reference_names = [], []
        for ref_file in uploaded_refs:
            path = os.path.join("data/references", ref_file.name)
            with open(path, "wb") as f: f.write(ref_file.getbuffer())
            reference_texts.append(load_file(path))
            reference_names.append(ref_file.name)

        # Process submissions
        for sub_file in uploaded_subs:
            path = os.path.join("data/submissions", sub_file.name)
            with open(path, "wb") as f: f.write(sub_file.getbuffer())
            submission_text = load_file(path)

            results = check_plagiarism(submission_text, reference_texts, threshold)
            submission_name = os.path.splitext(sub_file.name)[0]
            report_path = os.path.join("reports", f"{submission_name}_report.html")
            save_html_report(results, submission_name, reference_names)

            total_matches = len(results)
            total_sentences = len(submission_text.split("."))
            plagiarism_percent = (total_matches / max(total_sentences, 1)) * 100

            st.markdown(f"### Submission: {sub_file.name}")
            st.markdown(f"- Suspicious sentences: {total_matches}")
            st.markdown(f"- Plagiarism percentage: {plagiarism_percent:.2f}%")

            # Embed report
            with open(report_path, 'r', encoding='utf-8') as f: html_content = f.read()
            st.markdown("#### Plagiarism Report Preview:")
            st.components.v1.html(html_content, height=600, scrolling=True)

            # Download button
            with open(report_path, "rb") as file:
                st.download_button("Download HTML Report", file, f"{submission_name}_report.html", "text/html")

        st.success("✅ Plagiarism checking completed!")
