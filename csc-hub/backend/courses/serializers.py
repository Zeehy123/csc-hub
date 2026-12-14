from rest_framework import serializers

from .models import Course, Resource, Topic


class CourseListSerializer(serializers.ModelSerializer):
    topic_count = serializers.IntegerField(read_only=True)
    done_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'code', 'slug', 'title', 'units', 'status', 'lecturers',
                  'semester', 'description', 'color', 'topic_count', 'done_count']


class TopicBriefSerializer(serializers.ModelSerializer):
    completed = serializers.SerializerMethodField()

    class Meta:
        model = Topic
        fields = ['id', 'order', 'title', 'completed']

    def get_completed(self, obj):
        return obj.id in self.context.get('done_ids', set())


class CourseDetailSerializer(CourseListSerializer):
    topics = serializers.SerializerMethodField()

    class Meta(CourseListSerializer.Meta):
        fields = CourseListSerializer.Meta.fields + ['topics']

    def get_topics(self, obj):
        return TopicBriefSerializer(obj.topics.all(), many=True, context=self.context).data


class ResourceSerializer(serializers.ModelSerializer):
    added_by_name = serializers.CharField(source='added_by.username', read_only=True, default='')

    class Meta:
        model = Resource
        fields = ['id', 'kind', 'title', 'url', 'description', 'added_by_name', 'created_at']
        read_only_fields = ['id', 'added_by_name', 'created_at']
