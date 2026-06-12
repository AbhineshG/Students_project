import json

from django.contrib import messages
from django.db.models import Avg, Count
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from . import ai_agent
from .models import BehaviorInsight, SurveyResponse


def _dashboard_context():
    responses = SurveyResponse.objects.all()

    return {
        'total_responses': responses.count(),
        'avg_satisfaction': responses.aggregate(avg=Avg('satisfaction_rating'))['avg'] or 0,
        'age_distribution': list(
            responses.values('age_group')
            .annotate(count=Count('id'), avg_rating=Avg('satisfaction_rating'))
            .order_by('age_group')
        ),
        'decision_factors': list(
            responses.values('decision_factor').annotate(count=Count('id')).order_by('-count')
        ),
        'channel_preference': list(
            responses.values('preferred_channel').annotate(count=Count('id')).order_by('-count')
        ),
        'income_analysis': list(
            responses.values('income_bracket')
            .annotate(count=Count('id'), avg_rating=Avg('satisfaction_rating'))
            .order_by('income_bracket')
        ),
        'insights': BehaviorInsight.objects.all()[:6],
        'recent_responses': responses[:10],
        'ai_configured': ai_agent.is_ai_configured(),
        'chat_history': [],
    }


def dashboard(request):
    context = _dashboard_context()
    context['chat_history'] = request.session.get('agent_chat_history', [])
    return render(request, 'consumer_study/dashboard.html', context)


@require_POST
def run_ai_analysis(request):
    try:
        insights, provider, model = ai_agent.generate_insights_from_survey()
        messages.success(
            request,
            f'AI agent generated {len(insights)} insights using {provider} ({model}).',
        )
    except Exception as exc:
        messages.error(request, f'AI analysis failed: {exc}')
    return redirect('consumer_study:dashboard')


@require_POST
def agent_chat(request):
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        try:
            body = json.loads(request.body)
            user_message = body.get('message', '').strip()
        except json.JSONDecodeError:
            user_message = request.POST.get('message', '').strip()
    else:
        user_message = request.POST.get('message', '').strip()

    if not user_message:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'error': 'Message is required.'}, status=400)
        messages.error(request, 'Please enter a message.')
        return redirect('consumer_study:dashboard')

    history = request.session.get('agent_chat_history', [])

    try:
        reply, reply_html, provider, model = ai_agent.chat_with_agent(user_message, history)
        history.append({'role': 'user', 'content': user_message})
        history.append({'role': 'assistant', 'content': reply, 'html': reply_html})
        request.session['agent_chat_history'] = history[-20:]
        request.session.modified = True

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'reply': reply,
                'reply_html': reply_html,
                'provider': provider,
                'model': model,
            })

        messages.success(request, 'AI agent responded.')
    except Exception as exc:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'error': str(exc)}, status=500)
        messages.error(request, f'Chat failed: {exc}')

    return redirect('consumer_study:dashboard')


@require_POST
def clear_chat(request):
    request.session['agent_chat_history'] = []
    request.session.modified = True
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'ok': True})
    return redirect('consumer_study:dashboard')
