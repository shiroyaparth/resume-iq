# AI Analysis API Contract (v2)

Endpoint: `POST /analyze` (form-data: `resume` PDF, `job_description` text)

## Rules
- All old fields are kept, so the current results page does not break.
- New fields are additive. The frontend must treat every new field as optional,
  because old rows in History do not have them (they have no `analysis_version`).
- The backend calculates `match_score` from the AI's evidence with fixed weights.
  The AI does not choose the score.

## Success response (200)
```json
{
  "id": "a1b2c3",
  "filename": "resume.pdf",
  "message": "Resume analyzed successfully",
  "analysis_version": 2,

  "match_score": 74,
  "label": "Good Match",

  "summary": {
    "assessment": "Short overall paragraph about the candidate's fit.",
    "suitability": "Suitable for an internship or junior role.",
    "strongest_areas": ["Backend APIs with FastAPI", "PostgreSQL usage"],
    "biggest_gaps": ["No cloud deployment evidence", "No automated testing"]
  },

  "category_scores": [
    {"key": "technical_skills", "label": "Technical Skills", "score": 80, "weight": 30},
    {"key": "experience", "label": "Relevant Experience", "score": 50, "weight": 20},
    {"key": "projects", "label": "Project Relevance", "score": 85, "weight": 20},
    {"key": "responsibilities", "label": "Responsibilities Match", "score": 70, "weight": 10},
    {"key": "education", "label": "Education and Qualifications", "score": 90, "weight": 10},
    {"key": "alignment", "label": "Overall Role Alignment", "score": 75, "weight": 10}
  ],

  "requirements": [
    {
      "name": "REST API development",
      "importance": "required",
      "status": "strong",
      "evidence_level": "project",
      "evidence": "Built REST endpoints for a resume analyzer using FastAPI",
      "explanation": "Demonstrated in a real project, not only listed."
    }
  ],

  "keywords": {"total": 6, "matched_count": 4, "matched": ["..."], "missing": ["..."]},
  "skills": ["Python", "FastAPI"],
  "strengths": ["..."],
  "improvements": ["..."],
  "recommendations": [{"title": "...", "description": "..."}],

  "project_recommendations": [{"title": "...", "description": "..."}],
  "resume_writing_improvements": [
    {"issue": "Vague bullet: 'Worked on backend'", "suggestion": "State what you built, with which tools, and the result."}
  ]
}
```

## Allowed values
- `importance`: `required` | `preferred` | `nice_to_have`
- `status`: `strong` | `partial` | `related` | `missing`
- `evidence_level`: `experience` | `project` | `skills_list` | `none`
- `label`: `Strong Match` (85+) | `Good Match` (70-84) | `Fair Match` (50-69) | `Low Match` (below 50)

## Field mapping for the results page
| Field | Used in |
|---|---|
| `match_score`, `label` | score ring and badge (unchanged) |
| `keywords.*`, `skills` | keyword cards (unchanged, now filled from `requirements`) |
| `strengths`, `improvements`, `recommendations` | existing cards (unchanged) |
| `summary` | new overview section |
| `category_scores` | new section with 6 progress bars |
| `requirements` | new section: requirement, status, evidence |
| `project_recommendations`, `resume_writing_improvements` | new sections |

## Errors (all as `{"detail": "..."}`)
| Status | When |
|---|---|
| 400 | Not a PDF, invalid PDF, empty job description |
| 413 | File larger than 5 MB |
| 422 | No readable text in the PDF |
| 503 | AI unavailable or returned invalid output: "Intelligent analysis is temporarily unavailable. Please try again later." |

There is no keyword fallback. If the AI fails, the user sees the 503 message.