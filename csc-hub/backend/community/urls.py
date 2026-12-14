from django.urls import path

from . import views

urlpatterns = [
    path('topics/<int:pk>/questions/', views.TopicQuestionsView.as_view()),
    path('courses/<slug:slug>/questions/', views.CourseQuestionsView.as_view()),
    path('questions/<int:pk>/', views.QuestionDetailView.as_view()),
    path('questions/<int:pk>/answers/', views.AnswerCreateView.as_view()),
    path('answers/<int:pk>/', views.AnswerDeleteView.as_view()),
    path('answers/<int:pk>/vote/', views.AnswerVoteView.as_view()),
    path('answers/<int:pk>/accept/', views.AnswerAcceptView.as_view()),
]
