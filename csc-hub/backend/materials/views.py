from django.conf import settings
from django.db.models import Count
from rest_framework import generics
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from courses.models import Course, Topic
from exams.models import Choice, ExamItem, Scenario

from . import ai
from .context import select_context
from .extract import ExtractError, clean_text, extract_file
from .fetch import fetch_link_text
from .models import Insight, Material

MIN_CHARS = 200


def key_of(i):
    return f'{i.kind}:{i.level}' if i.level else i.kind


def material_dict(m, detail=False):
    d = {
        'id': m.id, 'title': m.title, 'kind': m.kind, 'source_url': m.source_url, 'filename': m.filename,
        'course': {'code': m.course.code, 'slug': m.course.slug, 'title': m.course.title, 'color': m.course.color},
        'topic': {'id': m.topic_id, 'title': m.topic.title} if m.topic_id else None,
        'char_count': m.char_count, 'truncated': m.truncated, 'created_at': m.created_at,
        'question_count': getattr(m, 'question_count', None) if hasattr(m, 'question_count') else m.items.count(),
    }
    if detail:
        d['preview'] = m.text[:1500]
        d['insights'] = {key_of(i): i.content for i in m.insights.all()}
    return d


def own_material(request, pk):
    return generics.get_object_or_404(Material.objects.select_related('course', 'topic'), pk=pk, user=request.user)


class AIStatusView(APIView):
    def get(self, request):
        return Response({'provider': settings.AI_PROVIDER, 'demo': ai.is_mock()})


class MaterialListCreateView(APIView):
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'upload'

    def get_throttles(self):
        return super().get_throttles() if self.request.method == 'POST' else []

    def get(self, request):
        qs = (Material.objects.filter(user=request.user).select_related('course', 'topic')
              .annotate(question_count=Count('items', distinct=True)))
        slug = request.query_params.get('course')
        if slug:
            qs = qs.filter(course__slug=slug)
        return Response([material_dict(m) for m in qs])

    def post(self, request):
        if Material.objects.filter(user=request.user).count() >= settings.MAX_MATERIALS_PER_USER:
            return Response({'detail': f'You can keep up to {settings.MAX_MATERIALS_PER_USER} materials. Delete one first.'}, status=400)
        course = generics.get_object_or_404(Course, slug=request.data.get('course'))
        topic = None
        if request.data.get('topic'):
            try:
                topic = Topic.objects.get(pk=request.data['topic'], course=course)
            except (Topic.DoesNotExist, ValueError, TypeError):
                return Response({'detail': 'That topic does not belong to this course.'}, status=400)

        kind = request.data.get('kind')
        title = str(request.data.get('title') or '').strip()[:200]
        source_url, filename = '', ''
        try:
            if kind == 'file':
                f = request.FILES.get('file')
                if not f:
                    return Response({'detail': 'Choose a file to upload.'}, status=400)
                if f.size > settings.MAX_UPLOAD_BYTES:
                    return Response({'detail': f'That file is too large (limit {settings.MAX_UPLOAD_BYTES // 1048576} MB).'}, status=400)
                filename = f.name[:255]
                text = extract_file(f.name, f.read())
                title = title or filename
            elif kind == 'link':
                source_url = str(request.data.get('url') or '').strip()[:1000]
                page_title, text = fetch_link_text(source_url)
                title = title or page_title.strip()[:200] or source_url[:200]
            elif kind == 'text':
                text = str(request.data.get('text') or '')
                if not title:
                    return Response({'detail': 'Give your pasted text a title.'}, status=400)
            else:
                return Response({'detail': 'Choose file, link or text.'}, status=400)
        except ExtractError as e:
            return Response({'detail': str(e)}, status=400)

        text = clean_text(text)
        if len(text) < MIN_CHARS:
            msg = 'Not enough readable text found'
            if kind == 'file' and filename.lower().endswith('.pdf'):
                msg += ' (is it a scanned PDF? Scanned pages are images, so paste the text instead)'
            return Response({'detail': msg + '.'}, status=400)
        truncated = len(text) > settings.MAX_TEXT_CHARS
        text = text[:settings.MAX_TEXT_CHARS]

        m = Material.objects.create(user=request.user, course=course, topic=topic, title=title, kind=kind,
                                    source_url=source_url, filename=filename, text=text,
                                    char_count=len(text), truncated=truncated)
        return Response(material_dict(m), status=201)


class MaterialDetailView(APIView):
    def get(self, request, pk):
        return Response(material_dict(own_material(request, pk), detail=True))

    def delete(self, request, pk):
        own_material(request, pk).delete()
        return Response(status=204)


class AIView(APIView):
    """Base for views that call the AI: throttled per student, friendly errors."""
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'ai'

    def handle_exception(self, exc):
        if isinstance(exc, ai.AIError):
            return Response({'detail': str(exc)}, status=502)
        return super().handle_exception(exc)


class InsightView(AIView):
    def post(self, request, pk):
        m = own_material(request, pk)
        kind = request.data.get('kind')
        level = request.data.get('level') or ''
        if kind not in ('summary', 'explain', 'key_terms'):
            return Response({'detail': 'Unknown kind.'}, status=400)
        if kind == 'explain':
            level = level if level in ai.LEVELS else 'detailed'
        else:
            level = ''
        existing = Insight.objects.filter(material=m, kind=kind, level=level).first()
        if existing and not request.data.get('refresh'):
            return Response({'key': key_of(existing), 'content': existing.content, 'cached': True})
        content = ai.insight(kind, level, select_context(m.text, settings.AI_CONTEXT_CHARS), m.course.title)
        obj, _ = Insight.objects.update_or_create(
            material=m, kind=kind, level=level, defaults={'content': content, 'provider': settings.AI_PROVIDER})
        return Response({'key': key_of(obj), 'content': obj.content, 'cached': False})


class AskView(AIView):
    def post(self, request, pk):
        m = own_material(request, pk)
        question = str(request.data.get('question') or '').strip()[:500]
        if len(question) < 3:
            return Response({'detail': 'Type your question first.'}, status=400)
        context = select_context(m.text, settings.AI_CONTEXT_CHARS, focus=question)
        return Response({'answer': ai.ask(question, context, m.course.title)})


def _count(request, key, default, cap):
    try:
        return max(0, min(int(request.data.get(key, default)), cap))
    except (TypeError, ValueError):
        return default


class GenerateView(AIView):
    def post(self, request, pk):
        m = own_material(request, pk)
        counts = {'mcq': _count(request, 'mcq', 5, 10), 'theory': _count(request, 'theory', 2, 5),
                  'scenario': _count(request, 'scenario', 1, 2)}
        if not any(counts.values()):
            return Response({'detail': 'Choose at least one question.'}, status=400)
        difficulty = request.data.get('difficulty')
        difficulty = difficulty if difficulty in ('easy', 'medium', 'hard') else 'mixed'
        focus = str(request.data.get('focus') or '').strip()[:200]

        raw = ai.generate_questions(select_context(m.text, settings.AI_CONTEXT_CHARS, focus=focus),
                                    counts, difficulty, m.course.title, focus)
        valid = ai.validate_questions(raw)
        if not valid:
            return Response({'detail': 'The AI did not produce usable questions this time. Please try again.'}, status=502)

        existing = set(ExamItem.objects.filter(material=m).values_list('text', flat=True))
        made = {'mcq': 0, 'theory': 0, 'scenario': 0}
        skipped = 0
        base = dict(owner=request.user, course=m.course, topic=m.topic, material=m, ai_generated=True)
        for q in valid:
            if q['type'] == 'mcq':
                if q['question'] in existing:
                    skipped += 1
                    continue
                item = ExamItem.objects.create(kind='mcq', text=q['question'], marks=1, difficulty=q['difficulty'],
                                               explanation=q['explanation'], **base)
                Choice.objects.bulk_create([Choice(item=item, text=o, is_correct=(i == q['answer_index']))
                                            for i, o in enumerate(q['options'])])
                made['mcq'] += 1
            elif q['type'] == 'theory':
                if q['question'] in existing:
                    skipped += 1
                    continue
                ExamItem.objects.create(kind='theory', text=q['question'], marks=q['marks'], difficulty=q['difficulty'],
                                        model_answer=q['model_answer'], marking_scheme=q['marking_scheme'], **base)
                made['theory'] += 1
            else:
                sc = Scenario.objects.create(owner=request.user, course=m.course, topic=m.topic, material=m,
                                             title=q['title'], case_text=q['case'])
                for n, p in enumerate(q['parts'], start=1):
                    ExamItem.objects.create(kind='scenario', scenario=sc, order=n, text=p['question'], marks=p['marks'],
                                            difficulty='medium', model_answer=p['model_answer'],
                                            marking_scheme=p['marking_scheme'], **base)
                made['scenario'] += 1
        return Response({'created': made, 'skipped': skipped}, status=201)


def item_dict(i):
    d = {'id': i.id, 'kind': i.kind, 'text': i.text, 'marks': i.marks, 'difficulty': i.difficulty,
         'explanation': i.explanation, 'model_answer': i.model_answer, 'marking_scheme': i.marking_scheme,
         'scenario': None}
    if i.kind == 'mcq':
        d['choices'] = [{'text': c.text, 'is_correct': c.is_correct} for c in i.choices.all()]
    if i.scenario_id:
        d['scenario'] = {'id': i.scenario_id, 'title': i.scenario.title, 'case_text': i.scenario.case_text}
    return d


class MaterialQuestionsView(APIView):
    def get(self, request, pk):
        m = own_material(request, pk)
        items = (ExamItem.objects.filter(material=m, owner=request.user)
                 .select_related('scenario').prefetch_related('choices').order_by('-id'))
        return Response([item_dict(i) for i in items])


class GeneratedQuestionDeleteView(APIView):
    def delete(self, request, pk):
        item = generics.get_object_or_404(ExamItem, pk=pk, owner=request.user, ai_generated=True)
        scenario = item.scenario
        item.delete()
        if scenario and not scenario.items.exists():
            scenario.delete()
        return Response(status=204)
