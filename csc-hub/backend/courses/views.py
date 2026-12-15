from django.db.models import Count, Q
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Course, Note, Resource, Topic, TopicProgress
from .permissions import CanContribute
from .serializers import CourseDetailSerializer, CourseListSerializer, ResourceSerializer


def annotated_courses(user):
    return Course.objects.annotate(
        topic_count=Count('topics', distinct=True),
        done_count=Count('topics__progress', filter=Q(topics__progress__user=user), distinct=True),
    )


class CourseListView(generics.ListAPIView):
    serializer_class = CourseListSerializer
    pagination_class = None

    def get_queryset(self):
        return annotated_courses(self.request.user)


class CourseDetailView(generics.RetrieveAPIView):
    serializer_class = CourseDetailSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        return annotated_courses(self.request.user)

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['done_ids'] = set(
            TopicProgress.objects.filter(user=self.request.user).values_list('topic_id', flat=True)
        )
        return ctx


class TopicDetailView(APIView):
    def get(self, request, pk):
        try:
            topic = Topic.objects.select_related('course').get(pk=pk)
        except Topic.DoesNotExist:
            return Response({'detail': 'Topic not found.'}, status=404)
        siblings = list(topic.course.topics.values_list('id', 'order'))
        siblings.sort(key=lambda x: x[1])
        ids = [i for i, _ in siblings]
        idx = ids.index(topic.id)
        note = Note.objects.filter(user=request.user, topic=topic).first()
        return Response({
            'id': topic.id,
            'order': topic.order,
            'title': topic.title,
            'summary': topic.summary,
            'course': {'code': topic.course.code, 'slug': topic.course.slug,
                       'title': topic.course.title, 'color': topic.course.color},
            'resources': ResourceSerializer(topic.resources.select_related('added_by'), many=True).data,
            'note': note.content if note else '',
            'completed': TopicProgress.objects.filter(user=request.user, topic=topic).exists(),
            'prev_id': ids[idx - 1] if idx > 0 else None,
            'next_id': ids[idx + 1] if idx < len(ids) - 1 else None,
        })


class ResourceCreateView(generics.CreateAPIView):
    serializer_class = ResourceSerializer
    permission_classes = [CanContribute]

    def perform_create(self, serializer):
        topic = generics.get_object_or_404(Topic, pk=self.kwargs['pk'])
        serializer.save(topic=topic, added_by=self.request.user)


class ResourceDeleteView(APIView):
    def delete(self, request, pk):
        res = generics.get_object_or_404(Resource, pk=pk)
        if not (request.user.is_admin_role or (request.user.can_contribute and res.added_by_id == request.user.id)):
            return Response({'detail': 'You cannot delete this resource.'}, status=403)
        res.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class NoteView(APIView):
    def get(self, request, pk):
        note = Note.objects.filter(user=request.user, topic_id=pk).first()
        return Response({'content': note.content if note else ''})

    def put(self, request, pk):
        topic = generics.get_object_or_404(Topic, pk=pk)
        content = str(request.data.get('content', ''))[:50000]
        note, _ = Note.objects.update_or_create(user=request.user, topic=topic, defaults={'content': content})
        return Response({'content': note.content, 'updated_at': note.updated_at})


class ToggleCompleteView(APIView):
    def post(self, request, pk):
        topic = generics.get_object_or_404(Topic, pk=pk)
        obj, created = TopicProgress.objects.get_or_create(user=request.user, topic=topic)
        if not created:
            obj.delete()
        return Response({'completed': created})
