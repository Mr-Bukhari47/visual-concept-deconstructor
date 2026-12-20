"""Pydantic data models for structured concept extraction and generated outputs."""

from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field


class ConceptItem(BaseModel):
    id: str = Field(..., description="Short snake_case identifier")
    label: str = Field(..., description="Concise label, under 6 words")
    definition: str = Field(..., description="One-line clear definition grounded in source")
    evidence_span: str = Field(default="", description="Short quote or phrase from the source")


class RelationshipItem(BaseModel):
    source: str = Field(..., description="Source concept id")
    relation: str = Field(..., description="Short verb phrase describing link")
    target: str = Field(..., description="Target concept id")


class ExtractionResult(BaseModel):
    is_educational: bool = Field(default=True)
    refusal_reason: str = Field(default="")
    detected_language: str = Field(default="English")
    detected_subject: str = Field(default="General / Other")
    detected_level: str = Field(default="College")
    topic: str = Field(default="Concept Overview")
    user_intent: str = Field(
        default="explain",
        description="What the user wants: explain, solve, compare, summarize, derive, or analyze",
    )
    cleaned_text: str = Field(default="")
    concepts: list[ConceptItem] = Field(default_factory=list)
    relationships: list[RelationshipItem] = Field(default_factory=list)
    key_terms: list[str] = Field(default_factory=list)


class ExplanationSection(BaseModel):
    heading: str
    content: str = Field(..., description="Markdown content tailored to the user's need")
    style: Literal["summary", "steps", "comparison", "formula", "takeaway", "detail"] = "detail"


class ExplanationResult(BaseModel):
    headline: str = Field(..., description="Clear one-line takeaway answering the user's input")
    sections: list[ExplanationSection] = Field(default_factory=list)
    key_takeaways: list[str] = Field(default_factory=list)


class AnalogyMapping(BaseModel):
    real_world: str
    concept: str


class AnalogyResult(BaseModel):
    title: str
    analogy_text: str = Field(..., description="60-120 word culturally familiar analogy")
    style_used: str = Field(default="Everyday Life")
    mappings: list[AnalogyMapping] = Field(default_factory=list)
    breaks_down: str = Field(..., description="Where this analogy breaks down / limitation")


class QuizOption(BaseModel):
    label: str = Field(..., description="A, B, C, or D")
    text: str
    is_correct: bool
    explanation: str = Field(..., description="One-line explanation of why right or wrong")


class QuizQuestion(BaseModel):
    skill: Literal[
        "identify_incorrect",
        "distinguish_concepts",
        "apply_scenario",
    ] = "apply_scenario"
    misconception_targeted: str
    question: str
    options: list[QuizOption]
    related_concept_id: str = ""


class QuizResult(BaseModel):
    questions: list[QuizQuestion] = Field(default_factory=list)


class FlashcardItem(BaseModel):
    front: str
    back: str


class DiagramResult(BaseModel):
    diagram_type: Literal["flowchart", "mindmap", "graph", "sequenceDiagram"] = "flowchart"
    mermaid_code: str
    caption: str = ""
    used_fallback: bool = False
    model_used: str = ""


class RagCitation(BaseModel):
    source_name: str
    page_label: str = ""
    snippet: str = ""
    score: float = 0.0


class FollowupReply(BaseModel):
    reply_id: str
    user_prompt: str
    answer_markdown: str = Field(..., description="Direct, tailored tutor answer in Markdown")
    mermaid_code: str = Field(default="", description="Optional Mermaid diagram ONLY if helpful/requested")
    quick_quiz: Optional[QuizQuestion] = Field(default=None, description="Optional 1-question check ONLY if requested")
    tutor_question: str = Field(default="", description="A smart follow-up question the AI asks the student")
    suggested_followups: list[str] = Field(default_factory=list, description="2-3 short clickable follow-up prompts")
    rag_citations: list[RagCitation] = Field(default_factory=list)
    model_used: str = ""
    elapsed_seconds: float = 0.0


class StudyPack(BaseModel):
    request_id: str
    user_prompt: str = ""
    extraction: ExtractionResult
    explanation: ExplanationResult
    diagram: DiagramResult
    analogy: AnalogyResult
    quiz: QuizResult
    flashcards: list[FlashcardItem] = Field(default_factory=list)
    tutor_question: str = ""
    suggested_followups: list[str] = Field(default_factory=list)
    rag_citations: list[RagCitation] = Field(default_factory=list)
    models_used: list[str] = Field(default_factory=list)
    elapsed_seconds: float = 0.0
    is_demo: bool = False
