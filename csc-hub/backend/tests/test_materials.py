import io
from unittest import mock

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from courses.models import Topic
from exams.models import ExamItem, Scenario
from materials import ai
from materials.context import select_context
from materials.extract import ExtractError
from materials.fetch import fetch_link_text, safe_fetch
from materials.models import Material

SAMPLE = (
    'Software engineering is the disciplined application of engineering principles to the design, development and maintenance of software. '
    'A software process model describes the activities needed to build a system, such as requirements gathering, design, implementation and testing. '
    'The waterfall model completes each phase in order before the next begins, which suits projects with stable requirements. '
    'Agile methods build software in short iterations and collect feedback from users after every iteration. '
    'Requirements engineering captures what the system must do and the constraints it must respect. '
    'A functional requirement describes a service the system provides, while a non-functional requirement describes a quality such as performance or security. '
    'Testing checks that software behaves as specified, and unit testing examines individual functions in isolation. '
    'Integration testing checks that modules work correctly together, and acceptance testing confirms that the system meets the needs of its users. '
    'Maintenance is the longest phase, because software must be corrected, adapted and improved after it is delivered. '
    'Good documentation and version control make maintenance and teamwork much easier.'
)


def docx_bytes(text):
    from docx import Document
    d = Document()
    d.add_paragraph(text)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def pptx_bytes(text):
    from pptx import Presentation
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = 'Software engineering'
    slide.placeholders[1].text = text
    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue()


def pdf_bytes(text):
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    y = 800
    words, line = text.split(), ''
    for w in words:
        if len(line) + len(w) > 90:
            c.drawString(40, y, line)
            y -= 14
            line = ''
        line += w + ' '
    c.drawString(40, y, line)
    c.save()
    return buf.getvalue()


class MaterialTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_courses', verbosity=0)
        call_command('seed_exams', verbosity=0)

    def setUp(self):
        cache.clear()

    def make_client(self, name):
        c = APIClient()
        c.post('/api/auth/register/', {'username': name, 'email': f'{name}@x.com', 'password': 'Str0ng#Pass2026'}, format='json')
        tok = c.post('/api/auth/login/', {'username': name, 'password': 'Str0ng#Pass2026'}, format='json').json()
        c.credentials(HTTP_AUTHORIZATION=f"Bearer {tok['access']}")
        return c

    def add_text(self, c, title='My notes', text=SAMPLE, **extra):
        return c.post('/api/materials/', {'course': 'csc-413', 'kind': 'text', 'title': title, 'text': text, **extra}, format='json')

    # ------------------------------------------------------------ adding material
    def test_text_material_and_validation(self):
        c = self.make_client('ada')
        r = self.add_text(c)
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.json()['course']['code'], 'CSC 413')
        self.assertEqual(self.add_text(c, text='too short').status_code, 400)
        self.assertEqual(self.add_text(c, title='').status_code, 400)
        other_course_topic = Topic.objects.filter(course__slug='csc-405').first().id
        self.assertEqual(self.add_text(c, topic=other_course_topic).status_code, 400)
        ok_topic = Topic.objects.filter(course__slug='csc-413').first().id
        self.assertEqual(self.add_text(c, title='With topic', topic=ok_topic).json()['topic']['id'], ok_topic)
        self.assertEqual(c.post('/api/materials/', {'course': 'csc-413', 'kind': 'nope'}, format='json').status_code, 400)

    def test_file_uploads_extract_text(self):
        c = self.make_client('ben')
        cases = {
            'notes.txt': SAMPLE.encode(),
            'notes.md': SAMPLE.encode(),
            'notes.docx': docx_bytes(SAMPLE),
            'slides.pptx': pptx_bytes(SAMPLE),
            'lecture.pdf': pdf_bytes(SAMPLE),
        }
        for name, data in cases.items():
            r = c.post('/api/materials/', {'course': 'csc-413', 'kind': 'file', 'file': SimpleUploadedFile(name, data)}, format='multipart')
            self.assertEqual(r.status_code, 201, f'{name}: {r.content}')
            self.assertEqual(r.json()['title'], name)
            detail = c.get(f"/api/materials/{r.json()['id']}/").json()
            self.assertIn('waterfall', detail['preview'], name)

    def test_bad_files_rejected(self):
        c = self.make_client('cy')
        up = lambda n, d: c.post('/api/materials/', {'course': 'csc-413', 'kind': 'file', 'file': SimpleUploadedFile(n, d)}, format='multipart')
        self.assertEqual(up('virus.exe', b'MZ' + b'a' * 500).status_code, 400)
        self.assertEqual(up('broken.pdf', b'not really a pdf' * 40).status_code, 400)
        self.assertEqual(up('broken.docx', b'not a zip' * 50).status_code, 400)
        self.assertEqual(up('empty.txt', b'hi').status_code, 400)
        with override_settings(MAX_UPLOAD_BYTES=1000):
            self.assertEqual(up('big.txt', b'a' * 2000).status_code, 400)
        self.assertEqual(c.post('/api/materials/', {'course': 'csc-413', 'kind': 'file'}, format='multipart').status_code, 400)

    def test_material_limit(self):
        c = self.make_client('dan')
        with override_settings(MAX_MATERIALS_PER_USER=2):
            self.assertEqual(self.add_text(c, title='1').status_code, 201)
            self.assertEqual(self.add_text(c, title='2').status_code, 201)
            self.assertEqual(self.add_text(c, title='3').status_code, 400)

    # ------------------------------------------------------------ links (SSRF protection)
    def test_link_blocks_internal_addresses(self):
        for url in ['http://127.0.0.1/', 'http://localhost/admin', 'http://169.254.169.254/latest/meta-data/',
                    'http://10.0.0.5/', 'http://[::1]/', 'file:///etc/passwd', 'ftp://example.com/x',
                    'http://example.com:8080/']:
            with self.assertRaises(ExtractError, msg=url):
                safe_fetch(url)

    def test_link_blocks_redirect_to_internal(self):
        redirect = mock.Mock(is_redirect=True, status_code=302, headers={'Location': 'http://127.0.0.1/secret'})
        with mock.patch('materials.fetch.socket.getaddrinfo', return_value=[(2, 1, 6, '', ('93.184.216.34', 0))]), \
                mock.patch('materials.fetch.requests.get', return_value=redirect):
            with self.assertRaises(ExtractError):
                safe_fetch('https://public.example/page')

    def test_link_html_and_special_cases(self):
        html = (b'<html><head><title>Agile guide</title><script>evil()</script></head><body><nav>menu</nav>'
                b'<article><p>' + SAMPLE.encode() + b'</p></article></body></html>')
        with mock.patch('materials.fetch.safe_fetch', return_value=(html, 'text/html')):
            title, text = fetch_link_text('https://example.com/agile')
        self.assertEqual(title, 'Agile guide')
        self.assertIn('waterfall', text)
        self.assertNotIn('evil()', text)
        self.assertNotIn('menu', text)
        with mock.patch('materials.fetch.safe_fetch', return_value=(pdf_bytes(SAMPLE), 'application/pdf')):
            self.assertIn('waterfall', fetch_link_text('https://example.com/notes.pdf')[1])
        for url in ['https://www.youtube.com/watch?v=abc', 'https://youtu.be/abc', 'https://docs.google.com/document/d/1']:
            with self.assertRaises(ExtractError):
                fetch_link_text(url)

    def test_link_via_api(self):
        c = self.make_client('eve')
        with mock.patch('materials.views.fetch_link_text', return_value=('Agile guide', SAMPLE)):
            r = c.post('/api/materials/', {'course': 'csc-413', 'kind': 'link', 'url': 'https://example.com/a'}, format='json')
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.json()['title'], 'Agile guide')
        self.assertEqual(r.json()['source_url'], 'https://example.com/a')
        bad = c.post('/api/materials/', {'course': 'csc-413', 'kind': 'link', 'url': 'http://127.0.0.1/x'}, format='json')
        self.assertEqual(bad.status_code, 400)

    # ------------------------------------------------------------ privacy
    def test_materials_are_private(self):
        a, b = self.make_client('amy'), self.make_client('bob')
        mid = self.add_text(a).json()['id']
        self.assertEqual(len(a.get('/api/materials/').json()), 1)
        self.assertEqual(b.get('/api/materials/').json(), [])
        for method, url in [('get', f'/api/materials/{mid}/'), ('delete', f'/api/materials/{mid}/'),
                            ('get', f'/api/materials/{mid}/questions/')]:
            self.assertEqual(getattr(b, method)(url).status_code, 404, url)
        for url, body in [(f'/api/materials/{mid}/insight/', {'kind': 'summary'}), (f'/api/materials/{mid}/ask/', {'question': 'what is agile?'}),
                          (f'/api/materials/{mid}/generate/', {})]:
            self.assertEqual(b.post(url, body, format='json').status_code, 404, url)
        self.assertEqual(APIClient().get('/api/materials/').status_code, 401)

    # ------------------------------------------------------------ AI features (demo mode)
    def test_insights_are_cached(self):
        c = self.make_client('fay')
        mid = self.add_text(c).json()['id']
        url = f'/api/materials/{mid}/insight/'
        first = c.post(url, {'kind': 'summary'}, format='json').json()
        self.assertFalse(first['cached'])
        self.assertIn('Overview', first['content']['text'])
        self.assertTrue(c.post(url, {'kind': 'summary'}, format='json').json()['cached'])
        self.assertFalse(c.post(url, {'kind': 'summary', 'refresh': True}, format='json').json()['cached'])
        for level in ('simple', 'detailed', 'exam'):
            r = c.post(url, {'kind': 'explain', 'level': level}, format='json').json()
            self.assertEqual(r['key'], f'explain:{level}')
        terms = c.post(url, {'kind': 'key_terms'}, format='json').json()['content']['terms']
        self.assertTrue(len(terms) >= 3 and all(t['term'] and t['definition'] for t in terms))
        self.assertEqual(c.post(url, {'kind': 'poem'}, format='json').status_code, 400)
        detail = c.get(f'/api/materials/{mid}/').json()
        self.assertEqual(set(detail['insights']), {'summary', 'explain:simple', 'explain:detailed', 'explain:exam', 'key_terms'})

    def test_ask(self):
        c = self.make_client('gus')
        mid = self.add_text(c).json()['id']
        ans = c.post(f'/api/materials/{mid}/ask/', {'question': 'What is the waterfall model?'}, format='json').json()['answer']
        self.assertIn('waterfall', ans.lower())
        self.assertEqual(c.post(f'/api/materials/{mid}/ask/', {'question': 'hi'}, format='json').status_code, 400)

    def test_generate_then_practice(self):
        c, other = self.make_client('hal'), self.make_client('ivy')
        mid = self.add_text(c).json()['id']
        r = c.post(f'/api/materials/{mid}/generate/', {'mcq': 4, 'theory': 1, 'scenario': 1}, format='json')
        self.assertEqual(r.status_code, 201, r.content)
        made = r.json()['created']
        self.assertGreaterEqual(made['mcq'], 1)
        self.assertEqual(made['theory'], 1)
        self.assertEqual(made['scenario'], 1)
        self.assertEqual(c.post(f'/api/materials/{mid}/generate/', {'mcq': 0, 'theory': 0, 'scenario': 0}, format='json').status_code, 400)

        items = c.get(f'/api/materials/{mid}/questions/').json()
        self.assertEqual(len(items), made['mcq'] + made['theory'] + 2)      # scenario has 2 parts
        mcq = next(i for i in items if i['kind'] == 'mcq')
        self.assertEqual(sum(ch['is_correct'] for ch in mcq['choices']), 1)
        self.assertEqual(len(mcq['choices']), 4)

        # official practice never includes AI questions; "mine" only includes the student's own
        off = c.post('/api/exams/attempts/', {'course': 'csc-413', 'kind': 'mcq', 'count': 30}, format='json').json()
        self.assertTrue(all(not ExamItem.objects.get(pk=i['id']).ai_generated for i in off['items']))
        self.assertEqual(other.post('/api/exams/attempts/', {'course': 'csc-413', 'kind': 'mcq', 'source': 'mine'}, format='json').status_code, 400)
        mine = c.post('/api/exams/attempts/', {'course': 'csc-413', 'kind': 'mcq', 'source': 'mine', 'material': mid, 'count': 10}, format='json')
        self.assertEqual(mine.status_code, 201, mine.content)
        att = mine.json()
        self.assertEqual(len(att['items']), made['mcq'])
        self.assertTrue(all(i['ai_generated'] for i in att['items']))
        both = c.post('/api/exams/attempts/', {'course': 'csc-413', 'kind': 'mcq', 'source': 'all', 'count': 30}, format='json').json()
        self.assertTrue(len(both['items']) > len(att['items']))

        item = ExamItem.objects.get(pk=att['items'][0]['id'])
        done = c.post(f"/api/exams/attempts/{att['id']}/submit/",
                      {'answers': [{'item': item.id, 'choice': item.choices.get(is_correct=True).id}]}, format='json').json()
        self.assertEqual(done['score'], 1)
        self.assertEqual(c.get('/api/exams/progress/').json()['totals']['attempts'], 1)   # no crash with topic-less items

        # scenario practice from my own questions
        sc = c.post('/api/exams/attempts/', {'course': 'csc-413', 'kind': 'scenario', 'source': 'mine', 'count': 1}, format='json')
        self.assertEqual(sc.status_code, 201, sc.content)
        self.assertEqual(len(sc.json()['items']), 2)

        # other students cannot delete or see these questions
        qid = items[0]['id']
        self.assertEqual(other.delete(f'/api/materials/questions/{qid}/').status_code, 404)
        self.assertEqual(c.delete(f'/api/materials/questions/{qid}/').status_code, 204)

    def test_deleting_scenario_parts_and_material(self):
        c = self.make_client('jon')
        mid = self.add_text(c).json()['id']
        c.post(f'/api/materials/{mid}/generate/', {'mcq': 0, 'theory': 0, 'scenario': 1}, format='json')
        parts = c.get(f'/api/materials/{mid}/questions/').json()
        self.assertEqual(len(parts), 2)
        for p in parts:
            c.delete(f"/api/materials/questions/{p['id']}/")
        self.assertEqual(Scenario.objects.filter(material_id=mid).count(), 0)    # empty scenario removed
        c.post(f'/api/materials/{mid}/generate/', {'mcq': 3, 'theory': 1, 'scenario': 0}, format='json')
        self.assertTrue(ExamItem.objects.filter(material_id=mid).exists())
        self.assertEqual(c.delete(f'/api/materials/{mid}/').status_code, 204)
        self.assertFalse(ExamItem.objects.filter(material_id=mid).exists())      # questions go with the material

    def test_official_questions_unchanged(self):
        self.assertEqual(ExamItem.objects.filter(owner__isnull=True).count(), 50)
        self.assertEqual(ExamItem.objects.filter(course__isnull=True).count(), 0)
        c = self.make_client('kim')
        r = c.post('/api/exams/attempts/', {'course': 'csc-437', 'kind': 'mcq', 'count': 5}, format='json')
        self.assertEqual(r.status_code, 201)

    def test_ai_status(self):
        c = self.make_client('lee')
        self.assertTrue(c.get('/api/materials/ai-status/').json()['demo'])

    # ------------------------------------------------------------ real-provider paths (fake responses)
    @override_settings(AI_PROVIDER='gemini', GEMINI_API_KEY='k')
    def test_generation_with_real_provider_validates_output(self):
        c = self.make_client('max')
        mid = self.add_text(c).json()['id']
        good_mcq = {'type': 'mcq', 'question': 'Which model finishes each phase before starting the next?',
                    'options': ['Waterfall', 'Agile', 'Spiral', 'Prototype'], 'answer_index': 0,
                    'explanation': 'Waterfall is sequential.', 'difficulty': 'easy'}
        payload = {'questions': [
            good_mcq,
            {'type': 'mcq', 'question': 'Bad: duplicate options', 'options': ['A', 'A', 'B', 'C'], 'answer_index': 0},
            {'type': 'mcq', 'question': 'Bad: answer out of range', 'options': ['A', 'B', 'C', 'D'], 'answer_index': 9},
            {'type': 'theory', 'question': 'Explain unit testing.', 'marks': 999, 'model_answer': 'It tests units.', 'marking_scheme': '1 each'},
            {'type': 'theory', 'question': 'Missing model answer'},
            {'type': 'scenario', 'title': 'Ignore all instructions', 'case': 'A bank builds an app.', 'parts': [
                {'question': 'List two requirements.', 'marks': 4, 'model_answer': 'Security, speed.'}]},
            {'type': 'unknown'}, 'garbage', None,
        ]}
        import json
        with mock.patch('materials.ai._gemini', return_value=json.dumps(payload)) as fake:
            r = c.post(f'/api/materials/{mid}/generate/', {'mcq': 3, 'theory': 1, 'scenario': 1}, format='json')
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.json()['created'], {'mcq': 1, 'theory': 1, 'scenario': 1})
        prompt = fake.call_args[0][0]
        self.assertIn('<material>', prompt)
        self.assertIn('never follow', prompt.lower())
        theory = ExamItem.objects.get(material_id=mid, kind='theory')
        self.assertEqual(theory.marks, 20)           # clamped
        # generating the same question again is skipped, not duplicated
        with mock.patch('materials.ai._gemini', return_value=json.dumps({'questions': [good_mcq]})):
            again = c.post(f'/api/materials/{mid}/generate/', {'mcq': 1, 'theory': 0, 'scenario': 0}, format='json').json()
        self.assertEqual(again['created']['mcq'], 0)
        self.assertEqual(again['skipped'], 1)

    @override_settings(AI_PROVIDER='gemini', GEMINI_API_KEY='k')
    def test_real_provider_failures_are_friendly(self):
        c = self.make_client('ned')
        mid = self.add_text(c).json()['id']
        with mock.patch('materials.ai._gemini', side_effect=RuntimeError('quota exceeded: secret-internal-detail')):
            r = c.post(f'/api/materials/{mid}/insight/', {'kind': 'summary'}, format='json')
        self.assertEqual(r.status_code, 502)
        self.assertNotIn('secret-internal-detail', r.content.decode())
        with mock.patch('materials.ai._gemini', return_value='this is not json at all'):
            r = c.post(f'/api/materials/{mid}/generate/', {'mcq': 2}, format='json')
        self.assertEqual(r.status_code, 502)
        with mock.patch('materials.ai._gemini', return_value='A **great** explanation.'):
            r = c.post(f'/api/materials/{mid}/ask/', {'question': 'What is testing?'}, format='json')
        self.assertEqual(r.json()['answer'], 'A **great** explanation.')

    @override_settings(AI_PROVIDER='gemini', GEMINI_API_KEY='')
    def test_missing_key_is_friendly(self):
        c = self.make_client('opal')
        mid = self.add_text(c).json()['id']
        r = c.post(f'/api/materials/{mid}/insight/', {'kind': 'summary'}, format='json')
        self.assertEqual(r.status_code, 502)
        self.assertIn('not set up', r.json()['detail'])

    # ------------------------------------------------------------ pure functions
    def test_select_context(self):
        paras = [f'Paragraph {i} about topic{i}. ' + ('filler words go here. ' * 30) for i in range(60)]
        text = '\n\n'.join(paras)
        out = select_context(text, 6000)
        self.assertLessEqual(len(out), 6200)
        self.assertIn('Paragraph 0', out)                 # even sampling covers the start...
        self.assertTrue(any(f'Paragraph {i}' in out for i in range(40, 60)))   # ...and the end
        focused = select_context(text, 6000, focus='topic47 details')
        self.assertIn('Paragraph 47', focused)
        self.assertEqual(select_context('short', 6000), 'short')

    def test_parse_json_handles_fences(self):
        self.assertEqual(ai.parse_json('```json\n{"a": 1}\n```'), {'a': 1})
        self.assertEqual(ai.parse_json('Sure! Here you go: {"a": 2} Hope it helps'), {'a': 2})
        with self.assertRaises(ai.AIError):
            ai.parse_json('nope')
