import re
import spacy
import pdfplumber
import docx

nlp = spacy.load("en_core_web_sm")

SKILL_KEYWORDS = [
    "python", "java", "django", "flask", "react", "angular", "sql",
    "postgresql", "mysql", "mongodb", "docker", "kubernetes", "aws",
    "azure", "git", "machine learning", "deep learning", "nlp",
    "tensorflow", "pytorch", "spacy", "pandas", "numpy", "html", "css",
    "javascript", "node.js", "rest api", "spring boot", "c++", "c#",
    "linux", "ci/cd", "tableau", "power bi", "excel"
]

EDUCATION_KEYWORDS = [
    "bachelor", "master", "b.tech", "m.tech", "b.sc", "m.sc", "bca",
    "mca", "phd", "mba", "diploma", "b.e", "m.e", "degree", "university",
    "college", "institute"
]

EMAIL_REGEX = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
PHONE_REGEX = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3,4}\)?[-.\s]?\d{3}[-.\s]?\d{3,4}'


def extract_text_from_pdf(file_path):
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs])


def extract_text(file_path):
    if file_path.lower().endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    elif file_path.lower().endswith(".docx"):
        return extract_text_from_docx(file_path)
    else:
        raise ValueError("Unsupported file format. Use PDF or DOCX.")


def extract_name(text, doc):
    first_lines = "\n".join(text.split("\n")[:5])
    doc_lines = nlp(first_lines)

    for ent in doc_lines.ents:
        if ent.label_ == "PERSON":
            name = ent.text.strip()
            name = re.split(r'[\|@\d]', name)[0]
            name = re.sub(r'[+\-,;:]+$', '', name).strip()
            name = fix_concatenated_words(name)
            if name:
                return name

    for line in text.split("\n"):
        line = line.strip()
        if line:
            line = re.split(r'[\|@\d]', line)[0]
            line = re.sub(r'[+\-,;:]+$', '', line).strip()
            line = fix_concatenated_words(line)
            if line:
                return line
    return None




def extract_email(text):
    match = re.search(EMAIL_REGEX, text)
    return match.group(0) if match else None


def extract_phone(text):
    match = re.search(PHONE_REGEX, text)
    return match.group(0).strip() if match else None


def extract_skills(text):
    text_lower = text.lower()
    found_skills = set()
    for skill in SKILL_KEYWORDS:
        if re.search(r'\b' + re.escape(skill) + r'\b', text_lower):
            found_skills.add(skill)
    return ", ".join(sorted(found_skills))


def fix_concatenated_words(text):
    """Insert spaces between words that got merged due to PDF extraction issues."""
    # Insert space between lowercase->uppercase transitions (e.g., "SagiRamakrishnam" -> "Sagi Ramakrishnam")
    text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
    # Insert space between letter and digit transitions (e.g., "CGPA:9.22" stays, but "2023Present" -> "2023 Present")
    text = re.sub(r'([a-zA-Z])(\d)', r'\1 \2', text)
    text = re.sub(r'(\d)([a-zA-Z])', r'\1 \2', text)
    return text


def extract_education(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    edu_lines = []

    for line in lines:
        line_lower = line.lower()
        if any(keyword in line_lower for keyword in EDUCATION_KEYWORDS):
            cleaned = fix_concatenated_words(line)
            cleaned = re.sub(r'\s{2,}', ' ', cleaned)
            cleaned = cleaned.strip(" ;,-")
            if cleaned and cleaned not in edu_lines:
                edu_lines.append(cleaned)

    return "; ".join(edu_lines[:5])


import re
from datetime import datetime

MONTH_MAP = {
    'jan': 1, 'january': 1, 'feb': 2, 'february': 2, 'mar': 3, 'march': 3,
    'apr': 4, 'april': 4, 'may': 5, 'jun': 6, 'june': 6, 'jul': 7, 'july': 7,
    'aug': 8, 'august': 8, 'sep': 9, 'sept': 9, 'september': 9,
    'oct': 10, 'october': 10, 'nov': 11, 'november': 11, 'dec': 12, 'december': 12
}

def extract_experience_years(text):
    text = text.lower()
    text = text.replace('\xa0', ' ')

    # 1. Direct phrase: "3 years experience" / "6 months experience"
    pattern = r'(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)\s*(?:of)?\s*experience'
    match = re.search(pattern, text)
    if match:
        years_float = float(match.group(1))
        years = int(years_float)
        months = round((years_float - years) * 12)
        return years, months

    month_pattern = r'(\d+(?:\.\d+)?)\+?\s*(?:months|mos)\s*(?:of)?\s*experience'
    match = re.search(month_pattern, text)
    if match:
        total_months = int(float(match.group(1)))
        return total_months // 12, total_months % 12

    # 2. Month-Year to Month-Year ranges (e.g. "nov2025–jan2026" - no spaces!)
    month_names = '|'.join(MONTH_MAP.keys())
    my_range_pattern = rf'({month_names})\s*(20\d{{2}})\s*[-–—]+\s*(present|(?:{month_names})\s*20\d{{2}})'
    my_matches = re.findall(my_range_pattern, text)

    if my_matches:
        now = datetime.now()
        total_months_sum = 0
        for start_month_str, start_year, end_part in my_matches:
            start_month = MONTH_MAP[start_month_str]
            start_year = int(start_year)

            if end_part == 'present':
                end_month, end_year = now.month, now.year
            else:
                em_match = re.match(rf'({month_names})\s*(20\d{{2}})', end_part)
                end_month = MONTH_MAP[em_match.group(1)]
                end_year = int(em_match.group(2))

            diff_months = (end_year - start_year) * 12 + (end_month - start_month)+1
            if diff_months > 0:
                total_months_sum += diff_months

        if total_months_sum > 0:
            return total_months_sum // 12, total_months_sum % 12

    # 3. Fallback: Year-only ranges (e.g. "2023-present")
    range_pattern = r'(20\d{2})\s*[-–—to]+\s*(present|20\d{2})'
    matches = re.findall(range_pattern, text)
    if matches:
        current_year = datetime.now().year
        max_years = 0
        for start, end in matches:
            start_year = int(start)
            end_year = current_year if end == "present" else int(end)
            years = end_year - start_year
            if years > max_years:
                max_years = years
        if max_years > 0:
            return max_years, 0

    return None, None


def parse_resume(file_path):
    text = extract_text(file_path)
    doc = nlp(text)

    years, months = extract_experience_years(text)

    return {
        "name": extract_name(text, doc),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text),
        "education": extract_education(text),
        "experience_years": years,
        "experience_months": months,
        "raw_text": text,
    }