import os
import json
from typing import Dict, Any, Optional
from app.config import settings


class AIService:
    """Generates AI-powered executive critiques, strategic recommendations, and candidate reviews."""

    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY")
        self.model_name = settings.GEMINI_MODEL

    def generate_narrative(self, analysis_result: Dict[str, Any], resume_text: str, job_text: str) -> Dict[str, Any]:
        """Generate narrative critique using Gemini API if key is set, or structured fallback."""
        if self.api_key:
            try:
                from google import genai
                client = genai.Client(api_key=self.api_key)

                prompt = f"""
You are an expert Executive Technical Recruiter and ATS Optimization Specialist.
Analyze the match between this Resume and Job Description.

Candidate Name: {analysis_result.get('candidate_name', 'Candidate')}
Target Job: {analysis_result.get('job_title', 'Target Role')}
Match Score: {analysis_result.get('overall_score')}%
Skills Score: {analysis_result.get('skills_match_score')}%
Matching Skills: {', '.join(analysis_result.get('matching_skills', []))}
Missing Skills: {', '.join(analysis_result.get('missing_skills', []))}

Resume Excerpt:
{resume_text[:2000]}

Job Description Excerpt:
{job_text[:2000]}

Provide a concise, highly professional executive evaluation in 2 paragraphs:
1. Executive Verdict & Fit Assessment: Summarize why the candidate is or is not ready for this specific role, noting key competitive advantages.
2. High-Impact Strategic Advice: Give 3 targeted, actionable steps the candidate should take right now to maximize their interview conversion rate.
"""

                response = client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )
                if response and response.text:
                    analysis_result["ai_summary"] = response.text.strip()
                    analysis_result["analysis_mode"] = "gemini_ai"
                    return analysis_result
            except Exception as e:
                print(f"[AIService] Gemini API invocation error (falling back to hybrid NLP): {e}")

        # Intelligent Structured Fallback Generator
        name = analysis_result.get("candidate_name") or "The candidate"
        job = analysis_result.get("job_title") or "the target position"
        score = analysis_result.get("overall_score", 0)
        matching = analysis_result.get("matching_skills", [])
        missing = analysis_result.get("missing_skills", [])

        if score >= 80:
            verdict = (
                f"**Executive Verdict: Strong Match ({score}%)**\n"
                f"{name} demonstrates exceptional alignment for {job}. The candidate's background strongly covers "
                f"core requirements including **{', '.join(matching[:4]) if matching else 'key domains'}**. "
                f"Their technical depth and ATS formatting provide high confidence for recruiter screening."
            )
        elif score >= 60:
            verdict = (
                f"**Executive Verdict: Moderate / Promising Match ({score}%)**\n"
                f"{name} presents a solid foundation for {job} with overlapping expertise in **{', '.join(matching[:3]) if matching else 'core areas'}**. "
                f"However, addressing key gaps in **{', '.join(missing[:3]) if missing else 'specialized skills'}** will be crucial to stand out in competitive applicant pools."
            )
        else:
            verdict = (
                f"**Executive Verdict: Significant Gaps Detected ({score}%)**\n"
                f"{name}'s current resume profile requires targeted adjustments for {job}. While showing transferable skills, "
                f"there is an immediate gap in essential competencies such as **{', '.join(missing[:4]) if missing else 'target qualifications'}**."
            )

        advice = (
            f"\n\n**Strategic Optimization Steps:**\n"
            f"1. **Incorporate Target Keywords:** Explicitly weave missing keywords ({', '.join(missing[:4]) if missing else 'specialized frameworks'}) into project bullet points.\n"
            f"2. **Quantify Business Impact:** Reframe achievements using measurable metrics (percentages, throughput, latency reductions) rather than task descriptions.\n"
            f"3. **Tailor Executive Summary:** Craft an opening 3-line summary immediately anchoring your relevance to {job}."
        )

        analysis_result["ai_summary"] = verdict + advice
        analysis_result["analysis_mode"] = "hybrid_nlp"
        return analysis_result


ai_service = AIService()
