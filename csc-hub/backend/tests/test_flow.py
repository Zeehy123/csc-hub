from django.core.management import call_command
from rest_framework.test import APIClient
from django.test import TestCase

from accounts.models import User
from courses.models import Course, Topic
from exams.models import ExamItem


class FlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_courses', verbosity=0)
        call_command('seed_exams', verbosity=0)

    def make_client(self, username, role=None):
        c = APIClient()
        res = c.post('/api/auth/register/', {'username': username, 'email': f'{username}@x.com',
                                              'password': 'Str0ng#Pass2026'}, format='json')
        self.assertEqual(res.status_code, 201, res.content)
        if role:
            User.objects.filter(username=username).update(role=role)
        tok = c.post('/api/auth/login/', {'username': username, 'password': 'Str0ng#Pass2026'}, format='json').json()
        c.credentials(HTTP_AUTHORIZATION=f"Bearer {tok['access']}")
        return c

    def test_seed_counts(self):
        self.assertEqual(Course.objects.count(), 5)
        self.assertEqual(Topic.objects.count(), 39)
        self.assertEqual(ExamItem.objects.filter(kind='mcq').count(), 25)
        self.assertEqual(ExamItem.objects.filter(kind='theory').count(), 10)
        self.assertEqual(ExamItem.objects.filter(kind='scenario').count(), 15)
        for item in ExamItem.objects.filter(kind='mcq'):
            self.assertEqual(item.choices.count(), 4)
            self.assertEqual(item.choices.filter(is_correct=True).count(), 1)

    def test_role_cannot_be_self_assigned(self):
        c = APIClient()
        c.post('/api/auth/register/', {'username': 'sneaky', 'email': 's@x.com', 'password': 'Str0ng#Pass2026',
                                        'role': 'admin'}, format='json')
        self.assertEqual(User.objects.get(username='sneaky').role, 'student')

    def test_unauthenticated_blocked(self):
        self.assertEqual(APIClient().get('/api/courses/').status_code, 401)

    def test_courses_topics_notes_progress(self):
        c = self.make_client('amina')
        courses = c.get('/api/courses/').json()
        self.assertEqual(len(courses), 5)
        slug = courses[0]['slug']
        detail = c.get(f'/api/courses/{slug}/').json()
        tid = detail['topics'][0]['id']
        self.assertFalse(detail['topics'][0]['completed'])

        self.assertEqual(c.put(f'/api/topics/{tid}/note/', {'content': 'my note'}, format='json').status_code, 200)
        t = c.get(f'/api/topics/{tid}/').json()
        self.assertEqual(t['note'], 'my note')
        self.assertIsNone(t['prev_id'])
        self.assertIsNotNone(t['next_id'])

        self.assertTrue(c.post(f'/api/topics/{tid}/complete/').json()['completed'])
        detail = c.get(f'/api/courses/{slug}/').json()
        self.assertTrue(detail['topics'][0]['completed'])
        self.assertEqual(detail['done_count'], 1)

        # notes are private
        other = self.make_client('bola')
        self.assertEqual(other.get(f'/api/topics/{tid}/').json()['note'], '')
        self.assertEqual(other.get(f'/api/courses/{slug}/').json()['done_count'], 0)

    def test_resource_permissions(self):
        student = self.make_client('stu')
        rep = self.make_client('rep', role='contributor')
        tid = Topic.objects.first().id
        body = {'kind': 'video', 'title': 'Intro', 'url': 'https://youtube.com/watch?v=x'}
        self.assertEqual(student.post(f'/api/topics/{tid}/resources/', body, format='json').status_code, 403)
        res = rep.post(f'/api/topics/{tid}/resources/', body, format='json')
        self.assertEqual(res.status_code, 201, res.content)
        self.assertEqual(len(student.get(f'/api/topics/{tid}/').json()['resources']), 1)
        rid = res.json()['id']
        self.assertEqual(student.delete(f'/api/resources/{rid}/').status_code, 403)
        self.assertEqual(rep.delete(f'/api/resources/{rid}/').status_code, 204)

    def test_community_flow(self):
        asker = self.make_client('asker')
        helper = self.make_client('helper')
        slug = Course.objects.first().slug
        tid = Topic.objects.filter(course__slug=slug).first().id

        res = asker.post(f'/api/topics/{tid}/questions/', {'title': 'Confused', 'body': 'Why?'}, format='json')
        self.assertEqual(res.status_code, 201, res.content)
        qid = res.json()['id']
        self.assertEqual(helper.post(f'/api/questions/{qid}/answers/', {'body': ''}, format='json').status_code, 400)
        a = helper.post(f'/api/questions/{qid}/answers/', {'body': 'Because.'}, format='json')
        self.assertEqual(a.status_code, 201)
        aid = a.json()['id']

        self.assertEqual(helper.post(f'/api/answers/{aid}/vote/').status_code, 400)  # own answer
        v = asker.post(f'/api/answers/{aid}/vote/').json()
        self.assertEqual(v['vote_count'], 1)
        self.assertEqual(asker.post(f'/api/answers/{aid}/vote/').json()['vote_count'], 0)  # toggle off

        self.assertEqual(helper.post(f'/api/answers/{aid}/accept/').status_code, 403)
        self.assertTrue(asker.post(f'/api/answers/{aid}/accept/').json()['accepted'])
        q = asker.get(f'/api/questions/{qid}/').json()
        self.assertTrue(q['is_resolved'])
        self.assertEqual(q['answers'][0]['is_accepted'], True)

        feed = helper.get(f'/api/courses/{slug}/questions/?unanswered=1').json()
        self.assertEqual(len(feed), 0)
        self.assertEqual(len(helper.get(f'/api/courses/{slug}/questions/').json()), 1)

        self.assertEqual(helper.delete(f'/api/questions/{qid}/').status_code, 403)
        self.assertEqual(asker.delete(f'/api/questions/{qid}/').status_code, 204)

    def test_mcq_attempt_and_progress(self):
        c = self.make_client('tester')
        slug = 'csc-437'
        res = c.post('/api/exams/attempts/', {'course': slug, 'kind': 'mcq', 'count': 5, 'timed': True}, format='json')
        self.assertEqual(res.status_code, 201, res.content)
        att = res.json()
        self.assertEqual(len(att['items']), 5)
        self.assertEqual(att['time_limit_sec'], 300)
        self.assertNotIn('is_correct', str(att['items'][0]['choices'][0]))   # answers not leaked
        self.assertNotIn('model_answer', att['items'][0])

        # answer first 3 correctly, leave the rest blank
        answers = []
        for i, it in enumerate(att['items']):
            item = ExamItem.objects.get(pk=it['id'])
            if i < 3:
                right = item.choices.get(is_correct=True).id
                answers.append({'item': it['id'], 'choice': right})
        done = c.post(f"/api/exams/attempts/{att['id']}/submit/", {'answers': answers}, format='json').json()
        self.assertEqual(done['score'], 3)
        self.assertEqual(done['total'], 5)
        self.assertEqual(done['percent'], 60)
        self.assertTrue(all('correct_choice_id' in i for i in done['items']))

        # resubmitting does not change the score
        again = c.post(f"/api/exams/attempts/{att['id']}/submit/", {'answers': []}, format='json').json()
        self.assertEqual(again['score'], 3)

        # other users cannot see it
        other = self.make_client('nosy')
        self.assertEqual(other.get(f"/api/exams/attempts/{att['id']}/").status_code, 404)

        prog = c.get('/api/exams/progress/').json()
        self.assertEqual(prog['totals']['attempts'], 1)
        self.assertEqual(prog['totals']['avg_percent'], 60)
        self.assertEqual(len(prog['courses']), 5)
        self.assertTrue(len(prog['recent']) == 1)

    def test_theory_and_scenario(self):
        c = self.make_client('writer')
        t = c.post('/api/exams/attempts/', {'course': 'csc-413', 'kind': 'theory', 'count': 2}, format='json').json()
        item_id = t['items'][0]['id']
        # model answer is locked until the question was served in an attempt
        self.assertEqual(c.get(f'/api/exams/items/{item_id}/model/').status_code, 200)
        stranger = self.make_client('stranger')
        self.assertEqual(stranger.get(f'/api/exams/items/{item_id}/model/').status_code, 403)

        marks = t['items'][0]['marks']
        done = c.post(f"/api/exams/attempts/{t['id']}/submit/",
                      {'answers': [{'item': item_id, 'text': 'my answer', 'self_score': 999}]}, format='json').json()
        first = next(i for i in done['items'] if i['id'] == item_id)
        self.assertEqual(first['awarded'], marks)           # clamped to max marks
        self.assertEqual(first['your_text'], 'my answer')

        s = c.post('/api/exams/attempts/', {'course': 'csc-405', 'kind': 'scenario', 'count': 1}, format='json').json()
        self.assertEqual(len(s['items']), 3)
        self.assertTrue(all(i['scenario'] and i['scenario']['case_text'] for i in s['items']))

    def test_empty_selection(self):
        c = self.make_client('empty')
        tid = Topic.objects.filter(course__slug='csc-405').order_by('-order').first().id   # no theory on topic 8
        res = c.post('/api/exams/attempts/', {'course': 'csc-405', 'kind': 'theory', 'topic': tid}, format='json')
        self.assertEqual(res.status_code, 400)
