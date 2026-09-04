import re
from typing import List, Dict, Any, Set, Tuple
from app.services.skill_extractor import skill_extractor


class ResumeAnalyzer:
    """Intelligent ATS resume evaluation and job-matching analysis engine."""

    # Power action verbs categorized by impact
    STRONG_ACTION_VERBS = {
        "leadership": ["spearheaded", "orchestrated", "architected", "championed", "directed", "mentored", "steered", "pioneered"],
        "development": ["developed", "engineered", "designed", "built", "implemented", "deployed", "refactored", "constructed"],
        "optimization": ["optimized", "accelerated", "streamlined", "maximized", "scaled", "automated", "boosted", "reduced", "enhanced"],
        "delivery": ["launched", "delivered", "executed", "published", "integrated", "authored", "established", "secured"]
    }

    ALL_ACTION_VERBS = {verb for group in STRONG_ACTION_VERBS.values() for verb in group}

    WEAK_VERBS_REPLACEMENTS = {
        "worked on": ["engineered", "developed", "spearheaded"],
        "helped with": ["collaborated on", "accelerated", "facilitated"],
        "responsible for": ["owned", "managed", "orchestrated", "executed"],
        "handled": ["resolved", "coordinated", "administered"],
        "assisted": ["partnered with", "supported", "contributed to"],
        "did": ["performed", "implemented", "executed"],
        "made": ["created", "architected", "developed"]
    }

    @classmethod
    def calculate_skills_score(cls, resume_skills: List[str], required_skills: List[str]) -> Tuple[float, List[str], List[str]]:
        """Calculate skill overlap, match score, matching skills, and missing skills."""
        if not required_skills:
            # If no specific required skills, score based on resume's skill depth (up to 100)
            score = min(100.0, float(len(resume_skills) * 10))
            return round(score, 1), resume_skills, []

        res_set = {s.lower() for s in resume_skills}
        req_set = {s.lower() for s in required_skills}

        matching = [s for s in required_skills if s.lower() in res_set]
        missing = [s for s in required_skills if s.lower() not in res_set]

        match_ratio = len(matching) / len(required_skills)
        score = match_ratio * 100.0
        return round(score, 1), matching, missing

    @classmethod
    def calculate_formatting_score(cls, resume_data: Dict[str, Any]) -> Tuple[float, List[str], List[str]]:
        """Score ATS readability, contact completeness, length, and sections."""
        score = 100.0
        strengths = []
        improvements = []

        raw_text = resume_data.get("raw_text", "")
        word_count = len(raw_text.split())

        # 1. Contact Information
        if resume_data.get("email"):
            strengths.append("Professional email address detected.")
        else:
            score -= 15.0
            improvements.append("Missing contact email on resume.")

        if resume_data.get("phone"):
            strengths.append("Phone contact number detected.")
        else:
            score -= 10.0
            improvements.append("Phone number missing or unrecognized format.")

        if resume_data.get("linkedin"):
            strengths.append("LinkedIn profile link included.")
        else:
            improvements.append("Consider adding a customized LinkedIn profile URL.")

        if resume_data.get("github"):
            strengths.append("GitHub profile included for portfolio verification.")

        # 2. Resume Length & Word Count Check
        if 350 <= word_count <= 950:
            strengths.append(f"Optimal resume length ({word_count} words) for ATS parsers.")
        elif word_count < 200:
            score -= 25.0
            improvements.append(f"Resume is very brief ({word_count} words). Elaborate on achievements.")
        elif word_count > 1500:
            score -= 15.0
            improvements.append(f"Resume is quite long ({word_count} words). Aim for a concise 1-2 page format.")

        # 3. Essential Sections Check
        sections = resume_data.get("sections", {})
        if "experience" in sections:
            strengths.append("Work Experience section clearly identified.")
        else:
            score -= 15.0
            improvements.append("Add a standard 'Work Experience' or 'Professional Experience' header.")

        if "skills" in sections:
            strengths.append("Technical Skills section clearly demarcated.")
        else:
            score -= 10.0
            improvements.append("Add a distinct 'Skills' section with key technologies.")

        if "education" in sections:
            strengths.append("Education section detected.")
        else:
            score -= 5.0
            improvements.append("Ensure Education credentials and degrees are clearly visible.")

        return max(0.0, min(100.0, round(score, 1))), strengths, improvements

    @classmethod
    def calculate_action_verbs_and_impact(cls, raw_text: str) -> Tuple[float, List[Dict[str, str]]]:
        """Analyze density of strong action verbs and quantified impact metrics in bullet points."""
        lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
        bullet_lines = [line for line in lines if line.startswith(('-', '•', '*', '–')) or (len(line) > 30 and line[0].isupper())]

        if not bullet_lines:
            bullet_lines = lines

        action_count = 0
        quantified_count = 0
        bullet_improvements = []

        # Quantified metrics regex (e.g. 25%, $50K, 10x, 500+ users, reduced by 30%)
        metrics_regex = re.compile(r'(\d+[\d,.]*\s*(?:%|\+|k|m|x|users|ms|seconds|minutes|hours|dollars|\$))', re.IGNORECASE)

        for line in bullet_lines:
            # Clean bullet symbol
            clean_line = re.sub(r'^[-•*–\s]+', '', line).strip()
            first_word = clean_line.split()[0].lower() if clean_line.split() else ""

            # Check action verb
            has_action = first_word in cls.ALL_ACTION_VERBS
            if has_action:
                action_count += 1

            # Check quantified metric
            has_metric = bool(metrics_regex.search(clean_line))
            if has_metric:
                quantified_count += 1

            # Detect weak phrasing for improvement
            for weak_phrase, replacements in cls.WEAK_VERBS_REPLACEMENTS.items():
                if weak_phrase in clean_line.lower() and len(bullet_improvements) < 4:
                    replacement = replacements[0]
                    # Generate improved version
                    improved = re.sub(
                        re.escape(weak_phrase),
                        replacement.capitalize() if clean_line.lower().startswith(weak_phrase) else replacement,
                        clean_line,
                        flags=re.IGNORECASE
                    )
                    if not has_metric:
                        improved += " (e.g., resulting in a 25% performance boost)"

                    bullet_improvements.append({
                        "original": clean_line,
                        "improved": improved,
                        "impact_reason": f"Replaced passive phrase '{weak_phrase}' with high-impact action verb '{replacement}' and added measurable metric."
                    })
                    break

        total_analyzed = max(1, len(bullet_lines))
        action_ratio = action_count / total_analyzed
        metric_ratio = quantified_count / total_analyzed

        # Score calculation: 60% action verbs, 40% quantified impact
        raw_score = (action_ratio * 60.0) + (metric_ratio * 40.0) + 40.0  # Base cushion
        score = max(20.0, min(100.0, round(raw_score, 1)))

        # If no bullet improvements detected yet, provide high value default suggestions
        if not bullet_improvements:
            sample_lines = [b for b in bullet_lines if len(b) > 40][:2]
            for s in sample_lines:
                clean_s = re.sub(r'^[-•*–\s]+', '', s).strip()
                bullet_improvements.append({
                    "original": clean_s,
                    "improved": f"Spearheaded {clean_s.lower()}, delivering a 30% reduction in latency and improving system uptime to 99.9%.",
                    "impact_reason": "Structured using the XYZ Formula (Accomplished [X] as measured by [Y], by doing [Z])."
                })

        return score, bullet_improvements

    @classmethod
    def calculate_experience_score(cls, resume_text: str, job_text: str) -> float:
        """Calculate contextual alignment and seniority match between resume and job description."""
        res_lower = resume_text.lower()
        job_lower = job_text.lower()

        seniority_keywords = ["senior", "lead", "staff", "principal", "junior", "mid-level", "manager", "architect"]
        matched_seniority = sum(1 for kw in seniority_keywords if kw in res_lower and kw in job_lower)

        # Keyword overlap check
        job_words = set(re.findall(r'\b[a-zA-Z]{4,}\b', job_lower))
        res_words = set(re.findall(r'\b[a-zA-Z]{4,}\b', res_lower))

        if not job_words:
            return 80.0

        overlap = len(job_words.intersection(res_words))
        overlap_ratio = overlap / len(job_words)

        score = (overlap_ratio * 60.0) + (matched_seniority * 10.0) + 30.0
        return max(30.0, min(100.0, round(score, 1)))

    @classmethod
    def analyze(
        cls,
        resume_data: Dict[str, Any],
        job_title: str,
        job_description: str,
        required_skills: List[str] = None
    ) -> Dict[str, Any]:
        """Perform complete ATS and match analysis."""
        raw_text = resume_data.get("raw_text", "")
        resume_skills = resume_data.get("skills", [])

        # If required skills not explicitly provided, extract them from job description
        if not required_skills:
            required_skills = skill_extractor.extract_skills(job_description)

        # 1. Skills Match Score (Weight: 40%)
        skills_score, matching_skills, missing_skills = cls.calculate_skills_score(resume_skills, required_skills)

        # 2. Formatting & ATS Compliance (Weight: 15%)
        formatting_score, format_strengths, format_improvements = cls.calculate_formatting_score(resume_data)

        # 3. Action Verbs & Impact (Weight: 15%)
        action_verb_score, bullet_improvements = cls.calculate_action_verbs_and_impact(raw_text)

        # 4. Experience & Keyword Alignment (Weight: 30%)
        experience_score = cls.calculate_experience_score(raw_text, job_description)

        # Calculate Overall ATS Match Score
        overall_score = round(
            (0.40 * skills_score) +
            (0.30 * experience_score) +
            (0.15 * formatting_score) +
            (0.15 * action_verb_score),
            1
        )

        # Build list of strengths
        strengths = list(format_strengths)
        if skills_score >= 70:
            strengths.append(f"Strong skill alignment: Matches {len(matching_skills)} target requirements.")
        if action_verb_score >= 75:
            strengths.append("Effective use of strong action verbs and quantified impact.")

        # Build list of weaknesses and suggestions
        weaknesses = []
        suggestions = list(format_improvements)

        if missing_skills:
            weaknesses.append(f"Missing {len(missing_skills)} key required technical skills: {', '.join(missing_skills[:5])}.")
            suggestions.append(f"Add direct evidence or projects showcasing missing core skills: {', '.join(missing_skills[:6])}.")

        if action_verb_score < 70:
            weaknesses.append("Bullets lack measurable business metrics and quantifiable outcomes.")
            suggestions.append("Apply the Google X-Y-Z formula to bullet points: 'Accomplished [X], as measured by [Y], by doing [Z]'.")

        if skills_score < 50:
            weaknesses.append("Significant skills gap between candidate profile and job requirements.")
            suggestions.append("Tailor your skills section to specifically mirror the terminology in the job description.")

        # Candidate name
        candidate_name = resume_data.get("candidate_name") or "Candidate"

        return {
            "candidate_name": candidate_name,
            "job_title": job_title,
            "overall_score": overall_score,
            "skills_match_score": skills_score,
            "experience_score": experience_score,
            "formatting_score": formatting_score,
            "action_verb_score": action_verb_score,
            "matching_skills": matching_skills,
            "missing_skills": missing_skills,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "suggestions": suggestions,
            "bullet_improvements": bullet_improvements,
            "analysis_mode": "hybrid_nlp"
        }


# Global instance
resume_analyzer = ResumeAnalyzer()
