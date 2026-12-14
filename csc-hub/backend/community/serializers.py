from rest_framework import serializers

from .models import Answer, Question


class QuestionSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source='author.username', read_only=True)
    answer_count = serializers.IntegerField(read_only=True, default=0)
    topic_id = serializers.IntegerField(source='topic.id', read_only=True)
    topic_title = serializers.CharField(source='topic.title', read_only=True)
    course_code = serializers.CharField(source='topic.course.code', read_only=True)

    class Meta:
        model = Question
        fields = ['id', 'title', 'body', 'author', 'is_resolved', 'created_at',
                  'answer_count', 'topic_id', 'topic_title', 'course_code']
        read_only_fields = ['id', 'is_resolved', 'created_at']


class AnswerSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source='author.username', read_only=True)
    vote_count = serializers.SerializerMethodField()
    voted = serializers.SerializerMethodField()
    mine = serializers.SerializerMethodField()

    class Meta:
        model = Answer
        fields = ['id', 'body', 'author', 'is_accepted', 'created_at', 'vote_count', 'voted', 'mine']
        read_only_fields = ['id', 'is_accepted', 'created_at']

    def get_vote_count(self, obj):
        return obj.votes.count()

    def get_voted(self, obj):
        return obj.votes.filter(user=self.context['request'].user).exists()

    def get_mine(self, obj):
        return obj.author_id == self.context['request'].user.id
