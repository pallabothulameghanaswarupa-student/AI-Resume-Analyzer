from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from pypdf import PdfReader

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase.pdfmetrics import stringWidth

import re
import tempfile


app = Flask(__name__)
CORS(app)


# ============================================================
# HOME
# ============================================================

@app.route("/")
def home():
    return "AI Resume Analyzer Backend is Running!"


# ============================================================
# RESUME UPLOAD + ANALYSIS
# ============================================================

@app.route("/upload", methods=["POST"])
def upload_resume():

    if "resume" not in request.files:
        return jsonify({
            "error": "No resume file uploaded"
        }), 400

    file = request.files["resume"]

    job_description = request.form.get(
        "job_description",
        ""
    )

    # --------------------------------------------------------
    # READ PDF
    # --------------------------------------------------------

    try:

        reader = PdfReader(file)

        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

    except Exception as e:

        return jsonify({
            "error": f"Unable to read PDF: {str(e)}"
        }), 400

    resume_text = text.lower()
    job_text = job_description.lower()

    # --------------------------------------------------------
    # EMAIL
    # --------------------------------------------------------

    email_pattern = (
        r"[A-Za-z0-9._%+-]+"
        r"\s*@\s*"
        r"[A-Za-z0-9.-]+"
        r"\s*\.\s*"
        r"[A-Za-z]{2,}"
    )

    email_match = re.search(
        email_pattern,
        text
    )

    # --------------------------------------------------------
    # PHONE
    # --------------------------------------------------------

    phone_match = re.search(
        r"(\+91[\s-]?)?[6-9]\d{9}",
        text
    )

    # --------------------------------------------------------
    # SKILLS
    # --------------------------------------------------------

    skills_list = [
        "Python",
        "Java",
        "C",
        "C++",
        "JavaScript",
        "React",
        "Node.js",
        "MongoDB",
        "SQL",
        "HTML",
        "CSS",
        "Machine Learning",
        "Data Structures",
        "Git",
        "GitHub",
        "Flask",
        "Django",
        "AWS",
        "Docker",
        "REST API",
        "TypeScript"
    ]

    found_skills = []

    for skill in skills_list:

        if skill.lower() in resume_text:
            found_skills.append(skill)

    # --------------------------------------------------------
    # JOB SKILLS
    # --------------------------------------------------------

    matching_skills = []
    missing_skills = []

    if job_description.strip():

        for skill in skills_list:

            skill_lower = skill.lower()

            if skill_lower in job_text:

                if skill_lower in resume_text:
                    matching_skills.append(skill)

                else:
                    missing_skills.append(skill)

    # --------------------------------------------------------
    # SKILLS MATCH
    # --------------------------------------------------------

    total_job_skills = (
        len(matching_skills)
        + len(missing_skills)
    )

    skills_match = 0

    if total_job_skills > 0:

        skills_match = round(
            (
                len(matching_skills)
                / total_job_skills
            ) * 100
        )

    # --------------------------------------------------------
    # EDUCATION MATCH
    # --------------------------------------------------------

    education_match = 0

    if job_description.strip():

        if (
            "education" in resume_text
            or "b.tech" in resume_text
            or "btech" in resume_text
            or "bachelor" in resume_text
            or "degree" in resume_text
        ):

            if (
                "degree" in job_text
                or "b.tech" in job_text
                or "btech" in job_text
                or "bachelor" in job_text
                or "graduate" in job_text
            ):

                education_match = 100

            else:

                education_match = 70

    # --------------------------------------------------------
    # PROJECT MATCH
    # --------------------------------------------------------

    project_match = 0

    if job_description.strip():

        if "project" in resume_text:

            project_match = 100

        elif "project" in job_text:

            project_match = 0

        else:

            project_match = 70

    # --------------------------------------------------------
    # EXPERIENCE MATCH
    # --------------------------------------------------------

    experience_match = 0

    if job_description.strip():

        has_experience = (
            "experience" in resume_text
            or "internship" in resume_text
        )

        job_needs_experience = (
            "experience" in job_text
            or "internship" in job_text
            or "developer" in job_text
            or "engineer" in job_text
        )

        if has_experience and job_needs_experience:

            experience_match = 100

        elif not job_needs_experience:

            experience_match = 70

        else:

            experience_match = 0

    # --------------------------------------------------------
    # OVERALL JOB MATCH
    # --------------------------------------------------------

    match_values = []

    if total_job_skills > 0:

        match_values.append(
            skills_match
        )

    if job_description.strip():

        match_values.append(
            education_match
        )

        match_values.append(
            project_match
        )

        match_values.append(
            experience_match
        )

    overall_job_match = 0

    if match_values:

        overall_job_match = round(
            sum(match_values)
            / len(match_values)
        )

    # --------------------------------------------------------
    # RESUME SCORE
    # --------------------------------------------------------

    score = 0

    strengths = []
    suggestions = []

    # Email
    if email_match:

        score += 15

        strengths.append(
            "Email is included"
        )

    else:

        suggestions.append(
            "Add a professional email address"
        )

    # Phone
    if phone_match:

        score += 15

        strengths.append(
            "Phone number is included"
        )

    else:

        suggestions.append(
            "Add a phone number"
        )

    # Skills
    if found_skills:

        score += 20

        strengths.append(
            "Technical skills are included"
        )

    else:

        suggestions.append(
            "Add relevant technical skills"
        )

    # Education
    if (
        "education" in resume_text
        or "b.tech" in resume_text
        or "btech" in resume_text
        or "degree" in resume_text
    ):

        score += 15

        strengths.append(
            "Education section is included"
        )

    else:

        suggestions.append(
            "Add an education section"
        )

    # Projects
    if "project" in resume_text:

        score += 15

        strengths.append(
            "Projects are included"
        )

    else:

        suggestions.append(
            "Add at least one project"
        )

    # Certifications
    if (
        "certificate" in resume_text
        or "certification" in resume_text
    ):

        score += 10

        strengths.append(
            "Certifications are included"
        )

    else:

        suggestions.append(
            "Add relevant certifications if you have them"
        )

    # Experience
    if (
        "experience" in resume_text
        or "internship" in resume_text
    ):

        score += 10

        strengths.append(
            "Experience or internship is included"
        )

    else:

        suggestions.append(
            "Add internship or experience details if available"
        )

    # --------------------------------------------------------
    # IMPROVEMENT SUGGESTIONS
    # --------------------------------------------------------

    improvement_suggestions = []

    if missing_skills:

        improvement_suggestions.append(
            "Consider adding these job-related skills "
            "if you genuinely have experience with them: "
            + ", ".join(missing_skills)
        )

    if "summary" not in resume_text:

        improvement_suggestions.append(
            "Add a short professional summary "
            "at the beginning of your resume."
        )

    if "project" not in resume_text:

        improvement_suggestions.append(
            "Add relevant academic or personal projects "
            "with a short description of your contribution."
        )

    if (
        "experience" not in resume_text
        and "internship" not in resume_text
    ):

        improvement_suggestions.append(
            "If you have completed internships, "
            "include them with your role and key work."
        )

    if "github" not in resume_text:

        improvement_suggestions.append(
            "Consider adding your GitHub profile "
            "if it contains relevant projects."
        )

    if job_description.strip():

        if overall_job_match < 60:

            improvement_suggestions.append(
                "Your current job match is below 60%. "
                "Review the job description and highlight "
                "relevant skills and projects you actually have."
            )

        else:

            improvement_suggestions.append(
                "Your resume has a reasonable match with this job. "
                "Keep the most relevant skills and projects easy to find."
            )

    # --------------------------------------------------------
    # RETURN ANALYSIS
    # --------------------------------------------------------

    return jsonify({

        "message":
            "Resume analyzed successfully!",

        "email":
            email_match.group(0)
            if email_match
            else "Not found",

        "phone":
            phone_match.group(0)
            if phone_match
            else "Not found",

        "skills":
            found_skills,

        "score":
            score,

        "strengths":
            strengths,

        "suggestions":
            suggestions,

        "improvement_suggestions":
            improvement_suggestions,

        "matching_skills":
            matching_skills,

        "missing_skills":
            missing_skills,

        "skills_match":
            skills_match,

        "education_match":
            education_match,

        "project_match":
            project_match,

        "experience_match":
            experience_match,

        "job_match_percentage":
            overall_job_match,

        "text":
            text
    })


# ============================================================
# PROFESSIONAL PDF REPORT
# ============================================================

@app.route("/download-report", methods=["POST"])
def download_report():

    data = request.get_json()

    if not data:

        return jsonify({
            "error": "No analysis data received"
        }), 400

    # --------------------------------------------------------
    # DATA
    # --------------------------------------------------------

    score = data.get(
        "score",
        0
    )

    job_match = data.get(
        "job_match_percentage",
        0
    )

    email = data.get(
        "email",
        "Not found"
    )

    phone = data.get(
        "phone",
        "Not found"
    )

    skills = data.get(
        "skills",
        []
    )

    matching_skills = data.get(
        "matching_skills",
        []
    )

    missing_skills = data.get(
        "missing_skills",
        []
    )

    strengths = data.get(
        "strengths",
        []
    )

    suggestions = data.get(
        "suggestions",
        []
    )

    improvements = data.get(
        "improvement_suggestions",
        []
    )

    skills_match = data.get(
        "skills_match",
        0
    )

    education_match = data.get(
        "education_match",
        0
    )

    project_match = data.get(
        "project_match",
        0
    )

    experience_match = data.get(
        "experience_match",
        0
    )

    # --------------------------------------------------------
    # CREATE TEMP PDF
    # --------------------------------------------------------

    temp_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    )

    file_path = temp_file.name

    temp_file.close()

    # --------------------------------------------------------
    # CREATE PDF
    # --------------------------------------------------------

    pdf = canvas.Canvas(
        file_path,
        pagesize=A4
    )

    width, height = A4

    # --------------------------------------------------------
    # PROFESSIONAL COLORS
    # --------------------------------------------------------

    NAVY = colors.HexColor(
        "#17132B"
    )

    NAVY_LIGHT = colors.HexColor(
        "#292344"
    )

    PINK = colors.HexColor(
        "#E88BBF"
    )

    LIGHT_PINK = colors.HexColor(
        "#FCEAF4"
    )

    PURPLE = colors.HexColor(
        "#9B7AEF"
    )

    LIGHT_PURPLE = colors.HexColor(
        "#F0ECFF"
    )

    TEXT = colors.HexColor(
        "#252236"
    )

    MUTED = colors.HexColor(
        "#737083"
    )

    BORDER = colors.HexColor(
        "#E7E4EE"
    )

    WHITE = colors.white

    GREEN = colors.HexColor(
        "#16A34A"
    )

    LIGHT_GREEN = colors.HexColor(
        "#ECFDF3"
    )

    ORANGE = colors.HexColor(
        "#D97706"
    )

    LIGHT_ORANGE = colors.HexColor(
        "#FFF7E8"
    )

    RED = colors.HexColor(
        "#DC2626"
    )

    LIGHT_RED = colors.HexColor(
        "#FFF1F2"
    )

    # --------------------------------------------------------
    # PAGE NUMBER
    # --------------------------------------------------------

    page_number = 1

    # --------------------------------------------------------
    # BACKGROUND
    # --------------------------------------------------------

    def draw_background():

        pdf.setFillColor(
            colors.HexColor("#FBFAFD")
        )

        pdf.rect(
            0,
            0,
            width,
            height,
            fill=1,
            stroke=0
        )

    # --------------------------------------------------------
    # HEADER
    # --------------------------------------------------------

    def draw_header():

        pdf.setFillColor(
            WHITE
        )

        pdf.rect(
            0,
            height - 82,
            width,
            82,
            fill=1,
            stroke=0
        )

        pdf.setStrokeColor(
            BORDER
        )

        pdf.setLineWidth(
            0.8
        )

        pdf.line(
            40,
            height - 82,
            width - 40,
            height - 82
        )

        # AI LOGO
        pdf.setFillColor(
            NAVY
        )

        pdf.roundRect(
            40,
            height - 65,
            42,
            32,
            9,
            fill=1,
            stroke=0
        )

        pdf.setFillColor(
            WHITE
        )

        pdf.setFont(
            "Helvetica-Bold",
            12
        )

        pdf.drawCentredString(
            61,
            height - 53,
            "AI"
        )

        # BRAND
        pdf.setFillColor(
            NAVY
        )

        pdf.setFont(
            "Helvetica-Bold",
            16
        )

        pdf.drawString(
            94,
            height - 49,
            "AI Resume Analyzer"
        )

        pdf.setFillColor(
            MUTED
        )

        pdf.setFont(
            "Helvetica",
            8
        )

        pdf.drawString(
            94,
            height - 63,
            "Professional Resume Analysis Report"
        )

        # RIGHT LABEL
        pdf.setFillColor(
            PURPLE
        )

        pdf.setFont(
            "Helvetica-Bold",
            8
        )

        pdf.drawRightString(
            width - 40,
            height - 49,
            "AI-POWERED INSIGHTS"
        )

    # --------------------------------------------------------
    # FOOTER
    # --------------------------------------------------------

    def draw_footer():

        pdf.setStrokeColor(
            BORDER
        )

        pdf.setLineWidth(
            0.7
        )

        pdf.line(
            40,
            38,
            width - 40,
            38
        )

        pdf.setFont(
            "Helvetica",
            7.5
        )

        pdf.setFillColor(
            MUTED
        )

        pdf.drawString(
            40,
            24,
            "AI Resume Analyzer"
        )

        pdf.drawRightString(
            width - 40,
            24,
            f"Page {page_number}"
        )

    # --------------------------------------------------------
    # NEW PAGE
    # --------------------------------------------------------

    def new_page():

        nonlocal page_number

        pdf.showPage()

        page_number += 1

        draw_background()
        draw_header()
        draw_footer()

    # --------------------------------------------------------
    # WRAPPED TEXT
    # --------------------------------------------------------

    def wrapped_text(
        text,
        x=45,
        max_width=500,
        font="Helvetica",
        size=9,
        color=TEXT,
        gap=14
    ):

        nonlocal y

        words = str(text).split()

        line = ""

        pdf.setFont(
            font,
            size
        )

        pdf.setFillColor(
            color
        )

        for word in words:

            test_line = (
                line + " " + word
            ).strip()

            if stringWidth(
                test_line,
                font,
                size
            ) <= max_width:

                line = test_line

            else:

                if line:

                    if y < 65:

                        new_page()

                        y = height - 115

                    pdf.drawString(
                        x,
                        y,
                        line
                    )

                    y -= gap

                line = word

        if line:

            if y < 65:

                new_page()

                y = height - 115

            pdf.drawString(
                x,
                y,
                line
            )

            y -= gap

    # --------------------------------------------------------
    # SECTION TITLE
    # --------------------------------------------------------

    def section_heading(title):

        nonlocal y

        if y < 110:

            new_page()

            y = height - 115

        pdf.setFillColor(
            NAVY
        )

        pdf.setFont(
            "Helvetica-Bold",
            11
        )

        pdf.drawString(
            45,
            y,
            title.upper()
        )

        pdf.setStrokeColor(
            PINK
        )

        pdf.setLineWidth(
            2
        )

        pdf.line(
            45,
            y - 7,
            78,
            y - 7
        )

        y -= 27

    # --------------------------------------------------------
    # SCORE STATUS
    # --------------------------------------------------------

    def score_status(value):

        if value >= 80:
            return "Excellent", GREEN

        if value >= 60:
            return "Good", PURPLE

        if value >= 40:
            return "Needs Improvement", ORANGE

        return "Needs Attention", RED

    # --------------------------------------------------------
    # START PDF
    # --------------------------------------------------------

    draw_background()
    draw_header()
    draw_footer()

    y = height - 115

    # ========================================================
    # TITLE
    # ========================================================

    pdf.setFillColor(
        NAVY
    )

    pdf.setFont(
        "Helvetica-Bold",
        24
    )

    pdf.drawString(
        45,
        y,
        "Resume Analysis"
    )

    y -= 19

    pdf.setFillColor(
        MUTED
    )

    pdf.setFont(
        "Helvetica",
        9
    )

    pdf.drawString(
        45,
        y,
        "A structured overview of your resume quality and job compatibility."
    )

    y -= 35

    # ========================================================
    # SCORE CARDS
    # ========================================================

    card_width = 245
    card_height = 105

    # Resume Score Card
    pdf.setFillColor(
        WHITE
    )

    pdf.roundRect(
        45,
        y - card_height,
        card_width,
        card_height,
        12,
        fill=1,
        stroke=0
    )

    pdf.setStrokeColor(
        BORDER
    )

    pdf.roundRect(
        45,
        y - card_height,
        card_width,
        card_height,
        12,
        fill=0,
        stroke=1
    )

    pdf.setFillColor(
        MUTED
    )

    pdf.setFont(
        "Helvetica-Bold",
        8
    )

    pdf.drawString(
        62,
        y - 25,
        "RESUME SCORE"
    )

    pdf.setFillColor(
        PINK
    )

    pdf.setFont(
        "Helvetica-Bold",
        34
    )

    pdf.drawString(
        62,
        y - 67,
        str(score)
    )

    pdf.setFillColor(
        MUTED
    )

    pdf.setFont(
        "Helvetica",
        10
    )

    pdf.drawString(
        106,
        y - 63,
        "/ 100"
    )

    status_text, status_color = score_status(
        score
    )

    pdf.setFillColor(
        status_color
    )

    pdf.setFont(
        "Helvetica-Bold",
        8
    )

    pdf.drawString(
        62,
        y - 88,
        status_text
    )

    # Job Match Card
    x2 = 305

    pdf.setFillColor(
        WHITE
    )

    pdf.roundRect(
        x2,
        y - card_height,
        card_width,
        card_height,
        12,
        fill=1,
        stroke=0
    )

    pdf.setStrokeColor(
        BORDER
    )

    pdf.roundRect(
        x2,
        y - card_height,
        card_width,
        card_height,
        12,
        fill=0,
        stroke=1
    )

    pdf.setFillColor(
        MUTED
    )

    pdf.setFont(
        "Helvetica-Bold",
        8
    )

    pdf.drawString(
        x2 + 17,
        y - 25,
        "JOB COMPATIBILITY"
    )

    pdf.setFillColor(
        PURPLE
    )

    pdf.setFont(
        "Helvetica-Bold",
        34
    )

    pdf.drawString(
        x2 + 17,
        y - 67,
        f"{job_match}%"
    )

    job_status, job_status_color = score_status(
        job_match
    )

    pdf.setFillColor(
        job_status_color
    )

    pdf.setFont(
        "Helvetica-Bold",
        8
    )

    pdf.drawString(
        x2 + 17,
        y - 88,
        job_status
    )

    y -= card_height + 35

    # ========================================================
    # CONTACT
    # ========================================================

    section_heading(
        "Contact Information"
    )

    contact_height = 60

    pdf.setFillColor(
        WHITE
    )

    pdf.roundRect(
        45,
        y - contact_height,
        width - 90,
        contact_height,
        10,
        fill=1,
        stroke=0
    )

    pdf.setStrokeColor(
        BORDER
    )

    pdf.roundRect(
        45,
        y - contact_height,
        width - 90,
        contact_height,
        10,
        fill=0,
        stroke=1
    )

    pdf.setFillColor(
        MUTED
    )

    pdf.setFont(
        "Helvetica-Bold",
        7.5
    )

    pdf.drawString(
        60,
        y - 20,
        "EMAIL"
    )

    pdf.drawString(
        310,
        y - 20,
        "PHONE"
    )

    pdf.setFillColor(
        TEXT
    )

    pdf.setFont(
        "Helvetica",
        9
    )

    pdf.drawString(
        60,
        y - 40,
        str(email)
    )

    pdf.drawString(
        310,
        y - 40,
        str(phone)
    )

    y -= contact_height + 28

    # ========================================================
    # JOB MATCH ANALYSIS
    # ========================================================

    section_heading(
        "Job Match Analysis"
    )

    match_data = [
        ("Skills", skills_match),
        ("Education", education_match),
        ("Projects", project_match),
        ("Experience", experience_match)
    ]

    for label, value in match_data:

        if y < 90:

            new_page()

            y = height - 115

        pdf.setFillColor(
            TEXT
        )

        pdf.setFont(
            "Helvetica",
            8.5
        )

        pdf.drawString(
            45,
            y,
            label
        )

        # Background bar
        pdf.setFillColor(
            colors.HexColor("#ECEAF1")
        )

        pdf.roundRect(
            125,
            y - 4,
            330,
            9,
            4,
            fill=1,
            stroke=0
        )

        progress_width = (
            330
            * max(
                0,
                min(
                    100,
                    value
                )
            )
            / 100
        )

        pdf.setFillColor(
            PINK if value >= 60 else PURPLE
        )

        if progress_width > 0:

            pdf.roundRect(
                125,
                y - 4,
                progress_width,
                9,
                4,
                fill=1,
                stroke=0
            )

        pdf.setFillColor(
            TEXT
        )

        pdf.setFont(
            "Helvetica-Bold",
            8
        )

        pdf.drawRightString(
            width - 45,
            y,
            f"{value}%"
        )

        y -= 25

    y -= 8

    # ========================================================
    # SKILLS
    # ========================================================

    section_heading(
        "Skills Detected"
    )

    if skills:

        x = 45

        for skill in skills:

            pill_width = (
                stringWidth(
                    skill,
                    "Helvetica-Bold",
                    8
                )
                + 22
            )

            if x + pill_width > width - 45:

                x = 45
                y -= 29

            if y < 70:

                new_page()

                y = height - 115
                x = 45

            pdf.setFillColor(
                LIGHT_PURPLE
            )

            pdf.roundRect(
                x,
                y - 17,
                pill_width,
                22,
                10,
                fill=1,
                stroke=0
            )

            pdf.setFillColor(
                PURPLE
            )

            pdf.setFont(
                "Helvetica-Bold",
                8
            )

            pdf.drawCentredString(
                x + pill_width / 2,
                y - 10,
                skill
            )

            x += pill_width + 7

        y -= 35

    else:

        wrapped_text(
            "No technical skills were detected.",
            color=MUTED
        )

    # ========================================================
    # JOB SKILL ALIGNMENT
    # ========================================================

    section_heading(
        "Job Skill Alignment"
    )

    wrapped_text(
        "Matching skills: "
        + (
            ", ".join(matching_skills)
            if matching_skills
            else "None detected"
        ),
        color=GREEN
    )

    y -= 4

    wrapped_text(
        "Missing skills: "
        + (
            ", ".join(missing_skills)
            if missing_skills
            else "None detected"
        ),
        color=RED
    )

    y -= 12

    # ========================================================
    # STRENGTHS
    # ========================================================

    section_heading(
        "Strengths"
    )

    if strengths:

        for item in strengths:

            if y < 90:

                new_page()

                y = height - 115

            pdf.setFillColor(
                LIGHT_GREEN
            )

            pdf.roundRect(
                45,
                y - 30,
                width - 90,
                36,
                8,
                fill=1,
                stroke=0
            )

            pdf.setFillColor(
                GREEN
            )

            pdf.setFont(
                "Helvetica-Bold",
                10
            )

            pdf.drawString(
                58,
                y - 16,
                "✓"
            )

            wrapped_text(
                item,
                x=78,
                max_width=455,
                size=8.5
            )

            y -= 7

    else:

        wrapped_text(
            "No specific strengths were detected.",
            color=MUTED
        )

    y -= 10

    # ========================================================
    # SUGGESTIONS
    # ========================================================

    section_heading(
        "Suggestions"
    )

    if suggestions:

        for item in suggestions:

            if y < 90:

                new_page()

                y = height - 115

            pdf.setFillColor(
                LIGHT_ORANGE
            )

            pdf.roundRect(
                45,
                y - 30,
                width - 90,
                36,
                8,
                fill=1,
                stroke=0
            )

            pdf.setFillColor(
                ORANGE
            )

            pdf.setFont(
                "Helvetica-Bold",
                10
            )

            pdf.drawString(
                58,
                y - 16,
                "!"
            )

            wrapped_text(
                item,
                x=78,
                max_width=455,
                size=8.5
            )

            y -= 7

    else:

        wrapped_text(
            "No additional suggestions.",
            color=MUTED
        )

    y -= 10

    # ========================================================
    # RESUME IMPROVEMENTS
    # ========================================================

    section_heading(
        "Recommended Improvements"
    )

    if improvements:

        for index, item in enumerate(
            improvements,
            start=1
        ):

            if y < 90:

                new_page()

                y = height - 115

            # Number circle
            pdf.setFillColor(
                PURPLE
            )

            pdf.circle(
                56,
                y - 5,
                10,
                fill=1,
                stroke=0
            )

            pdf.setFillColor(
                WHITE
            )

            pdf.setFont(
                "Helvetica-Bold",
                7
            )

            pdf.drawCentredString(
                56,
                y - 8,
                str(index)
            )

            wrapped_text(
                item,
                x=78,
                max_width=455,
                size=8.5
            )

            y -= 8

    else:

        wrapped_text(
            "Your resume looks good based on the current analysis.",
            color=MUTED
        )

    # ========================================================
    # FINAL NEXT STEP CARD
    # ========================================================

    if y < 135:

        new_page()

        y = height - 115

    y -= 15

    pdf.setFillColor(
        NAVY
    )

    pdf.roundRect(
        45,
        y - 75,
        width - 90,
        75,
        12,
        fill=1,
        stroke=0
    )

    pdf.setFillColor(
        PINK
    )

    pdf.setFont(
        "Helvetica-Bold",
        11
    )

    pdf.drawString(
        62,
        y - 25,
        "Next Step"
    )

    pdf.setFillColor(
        colors.HexColor("#D8D5E2")
    )

    pdf.setFont(
        "Helvetica",
        8.5
    )

    pdf.drawString(
        62,
        y - 44,
        "Use these insights to improve your resume"
    )

    pdf.drawString(
        62,
        y - 58,
        "and tailor it carefully for each job application."
    )

    # ========================================================
    # SAVE
    # ========================================================

    pdf.save()

    return send_file(
        file_path,
        as_attachment=True,
        download_name="AI_Resume_Analysis_Report.pdf",
        mimetype="application/pdf"
    )


# ============================================================
# RUN SERVER
# ============================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )