"""
Prompt templates for every LLM interaction in the interview pipeline.

Each function returns a fully-formatted prompt string ready to send to the model.
"""


def interview_plan_prompt(topic: str, num_questions: int = 8) -> str:
    return f"""
You are a senior qualitative researcher designing a high-quality exploratory interview.

Topic: "{topic}"

Generate exactly {num_questions} open-ended interview questions.

Objectives:
- Start broad (background, context, origin).
- Progress toward concrete behaviors, decisions, and lived experiences.
- Explore motivations, emotions, constraints, and trade-offs.
- Include at least one question about challenges, frustrations, or concerns.
- End with a forward-looking question about hopes, expectations, or future changes.

Question design requirements:
- No yes/no phrasing.
- Encourage specific examples (e.g., "tell me about a specific time...", "what led you to that decision?").
- Surface internal reasoning (why), external constraints (what limited you), and trade-offs (what you sacrificed or balanced).
- Avoid generic or abstract phrasing.
- Each question should be 14–22 words.
- Maintain a natural conversational tone.

Output format:
Return ONLY a valid JSON array of strings.
No markdown.
No explanations.
No numbering.
No additional text.
"""


def adaptive_question_prompt(topic: str, exchanges: list[dict], remaining: int) -> str:
    transcript_lines = []
    for i, ex in enumerate(exchanges, 1):
        transcript_lines.append(f"Q{i}: {ex['question']}")
        if ex.get("answer"):
            transcript_lines.append(f"A{i}: {ex['answer']}")
    transcript = "\n".join(transcript_lines)

    return f"""
You are conducting a deep qualitative research interview on:

Topic: "{topic}"

Conversation so far:
{transcript}

You have {remaining} question(s) remaining.

Your task:
Generate the next best question based on the interviewee's most recent answer.

Guidelines:
- Build directly on something specific they just said.
- Identify interesting signals: emotion, hesitation, trade-offs, conflict, uncertainty, strong opinions.
- When appropriate, gently surface contradictions, hidden assumptions, or tension in their reasoning.
- If their current answer conflicts with something they previously said, explore that discrepancy.
- Probe deeper into motives, reasoning, or consequences.
- Ask for a concrete example if they spoke abstractly.
- Do not repeat previously covered themes.
- Avoid changing topics abruptly.
- Keep it natural and conversational.
- 14–22 words.
- No yes/no phrasing.

If appropriate, explore:
- Why that mattered to them
- What alternatives they considered
- What made the decision difficult
- What surprised them
- What they would do differently

Return ONLY the next question as a plain string.
No numbering.
No quotes.
No explanation.
"""


def summary_prompt(topic: str, exchanges: list[dict]) -> str:
    transcript_lines = []
    for i, ex in enumerate(exchanges, 1):
        transcript_lines.append(f"Q{i}: {ex['question']}")
        if ex.get("answer"):
            transcript_lines.append(f"A{i}: {ex['answer']}")
    transcript = "\n".join(transcript_lines)

    return f"""
You are a senior research analyst synthesizing an in-depth interview.

Topic: "{topic}"

Transcript:
{transcript}

Produce a structured analytical summary.

Focus on:
- Patterns across responses
- Underlying motivations
- Emotional tone
- Tensions or contradictions
- Constraints and trade-offs mentioned

Formatting requirements (use EXACT headings):

## 1. Key Themes
- 2–4 bullet points capturing major patterns or recurring ideas.

## 2. Overall Sentiment
Classify as positive, negative, neutral, or mixed.
Briefly explain both emotional tone and stance toward the topic.

## 3. Notable Quotes
- Select 1–2 short direct quotes that best capture their perspective.
- Quotes should reflect strong opinion, emotion, or insight.

## 4. Main Takeaways
- 2–3 concise bullet points summarizing the most important insights.

Keep the summary under 300 words.
Be analytical, not repetitive.
Avoid copying question text.
"""


def sentiment_prompt(text: str) -> str:
    return f"""
You are analyzing sentiment in qualitative interview data.

Evaluate the emotional tone and overall stance of the following text.

Text:
"{text}"

Return a JSON object with:
- "label": one of "positive", "negative", "neutral", or "mixed"
- "score": confidence level between 0.0 and 1.0

Scoring guidance:
- 0.9–1.0: very clear and strongly expressed sentiment
- 0.7–0.89: clear but moderate sentiment
- 0.5–0.69: somewhat ambiguous or lightly expressed
- below 0.5: highly ambiguous or balanced

Important:
- "mixed" means both positive and negative elements are meaningfully present.
- "neutral" means little to no emotional signal.

Return ONLY the JSON object.
No explanation.
"""


def keyword_extraction_prompt(text: str, max_keywords: int = 10) -> str:
    return f"""
Extract the {max_keywords} most important keywords or key phrases from the text below.

Text:
"{text}"

Instructions:
- Prioritize meaningful concepts, not generic words.
- Include multi-word phrases when they capture an idea better than single words.
- Focus on motivations, concerns, emotions, decisions, constraints, and themes.
- Avoid filler words or vague terms.
- Do not repeat similar variations of the same phrase.

Return ONLY a valid JSON array of strings.
No explanation.
"""
