from django.db.models import Count
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from courses.models import Course, Topic

from .models import Answer, AnswerVote, Question
from .serializers import AnswerSerializer, QuestionSerializer


def questions_qs():
    return (Question.objects.select_related('author', 'topic', 'topic__course')
            .annotate(answer_count=Count('answers')))


class TopicQuestionsView(generics.ListCreateAPIView):
    serializer_class = QuestionSerializer
    pagination_class = None
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'ask'

    def get_throttles(self):
        # only throttle writes
        return super().get_throttles() if self.request.method == 'POST' else []

    def get_queryset(self):
        return questions_qs().filter(topic_id=self.kwargs['pk'])

    def perform_create(self, serializer):
        topic = generics.get_object_or_404(Topic, pk=self.kwargs['pk'])
        serializer.save(topic=topic, author=self.request.user)


class CourseQuestionsView(generics.ListAPIView):
    serializer_class = QuestionSerializer
    pagination_class = None

    def get_queryset(self):
        course = generics.get_object_or_404(Course, slug=self.kwargs['slug'])
        qs = questions_qs().filter(topic__course=course)
        if self.request.query_params.get('unanswered'):
            qs = qs.filter(is_resolved=False)
        return qs[:50]


class QuestionDetailView(APIView):
    def get(self, request, pk):
        q = generics.get_object_or_404(questions_qs(), pk=pk)
        answers = q.answers.select_related('author').all()
        data = QuestionSerializer(q, context={'request': request}).data
        data['answers'] = AnswerSerializer(answers, many=True, context={'request': request}).data
        data['mine'] = q.author_id == request.user.id
        return Response(data)

    def delete(self, request, pk):
        q = generics.get_object_or_404(Question, pk=pk)
        if q.author_id != request.user.id and not request.user.is_admin_role:
            return Response({'detail': 'You cannot delete this question.'}, status=403)
        q.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class AnswerCreateView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'ask'

    def post(self, request, pk):
        q = generics.get_object_or_404(Question, pk=pk)
        body = str(request.data.get('body', '')).strip()
        if not body:
            return Response({'body': ['Write an answer first.']}, status=400)
        a = Answer.objects.create(question=q, author=request.user, body=body[:10000])
        return Response(AnswerSerializer(a, context={'request': request}).data, status=201)


class AnswerVoteView(APIView):
    def post(self, request, pk):
        a = generics.get_object_or_404(Answer, pk=pk)
        if a.author_id == request.user.id:
            return Response({'detail': "You can't vote for your own answer."}, status=400)
        vote, created = AnswerVote.objects.get_or_create(answer=a, user=request.user)
        if not created:
            vote.delete()
        return Response({'voted': created, 'vote_count': a.votes.count()})


class AnswerAcceptView(APIView):
    def post(self, request, pk):
        a = generics.get_object_or_404(Answer.objects.select_related('question'), pk=pk)
        q = a.question
        if q.author_id != request.user.id and not request.user.is_admin_role:
            return Response({'detail': 'Only the asker can accept an answer.'}, status=403)
        accept = not a.is_accepted
        q.answers.update(is_accepted=False)
        if accept:
            Answer.objects.filter(pk=a.pk).update(is_accepted=True)
        q.is_resolved = accept
        q.save(update_fields=['is_resolved'])
        return Response({'accepted': accept})


class AnswerDeleteView(APIView):
    def delete(self, request, pk):
        a = generics.get_object_or_404(Answer.objects.select_related('question'), pk=pk)
        if a.author_id != request.user.id and not request.user.is_admin_role:
            return Response({'detail': 'You cannot delete this answer.'}, status=403)
        q = a.question
        was_accepted = a.is_accepted
        a.delete()
        if was_accepted:
            q.is_resolved = False
            q.save(update_fields=['is_resolved'])
        return Response(status=status.HTTP_204_NO_CONTENT)
