import random

from django.db.models import Count, Q, Sum
from django.utils import timezone
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from courses.models import Course, TopicProgress
from courses.views import annotated_courses

from .models import Attempt, AttemptAnswer, ExamItem, Scenario


def pct(score, total):
    return round(100 * score / total) if total else 0


def item_public(item, shuffle_choices=True):
    d = {
        'id': item.id,
        'kind': item.kind,
        'text': item.text,
        'marks': item.marks,
        'difficulty': item.difficulty,
        'topic_id': item.topic_id,
        'topic_title': item.topic.title if item.topic_id else 'General',
        'ai_generated': item.ai_generated,
        'scenario': None,
    }
    if item.scenario_id:
        d['scenario'] = {'id': item.scenario_id, 'title': item.scenario.title, 'case_text': item.scenario.case_text}
    if item.kind == ExamItem.Kind.MCQ:
        choices = [{'id': c.id, 'text': c.text} for c in item.choices.all()]
        if shuffle_choices:
            random.shuffle(choices)
        d['choices'] = choices
    return d


def course_brief(course):
    return {'code': course.code, 'slug': course.slug, 'title': course.title, 'color': course.color}


def attempt_payload(attempt):
    rows = attempt.answers.select_related('item', 'item__topic', 'item__scenario').prefetch_related('item__choices')
    return {
        'id': attempt.id,
        'finished': False,
        'course': course_brief(attempt.course),
        'kind': attempt.kind,
        'total': attempt.total,
        'time_limit_sec': attempt.time_limit_sec,
        'started_at': attempt.started_at,
        'items': [item_public(r.item) for r in rows],
    }


def attempt_review(attempt):
    rows = attempt.answers.select_related('item', 'item__topic', 'item__scenario', 'choice').prefetch_related('item__choices')
    items = []
    for r in rows:
        d = item_public(r.item, shuffle_choices=False)
        d.update({
            'explanation': r.item.explanation,
            'model_answer': r.item.model_answer,
            'marking_scheme': r.item.marking_scheme,
            'awarded': r.awarded,
            'is_correct': r.is_correct,
            'your_choice_id': r.choice_id,
            'your_text': r.text,
        })
        if r.item.kind == ExamItem.Kind.MCQ:
            d['correct_choice_id'] = next((c.id for c in r.item.choices.all() if c.is_correct), None)
        items.append(d)
    return {
        'id': attempt.id,
        'finished': True,
        'course': course_brief(attempt.course),
        'kind': attempt.kind,
        'score': attempt.score,
        'total': attempt.total,
        'percent': pct(attempt.score, attempt.total),
        'finished_at': attempt.finished_at,
        'items': items,
    }


def attempt_row(a):
    return {
        'id': a.id, 'course_code': a.course.code, 'course_slug': a.course.slug, 'kind': a.kind,
        'score': a.score, 'total': a.total, 'percent': pct(a.score, a.total), 'finished_at': a.finished_at,
    }


class AttemptListCreateView(APIView):
    def get(self, request):
        qs = (Attempt.objects.filter(user=request.user, finished_at__isnull=False)
              .select_related('course').order_by('-finished_at')[:50])
        return Response([attempt_row(a) for a in qs])

    def post(self, request):
        course = generics.get_object_or_404(Course, slug=request.data.get('course'))
        kind = request.data.get('kind', 'mcq')
        if kind not in ('mcq', 'theory', 'scenario'):
            return Response({'detail': 'Choose multiple choice, theory or scenario.'}, status=400)
        try:
            count = int(request.data.get('count', 10))
        except (TypeError, ValueError):
            count = 10
        count = max(1, min(count, 30))
        topic_id = request.data.get('topic') or None
        timed = bool(request.data.get('timed')) and kind == 'mcq'

        # Question source: official (set by lecturers/course reps), the student's own
        # AI-generated questions, or both. Other students' questions are never included.
        source = request.data.get('source', 'official')
        pool = ExamItem.objects.filter(course=course, kind=kind)
        if source == 'mine':
            pool = pool.filter(owner=request.user)
        elif source == 'all':
            pool = pool.filter(Q(owner__isnull=True) | Q(owner=request.user))
        else:
            pool = pool.filter(owner__isnull=True)
        material_id = request.data.get('material') or None
        if material_id:
            pool = pool.filter(owner=request.user, material_id=material_id)
        if topic_id:
            pool = pool.filter(topic_id=topic_id)

        if kind == 'scenario':
            ids = list(Scenario.objects.filter(items__in=pool).distinct().values_list('id', flat=True))
            if not ids:
                return Response({'detail': 'No scenario questions here yet. Try another topic or course.'}, status=400)
            chosen = random.sample(ids, min(count, len(ids), 3))
            items = list(pool.filter(scenario_id__in=chosen).order_by('scenario_id', 'order', 'id'))
        else:
            ids = list(pool.values_list('id', flat=True))
            if not ids:
                return Response({'detail': 'No questions here yet. Try another topic or course.'}, status=400)
            chosen = random.sample(ids, min(count, len(ids)))
            items = list(ExamItem.objects.filter(id__in=chosen))
            random.shuffle(items)

        attempt = Attempt.objects.create(
            user=request.user, course=course, topic_id=topic_id, kind=kind,
            total=sum(i.marks for i in items),
            time_limit_sec=len(items) * 60 if timed else None,
        )
        AttemptAnswer.objects.bulk_create([AttemptAnswer(attempt=attempt, item=i) for i in items])
        return Response(attempt_payload(attempt), status=201)


class AttemptDetailView(APIView):
    def get(self, request, pk):
        attempt = generics.get_object_or_404(Attempt.objects.select_related('course'), pk=pk, user=request.user)
        return Response(attempt_review(attempt) if attempt.finished_at else attempt_payload(attempt))


class AttemptSubmitView(APIView):
    def post(self, request, pk):
        attempt = generics.get_object_or_404(Attempt.objects.select_related('course'), pk=pk, user=request.user)
        if attempt.finished_at:
            return Response(attempt_review(attempt))

        raw = request.data.get('answers') or []
        sent = {}
        for a in raw:
            try:
                sent[int(a.get('item'))] = a
            except (TypeError, ValueError, AttributeError):
                continue

        score = 0.0
        rows = attempt.answers.select_related('item').prefetch_related('item__choices')
        for row in rows:
            a = sent.get(row.item_id, {})
            item = row.item
            if item.kind == ExamItem.Kind.MCQ:
                try:
                    cid = int(a.get('choice'))
                except (TypeError, ValueError):
                    cid = None
                choice = next((c for c in item.choices.all() if c.id == cid), None)
                row.choice = choice
                row.is_correct = bool(choice and choice.is_correct)
                row.awarded = float(item.marks) if row.is_correct else 0.0
            else:
                row.text = str(a.get('text', ''))[:10000]
                try:
                    s = float(a.get('self_score', 0))
                except (TypeError, ValueError):
                    s = 0.0
                row.awarded = max(0.0, min(s, float(item.marks)))
                row.is_correct = None
            row.save()
            score += row.awarded

        attempt.score = score
        attempt.finished_at = timezone.now()
        attempt.save(update_fields=['score', 'finished_at'])
        return Response(attempt_review(attempt))


class ItemModelAnswerView(APIView):
    """Reveal a model answer, but only for questions the student has been given in an attempt."""

    def get(self, request, pk):
        if not AttemptAnswer.objects.filter(attempt__user=request.user, item_id=pk).exists():
            return Response({'detail': 'Start a practice session with this question first.'}, status=403)
        item = generics.get_object_or_404(ExamItem, pk=pk)
        return Response({'model_answer': item.model_answer, 'marking_scheme': item.marking_scheme,
                         'marks': item.marks})


class ProgressView(APIView):
    def get(self, request):
        user = request.user
        finished = Attempt.objects.filter(user=user, finished_at__isnull=False)

        by_course = {
            r['course_id']: r
            for r in finished.values('course_id').annotate(s=Sum('score'), t=Sum('total'), n=Count('id'))
        }
        courses = []
        for c in annotated_courses(user):
            r = by_course.get(c.id)
            courses.append({
                'code': c.code, 'slug': c.slug, 'title': c.title, 'color': c.color,
                'topic_count': c.topic_count, 'done_count': c.done_count,
                'attempts': r['n'] if r else 0,
                'avg_percent': pct(r['s'], r['t']) if r else None,
            })

        stats = (AttemptAnswer.objects.filter(attempt__user=user, attempt__finished_at__isnull=False,
                                              item__topic__isnull=False)
                 .values('item__topic_id', 'item__topic__title', 'item__topic__course__slug', 'item__topic__course__code')
                 .annotate(got=Sum('awarded'), tot=Sum('item__marks')))
        weak = sorted(
            [{'topic_id': s['item__topic_id'], 'topic_title': s['item__topic__title'],
              'course_slug': s['item__topic__course__slug'], 'course_code': s['item__topic__course__code'],
              'percent': pct(s['got'], s['tot'])}
             for s in stats if s['tot'] and pct(s['got'], s['tot']) < 60],
            key=lambda x: x['percent'],
        )[:8]

        total_score = sum(r['s'] for r in by_course.values())
        total_marks = sum(r['t'] for r in by_course.values())
        return Response({
            'totals': {
                'topics_done': TopicProgress.objects.filter(user=user).count(),
                'attempts': finished.count(),
                'avg_percent': pct(total_score, total_marks) if total_marks else None,
            },
            'courses': courses,
            'weak_topics': weak,
            'recent': [attempt_row(a) for a in finished.select_related('course').order_by('-finished_at')[:10]],
        })
