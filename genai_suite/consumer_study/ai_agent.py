import json
import re
from html import escape
from pathlib import Path

from django.conf import settings
from django.db.models import Avg, Count
from dotenv import load_dotenv

from .models import BehaviorInsight, SurveyResponse

load_dotenv(Path(settings.BASE_DIR) / '.env', override=True)

INSIGHT_SYSTEM_PROMPT = """You are an expert consumer behavior analyst AI agent.
You analyze survey data and provide clear, actionable business insights.
When generating structured insights, return valid JSON only as requested."""

CHAT_SYSTEM_PROMPT = """You are an expert consumer behavior analyst AI agent.

RULES FOR CHAT RESPONSES:
- Write in clear, friendly plain English only
- NEVER output JSON, code blocks, markdown code fences, or raw data dumps
- Use short paragraphs and bullet points (use • at the start of each bullet)
- Cite specific numbers from the survey context provided
- If respondent profile data is included, describe that person in readable sentences
- Keep answers concise and practical (under 250 words unless more detail is requested)
- Do not repeat the entire dataset — only answer what was asked"""


def _api_keys():
    groq = getattr(settings, 'GROQ_API_KEY', '') or ''
    openai = getattr(settings, 'OPENAI_API_KEY', '') or ''
    return groq.strip(), openai.strip()


def _get_client_and_model():
    from openai import OpenAI

    groq_key, openai_key = _api_keys()

    if groq_key:
        model = getattr(settings, 'GROQ_MODEL', 'llama-3.3-70b-versatile')
        return OpenAI(api_key=groq_key, base_url='https://api.groq.com/openai/v1'), model, 'Groq'

    if openai_key:
        model = getattr(settings, 'OPENAI_MODEL', 'gpt-4o-mini')
        return OpenAI(api_key=openai_key), model, 'OpenAI'

    raise ValueError(
        'No API key configured. Add GROQ_API_KEY or OPENAI_API_KEY to genai_suite/.env'
    )


def is_ai_configured():
    groq_key, openai_key = _api_keys()
    return bool(groq_key or openai_key)


def build_survey_summary():
    responses = SurveyResponse.objects.all()
    if not responses.exists():
        return None

    return {
        'total_responses': responses.count(),
        'avg_satisfaction': round(float(responses.aggregate(a=Avg('satisfaction_rating'))['a'] or 0), 2),
        'age_distribution': list(
            responses.values('age_group').annotate(count=Count('id'), avg_rating=Avg('satisfaction_rating'))
        ),
        'decision_factors': list(
            responses.values('decision_factor').annotate(count=Count('id')).order_by('-count')
        ),
        'channel_preference': list(
            responses.values('preferred_channel').annotate(count=Count('id')).order_by('-count')
        ),
        'income_analysis': list(
            responses.values('income_bracket').annotate(count=Count('id'), avg_rating=Avg('satisfaction_rating'))
        ),
        'purchase_frequency': list(
            responses.values('purchase_frequency').annotate(count=Count('id')).order_by('-count')
        ),
    }


def summary_to_text(summary):
    lines = [
        f'Total survey responses: {summary["total_responses"]}',
        f'Average satisfaction: {summary["avg_satisfaction"]}/5',
        '',
        'Age groups:',
    ]
    for row in summary['age_distribution']:
        lines.append(
            f'  • {row["age_group"]}: {row["count"]} responses, '
            f'avg rating {float(row["avg_rating"] or 0):.1f}/5'
        )

    lines.append('')
    lines.append('Decision factors:')
    for row in summary['decision_factors']:
        lines.append(f'  • {row["decision_factor"]}: {row["count"]} respondents')

    lines.append('')
    lines.append('Preferred channels:')
    for row in summary['channel_preference']:
        lines.append(f'  • {row["preferred_channel"]}: {row["count"]} respondents')

    lines.append('')
    lines.append('Income brackets:')
    for row in summary['income_analysis']:
        lines.append(
            f'  • {row["income_bracket"]}: {row["count"]} responses, '
            f'avg rating {float(row["avg_rating"] or 0):.1f}/5'
        )

    lines.append('')
    lines.append('Purchase frequency:')
    for row in summary['purchase_frequency']:
        lines.append(f'  • {row["purchase_frequency"]}: {row["count"]} respondents')

    return '\n'.join(lines)


def _extract_respondent_id(message):
    match = re.search(r'R-?\d{1,4}', message, re.I)
    if not match:
        return None
    num = re.search(r'\d+', match.group()).group()
    return f'R-{int(num):04d}'


def _format_respondent_reply(respondent):
    return (
        f'Here is the profile for respondent {respondent.respondent_id}:\n\n'
        f'• Age group: {respondent.age_group}\n'
        f'• Income bracket: {respondent.income_bracket}\n'
        f'• Purchase frequency: {respondent.purchase_frequency}\n'
        f'• Main decision factor: {respondent.decision_factor}\n'
        f'• Preferred shopping channel: {respondent.preferred_channel}\n'
        f'• Satisfaction rating: {respondent.satisfaction_rating} out of 5\n'
        f'• Survey date: {respondent.survey_date:%d %b %Y}\n\n'
        f'This respondent is a {respondent.age_group} customer with {respondent.income_bracket.lower()} '
        f'income who shops {respondent.purchase_frequency.lower()} and prioritizes '
        f'{respondent.decision_factor.lower()} when making purchase decisions.'
    )


def strip_json_from_reply(text):
    text = re.sub(r'```[\s\S]*?```', '', text)
    text = re.sub(r'\{[\s\S]*?"total_responses"[\s\S]*?\}', '', text)
    text = re.sub(r'\[[\s\S]*?"segment"[\s\S]*?\]', '', text)
    return re.sub(r'\n{3,}', '\n\n', text).strip()


def text_to_html(text):
    text = strip_json_from_reply(text)
    if not text:
        return '<p>No response available.</p>'

    parts = []
    in_list = False

    for line in text.split('\n'):
        stripped = line.strip()
        if not stripped:
            if in_list:
                parts.append('</ul>')
                in_list = False
            continue

        if stripped.startswith('```'):
            continue

        if stripped[0] in '•-*' and len(stripped) > 1:
            if not in_list:
                parts.append('<ul class="chat-list">')
                in_list = True
            item = stripped.lstrip('•-* ').strip()
            parts.append(f'<li>{escape(item)}</li>')
        else:
            if in_list:
                parts.append('</ul>')
                in_list = False
            parts.append(f'<p>{escape(stripped)}</p>')

    if in_list:
        parts.append('</ul>')

    return ''.join(parts) or f'<p>{escape(text)}</p>'


def _parse_json_response(text):
    text = text.strip()
    match = re.search(r'\[.*\]|\{.*\}', text, re.DOTALL)
    if match:
        return json.loads(match.group())
    return json.loads(text)


def generate_insights_from_survey():
    summary = build_survey_summary()
    if not summary:
        raise ValueError('No survey data available. Run: python manage.py seed_dummy_data')

    client, model, provider = _get_client_and_model()

    user_prompt = f"""Analyze this consumer behavior survey data and generate 5 insights.

Survey Summary:
{json.dumps(summary, indent=2, default=str)}

Return ONLY a JSON array with exactly 5 objects, each with:
- "segment": short segment name (max 60 chars)
- "insight": detailed finding based on the data (2-3 sentences)
- "recommendation": actionable business recommendation (1-2 sentences)
- "impact_score": integer 1-100 indicating business impact

JSON array:"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {'role': 'system', 'content': INSIGHT_SYSTEM_PROMPT},
            {'role': 'user', 'content': user_prompt},
        ],
        temperature=0.4,
        max_tokens=2000,
    )

    content = response.choices[0].message.content or ''
    insights_data = _parse_json_response(content)

    if isinstance(insights_data, dict) and 'insights' in insights_data:
        insights_data = insights_data['insights']

    BehaviorInsight.objects.filter(is_ai_generated=True).delete()

    saved = []
    for item in insights_data[:6]:
        insight = BehaviorInsight.objects.create(
            segment=str(item.get('segment', 'General'))[:80],
            insight=str(item.get('insight', '')),
            recommendation=str(item.get('recommendation', '')),
            impact_score=min(100, max(1, int(item.get('impact_score', 50)))),
            is_ai_generated=True,
        )
        saved.append(insight)

    return saved, provider, model


def chat_with_agent(user_message, history=None):
    summary = build_survey_summary()
    if not summary:
        raise ValueError('No survey data available.')

    history = history or []
    respondent_id = _extract_respondent_id(user_message)

    if respondent_id:
        respondent = SurveyResponse.objects.filter(respondent_id__iexact=respondent_id).first()
        if respondent:
            reply = _format_respondent_reply(respondent)
            return reply, text_to_html(reply), 'Local', 'Database'
        reply = (
            f'I could not find respondent {respondent_id} in the survey database. '
            f'Valid respondent IDs are R-0001 through R-{summary["total_responses"]:04d}.'
        )
        return reply, text_to_html(reply), 'Local', 'Database'

    client, model, provider = _get_client_and_model()

    context_parts = [
        'Survey dataset summary (use these figures in your answer):',
        summary_to_text(summary),
    ]

    messages = [
        {'role': 'system', 'content': CHAT_SYSTEM_PROMPT + '\n\n' + '\n'.join(context_parts)},
    ]
    for msg in history[-8:]:
        messages.append({'role': msg['role'], 'content': msg['content']})
    messages.append({'role': 'user', 'content': user_message})

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.5,
        max_tokens=1000,
    )

    raw_reply = response.choices[0].message.content or 'No response generated.'
    reply = strip_json_from_reply(raw_reply)
    if not reply:
        reply = 'I analyzed the survey data but could not form a clear answer. Please try rephrasing your question.'

    return reply, text_to_html(reply), provider, model
