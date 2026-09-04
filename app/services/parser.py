import re
import io
from typing import Dict, Any, Optional, List
from pypdf import PdfReader
import docx
from app.services.skill_extractor import skill_extractor


class ResumeParser:
    """Extracts raw text, contact information, sections, and metadata from resumes in PDF, DOCX, or TXT formats."""

    EMAIL_REGEX = re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+')
    # Matches international and US/UK/India phone formats
    PHONE_REGEX = re.compile(r'(?:(?:\+|00)\d{1,3}[\s.-]*)?(?:\(?\d{2,4}\)?[\s.-]*)?\d{3,5}[\s.-]*\d{3,5}')
    LINKEDIN_REGEX = re.compile(r'(?:https?://)?(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+', re.IGNORECASE)
    GITHUB_REGEX = re.compile(r'(?:https?://)?(?:www\.)?github\.com/[a-zA-Z0-9_-]+', re.IGNORECASE)

    # Common resume section header patterns
    SECTION_HEADERS = {
        "experience": re.compile(r'^(?:work\s+experience|professional\s+experience|experience|employment\s+history|career\s+history)', re.IGNORECASE | re.MULTILINE),
        "education": re.compile(r'^(?:education|academic\s+background|qualifications|academic\s+history)', re.IGNORECASE | re.MULTILINE),
        "skills": re.compile(r'^(?:technical\s+skills|skills|technologies|core\s+competencies|competencies|tooling)', re.IGNORECASE | re.MULTILINE),
        "projects": re.compile(r'^(?:projects|personal\s+projects|key\s+projects|portfolio)', re.IGNORECASE | re.MULTILINE),
        "summary": re.compile(r'^(?:professional\s+summary|executive\s+summary|summary|profile|about\s+me|objective)', re.IGNORECASE | re.MULTILINE),
        "certifications": re.compile(r'^(?:certifications|licenses|courses|awards)', re.IGNORECASE | re.MULTILINE),
    }

    @classmethod
    def extract_text_from_pdf(cls, file_bytes: bytes) -> str:
        """Extract plain text from PDF bytes."""
        try:
            reader = PdfReader(io.BytesIO(file_bytes))
            text_parts = []
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text_parts.append(extracted)
            return "\n\n".join(text_parts).strip()
        except Exception as e:
            raise ValueError(f"Failed to parse PDF document: {str(e)}")

    @classmethod
    def extract_text_from_docx(cls, file_bytes: bytes) -> str:
        """Extract plain text from DOCX bytes."""
        try:
            doc = docx.Document(io.BytesIO(file_bytes))
            text_parts = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text.strip())
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        text_parts.append(row_text)
            return "\n".join(text_parts).strip()
        except Exception as e:
            raise ValueError(f"Failed to parse DOCX document: {str(e)}")

    @classmethod
    def extract_text_from_txt(cls, file_bytes: bytes) -> str:
        """Extract text from plain text bytes."""
        try:
            return file_bytes.decode('utf-8', errors='replace').strip()
        except Exception as e:
            raise ValueError(f"Failed to decode text file: {str(e)}")

    @classmethod
    def extract_text(cls, file_bytes: bytes, filename: str) -> Tuple_Text_Type:
        """Detect file type and extract text."""
        ext = filename.lower().split('.')[-1]
        if ext == "pdf":
            return cls.extract_text_from_pdf(file_bytes), "pdf"
        elif ext in ["docx", "doc"]:
            return cls.extract_text_from_docx(file_bytes), "docx"
        elif ext in ["txt", "md", "rtf"]:
            return cls.extract_text_from_txt(file_bytes), "txt"
        else:
            # Fallback attempt decoding as text
            try:
                return cls.extract_text_from_txt(file_bytes), "txt"
            except Exception:
                raise ValueError(f"Unsupported file format: .{ext}. Please upload a PDF, DOCX, or TXT file.")

    @classmethod
    def extract_email(cls, text: str) -> Optional[str]:
        """Extract first valid email address."""
        match = cls.EMAIL_REGEX.search(text)
        return match.group(0).strip() if match else None

    @classmethod
    def extract_phone(cls, text: str) -> Optional[str]:
        """Extract phone number if present."""
        matches = cls.PHONE_REGEX.findall(text)
        for m in matches:
            cleaned = re.sub(r'[\s.-]', '', m)
            # Standard phone numbers have between 7 and 15 digits
            if 7 <= len(re.findall(r'\d', cleaned)) <= 15:
                return m.strip()
        return None

    @classmethod
    def extract_linkedin(cls, text: str) -> Optional[str]:
        match = cls.LINKEDIN_REGEX.search(text)
        return match.group(0).strip() if match else None

    @classmethod
    def extract_github(cls, text: str) -> Optional[str]:
        match = cls.GITHUB_REGEX.search(text)
        return match.group(0).strip() if match else None

    @classmethod
    def extract_candidate_name(cls, text: str, email: Optional[str] = None) -> Optional[str]:
        """Heuristically extract candidate name from top lines of the resume."""
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if not lines:
            return "Candidate"

        # Check first 5 non-empty lines
        for line in lines[:5]:
            # Skip if it contains email, url, phone, or contact symbols
            if "@" in line or "http" in line or "linkedin" in line or "github" in line or "|" in line or "+" in line:
                continue
            if re.search(r'\b(resume|curriculum|vitae|cv|contact|page|summary|experience|education|skills|projects|certifications|profile|objective|employment|qualifications)\b', line, re.IGNORECASE):
                continue
            # A valid name is usually 2 to 4 words with alphabetic characters
            words = line.split()
            if 2 <= len(words) <= 4 and all(re.match(r"^[A-Za-z.'-]+$", w) for w in words):
                return line

        # If email exists, derive name fallback from email username (e.g. john.doe@email.com -> John Doe)
        if email:
            user_part = email.split('@')[0]
            parts = re.split(r'[._-]', user_part)
            clean_parts = [p.capitalize() for p in parts if p.isalpha()]
            if clean_parts:
                return " ".join(clean_parts)

        # Fallback to first line if clean
        first_line = lines[0].split('|')[0].strip()
        words = first_line.split()
        if 2 <= len(words) <= 4 and all(re.match(r"^[A-Za-z.'-]+$", w) for w in words):
            return first_line

        return "Candidate"

    @classmethod
    def segment_sections(cls, text: str) -> Dict[str, str]:
        """Split resume into common sections."""
        lines = text.splitlines()
        sections: Dict[str, List[str]] = {
            "summary": [],
            "experience": [],
            "education": [],
            "skills": [],
            "projects": [],
            "certifications": [],
            "other": []
        }

        current_section = "other"

        for line in lines:
            trimmed = line.strip()
            if not trimmed:
                continue

            # Check if line matches a header
            matched = False
            for sec_name, pattern in cls.SECTION_HEADERS.items():
                if pattern.match(trimmed) and len(trimmed.split()) <= 4:
                    current_section = sec_name
                    matched = True
                    break

            if not matched:
                sections[current_section].append(trimmed)

        return {k: "\n".join(v).strip() for k, v in sections.items() if v}

    @classmethod
    def parse(cls, file_bytes: bytes, filename: str) -> Dict[str, Any]:
        """Comprehensive parsing of resume content."""
        ext = filename.lower().split('.')[-1]
        if ext == "pdf":
            raw_text, file_type = cls.extract_text_from_pdf(file_bytes), "pdf"
        elif ext in ["docx", "doc"]:
            raw_text, file_type = cls.extract_text_from_docx(file_bytes), "docx"
        else:
            raw_text, file_type = cls.extract_text_from_txt(file_bytes), "txt"

        email = cls.extract_email(raw_text)
        phone = cls.extract_phone(raw_text)
        linkedin = cls.extract_linkedin(raw_text)
        github = cls.extract_github(raw_text)
        candidate_name = cls.extract_candidate_name(raw_text, email)
        skills = skill_extractor.extract_skills(raw_text)
        sections = cls.segment_sections(raw_text)
        word_count = len(raw_text.split())

        return {
            "filename": filename,
            "file_type": file_type,
            "raw_text": raw_text,
            "candidate_name": candidate_name,
            "email": email,
            "phone": phone,
            "linkedin": linkedin,
            "github": github,
            "skills": skills,
            "experience_summary": sections.get("experience"),
            "education_summary": sections.get("education"),
            "word_count": word_count,
            "sections": sections
        }


# Global helper instance
resume_parser = ResumeParser()
