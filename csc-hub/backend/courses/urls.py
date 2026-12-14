from django.urls import path

from . import views

urlpatterns = [
    path('courses/', views.CourseListView.as_view()),
    path('courses/<slug:slug>/', views.CourseDetailView.as_view()),
    path('topics/<int:pk>/', views.TopicDetailView.as_view()),
    path('topics/<int:pk>/resources/', views.ResourceCreateView.as_view()),
    path('topics/<int:pk>/note/', views.NoteView.as_view()),
    path('topics/<int:pk>/complete/', views.ToggleCompleteView.as_view()),
    path('resources/<int:pk>/', views.ResourceDeleteView.as_view()),
]
