"""Database-backed conversational language tutor engine for MyLearns.

Handles intent detection (greetings, grammar, meanings, translations,
pronunciation, challenges, everyday conversation), real SQLite lesson lookups,
and honest speech/text answer evaluation with constructive explanations.
"""

from difflib import SequenceMatcher
import random
import re

from apps.languages.models import Language
from .models import LessonItem


def _normalize(text: str) -> str:
    text = (text or "").lower().strip()
    return re.sub(r"[^\w\u00C0-\u024F\u0400-\u04FF\u0600-\u06FF\u0900-\u097F\u0B80-\u0BFF\u3040-\u30FF\u4E00-\u9FFF\uAC00-\uD7AF]+", " ", text).strip()


def evaluate_answer(expected: str, user_answer: str, source: str = "text") -> dict:
    """Compare spoken or typed user answer against expected phrase with real similarity scoring."""
    exp_raw = (expected or "").strip()
    usr_raw = (user_answer or "").strip()
    if not usr_raw:
        return {
            "correct": False,
            "similarity": 0,
            "emotion": "ask",
            "feedback": "I didn't catch an answer yet. Try typing it or speaking into the microphone!",
            "mistake_tip": "Listen once more to the phrase and repeat it clearly.",
        }

    exp_norm = _normalize(exp_raw)
    usr_norm = _normalize(usr_raw)
    if not exp_norm:
        return {"correct": True, "similarity": 100, "emotion": "celebrate", "feedback": "Great effort!", "mistake_tip": ""}

    ratio = SequenceMatcher(None, exp_norm, usr_norm).ratio()
    exp_tokens = set(exp_norm.split())
    usr_tokens = set(usr_norm.split())
    token_overlap = len(exp_tokens & usr_tokens) / max(1, len(exp_tokens))
    similarity = int(round(max(ratio, token_overlap * 0.96) * 100))

    exact = exp_norm == usr_norm
    threshold = 72 if source == "voice" else 78
    is_correct = exact or similarity >= threshold

    if is_correct:
        praise = [
            f"Brilliant work! That matched {similarity}% accurately.",
            f"Spot on! Your {source} answer scored {similarity}%.",
            f"Wonderful! You nailed it ({similarity}% match).",
        ]
        return {
            "correct": True,
            "similarity": similarity,
            "emotion": "celebrate",
            "feedback": random.choice(praise),
            "mistake_tip": "" if exact else f"Model phrase: “{exp_raw}”.",
        }

    missing = [w for w in exp_norm.split() if w not in usr_tokens]
    if missing:
        tip = f"Look closely at: {', '.join(missing[:3])}. Expected: “{exp_raw}”."
    else:
        tip = f"Close rhythm! Try matching “{exp_raw}” a bit more carefully."

    return {
        "correct": False,
        "similarity": similarity,
        "emotion": "headShake" if similarity < 35 else "think",
        "feedback": f"Almost there — I heard “{usr_raw}” ({similarity}% match). Let's tune it together!",
        "mistake_tip": tip,
    }


def serialize_exercise(item: LessonItem) -> dict:
    return {
        "id": item.id,
        "module_slug": item.module_slug,
        "title": item.title,
        "prompt": item.prompt,
        "target_text": item.target_text,
        "phonetic": item.phonetic,
        "translation": item.translation,
        "example_sentence": item.example_sentence,
        "explanation": item.explanation,
        "options": item.options_json or [],
        "correct_answer": item.correct_answer,
        "xp_reward": item.xp_reward,
        "speech_code": item.language.speech_code,
    }


def build_tutor_reply(message: str, lang: Language, zone: str = "conversation") -> dict:
    """Process a learner message and respond as an interactive MyLearns 3D tutor."""
    msg = (message or "").strip()
    low = msg.lower()

    vocab_items = list(LessonItem.objects.select_related("language").filter(language=lang, module_slug="vocabulary"))
    grammar_items = list(LessonItem.objects.select_related("language").filter(language=lang, module_slug="grammar"))
    speaking_items = list(LessonItem.objects.select_related("language").filter(language=lang, module_slug="speaking"))
    listening_items = list(LessonItem.objects.select_related("language").filter(language=lang, module_slug="listening"))
    quiz_items = list(LessonItem.objects.select_related("language").filter(language=lang, module_slug="quizzes"))
    alpha_items = list(LessonItem.objects.select_related("language").filter(language=lang, module_slug="alphabet"))
    trans_items = list(LessonItem.objects.select_related("language").filter(language=lang, module_slug="translation"))
    all_items = vocab_items + grammar_items + speaking_items + alpha_items + trans_items

    quick_base = [
        {"label": "Teach a word", "message": "Teach me a new vocabulary word"},
        {"label": "Grammar tip", "message": "Explain a grammar rule"},
        {"label": "Pronunciation", "message": "Help me with pronunciation"},
        {"label": "Quiz me", "message": "Give me a quick challenge"},
    ]

    # 1. Greeting
    if any(k in low for k in ["hello", "hi", "hey", "greet", "good morning", "good evening", "how are you"]):
        return {
            "reply": f"{lang.greeting}! ({lang.greeting_phonetic}) I'm thrilled to practice {lang.name} with you today. How are you feeling? Ready to try a greeting, a word, or a quick speaking challenge?",
            "speech_text": f"{lang.greeting}! I'm thrilled to practice {lang.name} with you today. Ready for a quick challenge?",
            "speech_code": "en-US",
            "target_speech": lang.greeting,
            "target_speech_code": lang.speech_code,
            "emotion": "wave",
            "quick_replies": [
                {"label": "I'm ready!", "message": "Give me a quick challenge"},
                {"label": f"Say {lang.greeting}", "message": f"How do you pronounce {lang.greeting}?"},
                {"label": "Teach vocabulary", "message": "Teach me a new vocabulary word"},
            ],
            "exercise": serialize_exercise(speaking_items[0]) if speaking_items else None,
        }

    # 2. Grammar question
    if any(k in low for k in ["grammar", "rule", "verb", "order", "tense", "sentence", "structure"]):
        g = random.choice(grammar_items) if grammar_items else None
        if g:
            return {
                "reply": f"Great question! Let's look at **{g.title}** in {lang.name}: {g.translation} Example: “{g.target_text}”. {g.explanation}",
                "speech_text": f"Let's look at {g.title}. {g.translation}. {g.explanation}",
                "speech_code": "en-US",
                "target_speech": g.target_text,
                "target_speech_code": lang.speech_code,
                "emotion": "think",
                "quick_replies": quick_base,
                "exercise": serialize_exercise(g),
            }

    # 3. Pronunciation / Speaking help
    if any(k in low for k in ["pronounc", "speak", "sound", "accent", "say ", "alphabet", "script"]):
        sample = random.choice(speaking_items + alpha_items) if (speaking_items or alpha_items) else None
        if sample:
            return {
                "reply": f"Let's practice your pronunciation! Try saying “{sample.target_text}” — it sounds like **{sample.phonetic}**. {sample.translation} Tap Listen, then click Speak into Mic and I'll check how close you get!",
                "speech_text": sample.target_text,
                "speech_code": lang.speech_code,
                "target_speech": sample.target_text,
                "target_speech_code": lang.speech_code,
                "emotion": "listen",
                "quick_replies": quick_base,
                "exercise": serialize_exercise(sample),
            }

    # 4. Quiz / Challenge
    if any(k in low for k in ["quiz", "challenge", "test", "practice", "question", "game"]):
        q = random.choice(quiz_items + listening_items) if (quiz_items or listening_items) else None
        if q:
            return {
                "reply": f"Challenge accepted! Answer this to earn +{q.xp_reward} XP: {q.prompt}",
                "speech_text": q.prompt,
                "speech_code": "en-US",
                "target_speech": q.target_text,
                "target_speech_code": lang.speech_code,
                "emotion": "ask",
                "quick_replies": [{"label": "Give another quiz", "message": "Give me a quick challenge"}],
                "exercise": serialize_exercise(q),
            }

    # 5. Direct Meaning / Translation lookup
    if any(k in low for k in ["mean", "translate", "translation", "what is", "how do you say", "word for"]):
        clean_q = re.sub(r"(what does|what is|mean|translate|translation of|how do you say|in [a-z]+|\?)", "", low).strip()
        matched = None
        if clean_q:
            for it in all_items:
                if clean_q in it.target_text.lower() or clean_q in it.translation.lower() or clean_q in it.phonetic.lower():
                    matched = it
                    break
        if matched:
            return {
                "reply": f"In {lang.name}, **“{matched.target_text}”** ({matched.phonetic or 'native script'}) means **“{matched.translation}”**. {('Example: ' + matched.example_sentence) if matched.example_sentence else ''}",
                "speech_text": matched.target_text,
                "speech_code": lang.speech_code,
                "target_speech": matched.target_text,
                "target_speech_code": lang.speech_code,
                "emotion": "talk",
                "quick_replies": quick_base,
                "exercise": serialize_exercise(matched),
            }
        # fallback show useful translation bridge
        sample = random.choice(trans_items + vocab_items) if (trans_items or vocab_items) else None
        if sample:
            return {
                "reply": f"I don't have an exact phrasebook entry for “{clean_q or msg}” yet, so here's a high-value {lang.name} expression: **“{sample.target_text}”** → “{sample.translation}”. Try repeating it!",
                "speech_text": f"Here is a useful {lang.name} expression: {sample.translation}",
                "speech_code": "en-US",
                "target_speech": sample.target_text,
                "target_speech_code": lang.speech_code,
                "emotion": "think",
                "quick_replies": quick_base,
                "exercise": serialize_exercise(sample),
            }

    # 6. Vocabulary introduction
    if any(k in low for k in ["vocab", "word", "teach", "new", "learn", "introduce"]):
        v = random.choice(vocab_items) if vocab_items else None
        if v:
            return {
                "reply": f"New {lang.name} word! **“{v.target_text}”** — pronounced *{v.phonetic}* — means **“{v.translation}”**. Example: {v.example_sentence}",
                "speech_text": v.target_text,
                "speech_code": lang.speech_code,
                "target_speech": v.target_text,
                "target_speech_code": lang.speech_code,
                "emotion": "talk",
                "quick_replies": [
                    {"label": "Another word", "message": "Teach me a new vocabulary word"},
                    {"label": "Quiz me on it", "message": "Give me a quick challenge"},
                    {"label": "Practice speaking", "message": "Help me with pronunciation"},
                ],
                "exercise": serialize_exercise(v),
            }

    # 7. Conversational fallback / encouraging check-in
    pick = random.choice(vocab_items + speaking_items) if (vocab_items or speaking_items) else None
    return {
        "reply": f"I hear you! In {lang.name}, let's turn that curiosity into practice. Try asking me about **grammar**, **meanings**, **pronunciation**, or say **“Quiz me”**. Here's today's starter: “{pick.target_text}” ({pick.translation})." if pick else f"I'm here to help you master {lang.name}! Ask me about grammar, word meanings, pronunciation, or a quiz.",
        "speech_text": f"Great thought! Try asking me about grammar, word meanings, pronunciation, or a quiz in {lang.name}.",
        "speech_code": "en-US",
        "target_speech": pick.target_text if pick else lang.greeting,
        "target_speech_code": lang.speech_code,
        "emotion": "talk",
        "quick_replies": quick_base,
        "exercise": serialize_exercise(pick) if pick else None,
    }
