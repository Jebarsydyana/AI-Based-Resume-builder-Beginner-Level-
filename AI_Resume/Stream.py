import os
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai
from docx import Document
from fpdf import FPDF

# Load environment variables from .env file
load_dotenv()

# Configure Gemini AI model
api_key = os.getenv("GOOGLE_GEMINI_API_KEY")
if not api_key:
    st.error("API key for Google Gemini is missing. Please add it to your .env file.")
    st.stop()

genai.configure(api_key=api_key)
model = model = genai.GenerativeModel("gemini-2.5-flash-lite")

# Define template for prompting the model
template = """
You are an AI Resume Builder that generates professional resumes based on user inputs. 
The user details are as follows:

Name: {name}
Email: {email}
Phone: {phone}
LinkedIn: {linkedin}
GitHub: {github}

Summary:
{summary}

Education:
{education}

Experience:
{experience}

Skills:
{skills}

Using the above details, create a well-structured and professional resume.
"""

# Function to get response from Gemini AI
def generate_resume(data):
    prompt = template.format(
        name=data["name"],
        email=data["email"],
        phone=data["phone"],
        linkedin=data.get("linkedin", "N/A"),
        github=data.get("github", "N/A"),
        summary=data["summary"],
        education=data["education"],
        experience=data["experience"],
        skills=data["skills"]
    )

    try:
        response = model.generate_content(prompt)
        if response:
            return response.text
        else:
            return "No response generated. Please check your inputs."
    except Exception as e:
        st.error(f"Error: {e}")
        return "Error generating resume. Please try again later."

# --- Helper to clean text for PDF ---
def clean_text(text):
    replacements = {
        "–": "-", "—": "-", "•": "*",
        "“": '"', "”": '"', "’": "'", "‘": "'",
        "…": "...",
    }
    for bad, good in replacements.items():
        text = text.replace(bad, good)
    return text.encode("latin-1", "replace").decode("latin-1")


# --- Create PDF Resume ---
def create_pdf_resume(data, resume_text):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    resume_text = clean_text(resume_text)

    # Title
    pdf.set_font("Arial", "B", 18)
    pdf.cell(0, 12, "Resume", ln=True, align="C")
    pdf.ln(10)

    # Contact Details
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, clean_text(data["name"]), ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, clean_text(f"+91 {data['phone']} | {data['email']}"), ln=True)
    pdf.cell(0, 8, clean_text(f"LinkedIn: {data['linkedin']}"), ln=True)
    pdf.cell(0, 8, clean_text(f"GitHub: {data['github']}"), ln=True)
    pdf.ln(8)

    # Add AI-generated content (split by sections)
    sections = ["Summary", "Education", "Experience", "Skills"]
    pdf.set_font("Arial", "", 12)
    current_section = None

    for line in resume_text.split("\n"):
        if not line.strip():
            continue

        # Detect section titles and format them
        if any(line.strip().startswith(sec) for sec in sections):
            pdf.ln(4)
            pdf.set_font("Arial", "B", 14)
            pdf.cell(0, 8, clean_text(line.strip()), ln=True)
            pdf.set_font("Arial", "", 12)
        else:
            pdf.multi_cell(0, 8, clean_text(line.strip()))

    filename = "generated_resume.pdf"
    pdf.output(filename)
    return filename

# Function to create DOCX resume
def create_docx_resume(resume_text):
    doc = Document()
    # Add bold title
    title = doc.add_heading('Resume', 0)
    title.bold = True

    # Create sections with bold subtitles
    sections = [
        ("Name", "Name"),
        ("Email", "Email"),
        ("Phone", "Phone"),
        ("LinkedIn", "LinkedIn"),
        ("GitHub", "GitHub"),
        ("Summary", "Summary"),
        ("Education", "Education"),
        ("Experience", "Experience"),
        ("Skills", "Skills"),
    ]

    # Split the generated resume into lines
    lines = resume_text.split("\n")
    
    # Helper function to extract content for a section
    def extract_section_content(section_name):
        section_content = ""
        for line in lines:
            if line.strip().lower().startswith(section_name.lower()):
                # Extract the content after the colon and strip spaces
                content = line.split(":", 1)[1].strip() if ":" in line else "No content available"
                section_content = content
                break
        return section_content

    # Add content for each section
    for section_title, section_key in sections:
        # Add bold subtitle for section
        doc.add_heading(section_title, level=1).bold = True
        
        # Extract the corresponding content for the section
        section_content = extract_section_content(section_key)
        
        # Add content to the document
        doc.add_paragraph(section_content)

    # Save to a DOCX file
    filename = "generated_resume.docx"
    doc.save(filename)
    return filename

# --- Streamlit UI ---
st.set_page_config(page_title="AI Resume Builder", page_icon="📄")

# Sidebar for input collection
st.sidebar.header("Enter Your Details")
data = {
    "name": st.sidebar.text_input("Full Name"),
    "email": st.sidebar.text_input("Email Address"),
    "phone": st.sidebar.text_input("Phone Number"),
    "linkedin": st.sidebar.text_input("LinkedIn Profile URL (Optional)"),
    "github": st.sidebar.text_input("GitHub Profile URL (Optional)"),
    "summary": st.sidebar.text_area("Professional Summary", "Experienced Software Engineer..."),
    "education": st.sidebar.text_area("Education", "B.Sc. in Computer Science, XYZ University, 2020"),
    "experience": st.sidebar.text_area("Experience", "Software Engineer at ABC Corp, 2020-2023..."),
    "skills": st.sidebar.text_area("Skills", "Python, Machine Learning, Data Analysis...")
}

# Main App
st.title("💼 AI Resume Builder")

if st.button("Generate Resume"):
    if not all(data.values()):
        st.error("⚠️ Please fill in all required fields.")
    else:
        with st.spinner("Generating professional resume..."):
            resume_text = generate_resume(data)
            st.markdown("### 🧾 Generated Resume")
            st.text_area("Your Resume Preview", resume_text, height=400)
            
            # Create DOCX file
            #filename = create_docx_resume(resume_text)
            #Create PDF file
            filename = create_pdf_resume(data, resume_text)
            
             # Download button
            st.download_button(
                label="⬇️ Download Resume (PDF)",
                data=open(filename, "rb").read(),
                file_name=filename,
                mime="application/pdf"
            )

# Footer
st.markdown("""
<hr>
<div style='text-align: center;'>
Built with ❤️ using Streamlit and Google Gemini AI
</div>
""", unsafe_allow_html=True)
#venv activation
#source .venv/bin/activate
#run command
#streamlit run Stream.py