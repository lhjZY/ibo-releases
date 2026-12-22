"""Screenshots of Ibo's real pages (popup and Learn window) against fake bridges, both languages."""
import json, pathlib, re, subprocess, sys, tempfile
web = pathlib.Path('/Users/allen/Documents/ravens-space/project/app/ibo/app/app/web')
out = pathlib.Path(sys.argv[1]); out.mkdir(exist_ok=True)
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
J = json.dumps

def bridge(locale, extra_cases, state):
    return '''window.handlers={};window.listeners={};
window.mygo={on(n,f){(listeners[n]||=[]).push(f);handlers[n]=(...a)=>listeners[n].forEach(g=>g(...a));},call:async(n,...a)=>{
 switch(n){ case 'Workspace.State':return %s; case 'Learn.State':return {writable:true,status:'ready',count:48}; %s }
 return null;}};''' % (J({**state, 'locale': locale}), extra_cases)

def tool(locale, mode, text, reply, wait='300'):
    b = bridge(locale, "case 'Workspace.Run':return %s; case 'Review.Mode':return 'tool';" % J(reply),
               {'engine': reply['engine'], 'aiProvider': 'deepseek', 'split': False, 'pinned': False, 'limit': 4000})
    run = "window.addEventListener('load',async()=>{await new Promise(r=>setTimeout(r,50));handlers['workspace:source'](%s);setTimeout(()=>document.body.dataset.h=Math.ceil(document.body.getBoundingClientRect().height),%s);});" % (J({'mode': mode, 'text': text, 'origin': 7, 'translate': True}), wait)
    return 'index.html', b, run, 560

def review(locale, zh):
    session = {'run': 1, 'position': 3, 'total': 12, 'phase': 'answered', 'paused': False, 'mode': 'translation', 'modeName': '中译英' if zh else 'Chinese to English', 'more': True,
      'prompt': '学习一门语言最好的办法，是每天都用它。', 'entryID': 'e1', 'text': 'The best way to learn a language is to use it every day.',
      'note': '读到的一篇博客' if zh else 'From a blog post', 'groups': '博客、口语' if zh else 'Blogs, Speaking',
      'slots': [{'text': w, 'index': i, **({'trailing': '.'} if i == 11 else {})} for i, w in enumerate('The best way to learn a language is to use it every day'.split())],
      'confirmed': 12, 'words': 12, 'typed': '', 'mistakes': 0, 'grade': 'easy', 'gradeText': '很熟练' if zh else 'Easy', 'answer': 'The best way to learn a language is to use it every day.',
      'structure': {'chunks': [
        {'role': 'subject', 'text': 'The best way to learn a language', 'meaning': '学习一门语言最好的办法' if zh else 'the best way to learn a language', 'explanation': '', 'words': [{'text': 'way', 'ipa': 'weɪ', 'gloss': '方法' if zh else 'way'}, {'text': 'learn', 'ipa': 'lɜːn', 'gloss': '学习' if zh else 'learn'}]},
        {'role': 'predicate', 'text': 'is', 'meaning': '是' if zh else 'is', 'explanation': '系动词，连接主语和补语。' if zh else 'A linking verb between the subject and the complement.', 'words': [{'text': 'is', 'ipa': 'ɪz', 'gloss': '是' if zh else 'is'}]},
        {'role': 'complement', 'text': 'to use it', 'meaning': '使用它' if zh else 'to use it', 'explanation': '', 'words': [{'text': 'use', 'ipa': 'juːz', 'gloss': '使用' if zh else 'use'}]},
        {'role': 'adverbial', 'text': 'every day', 'meaning': '每天' if zh else 'every day', 'explanation': '', 'words': [{'text': 'every', 'ipa': 'ˈevri', 'gloss': '每个' if zh else 'every'}, {'text': 'day', 'ipa': 'deɪ', 'gloss': '天' if zh else 'day'}]}]}}
    view = {'state': 'reviewing', 'session': session, 'speakAfterAnswer': False, 'answerSounds': False}
    b = bridge(locale, "case 'Review.Mode':return 'learn'; default: if(n.startsWith('Review.'))return %s;" % J(view),
               {'engine': 'edge', 'aiProvider': 'deepseek', 'split': False, 'pinned': False, 'limit': 4000})
    run = "window.addEventListener('load',async()=>{await new Promise(r=>setTimeout(r,50));handlers['app:mode']&&handlers['app:mode']('learn');setTimeout(()=>{document.activeElement&&document.activeElement.blur();document.body.dataset.h=Math.ceil(document.body.getBoundingClientRect().height)},400);});"
    return 'index.html', b, run, 560

def saved(locale, zh):
    texts = [('The best way to learn a language is to use it every day.', '学习一门语言最好的办法，是每天都用它。', ['blog', 'talk']),
             ("Let's grab a coffee before the meeting starts.", '会议开始前去喝杯咖啡吧。', ['talk']),
             ('Could you walk me through the changes?', '能带我过一遍这些改动吗？', ['work', 'talk']),
             ('It depends on what you want to optimize for.', '取决于你想优化什么。', ['work']),
             ("I'll get back to you by the end of the day.", '我今天下班前回复你。', ['work']),
             ('She has a point, but the timing is wrong.', '她说得有道理，但时机不对。', ['blog']),
             ('We are still figuring out the details.', '细节我们还在确定。', []),
             ('That is easier said than done.', '说起来容易做起来难。', ['talk']),
             ('Take it one step at a time.', '一步一步来。', []),
             ("Let's call it a day.", '今天就到这里吧。', ['talk'])]
    entries = [{'id': 'e%d' % i, 'kind': 'sentence', 'text': t, 'meaning': m, 'note': ('读到的一篇博客' if zh else 'From a blog post') if i == 0 else '',
                'tags': [], 'origin': 'translation', 'engine': '微软翻译' if zh else 'Microsoft Translator', 'addCount': 1,
                'createdAt': '2026-12-22T02:00:00Z', 'lastAddedAt': '2026-12-22T02:00:00Z', 'mastered': i in (4, 8), 'due': i in (0, 2, 3), 'groups': g,
                'practice': [{'at': '2026-12-21T02:00:00Z', 'mode': '中译英' if zh else 'Chinese to English', 'grade': '记住了' if zh else 'Good'}] if i == 0 else []}
               for i, (t, m, g) in enumerate(texts)]
    groups = [{'id': i, 'name': z if zh else e, 'count': c} for i, z, e, c in
              [('blog', '博客', 'Blogs', 14), ('talk', '口语', 'Speaking', 21), ('work', '工作邮件', 'Work email', 9)]]
    view = {'entries': entries, 'page': 1, 'pages': 3, 'total': 48, 'savedToday': 6, 'groups': groups,
            'writable': True, 'status': 'ready', 'saveFailed': False, 'maxGroups': False}
    today = {'left': 14, 'streak': 12, 'total': 48, 'studyDays': 0, 'answers': 0, 'days': []}
    b = bridge(locale, "case 'Learn.Today':return %s; case 'Learn.Notebook':return %s;" % (J(today), J(view)), {})
    run = "window.addEventListener('load',async()=>{await new Promise(r=>setTimeout(r,80));document.querySelector('.nav[data-scope=\"all\"]').click();await new Promise(r=>setTimeout(r,80));document.querySelector('#list .row').click();setTimeout(()=>{document.activeElement&&document.activeElement.blur();document.body.dataset.h=640},400);});"
    return 'learn.html', b, run, 900

def shoot(name, page, b, run, width, height=900):
    with tempfile.TemporaryDirectory() as temp:
        html = (web / page).read_text(encoding='utf-8').replace('<head>', '<head><base href="' + web.as_uri() + '/">')
        script = re.search(r'<script src="(app|learn)\.js"></script>', html).group(0)
        html = html.replace(script, '<script>' + b + '</script>' + script + '<script>' + run + '</script>')
        p = pathlib.Path(temp) / 'p.html'; p.write_text(html, encoding='utf-8')
        args = [CHROME, '--headless', '--disable-gpu', '--no-first-run', '--hide-scrollbars', '--allow-file-access-from-files', '--force-device-scale-factor=2',
                '--user-data-dir=' + temp + '/profile', '--virtual-time-budget=6000']
        dom = subprocess.run(args + ['--dump-dom', '--window-size=%d,%d' % (width, height), p.as_uri()], capture_output=True, text=True, timeout=60).stdout
        h = int(re.search(r'data-h="(\d+)"', dom).group(1))
        subprocess.run(args + ['--screenshot=' + str(out / (name + '.png')), '--window-size=%d,%d' % (width, h), p.as_uri()], capture_output=True, timeout=60)
        print(name, width, h)

for locale in ('zh-CN', 'en'):
    zh = locale == 'zh-CN'; sfx = 'zh' if zh else 'en'
    src, tgt = ('The best way to learn a language is to use it every day, even if only for a few minutes.', '学习一门语言最好的办法，是每天都用它，哪怕只有几分钟。')
    if not zh: src, tgt = tgt, src
    shoot('translate-' + sfx, *tool(locale, 'translation', src, {'text': tgt, 'mode': 'translation', 'engine': 'edge'}))
    corrected = 'Thanks for your reply. I have attached the report. Please let me know if you have any questions.'
    shoot('check-' + sfx, *tool(locale, 'grammar', 'Thanks for your reply. I has attached the report, please let me know if you have any question.', {
        'text': corrected, 'mode': 'grammar', 'engine': 'deepseek',
        'grammar': {'Status': 'checked', 'CorrectedText': corrected, 'Meaning': '感谢回复。我已附上报告，如有问题请告诉我。' if zh else 'Thanks for replying. The report is attached; tell me if anything is unclear.',
                    'Issues': [{'Original': 'has', 'Replacement': 'have', 'Explanation': '主语 I 后用 have。' if zh else 'Use “have” after “I”.'},
                               {'Original': 'question', 'Replacement': 'questions', 'Explanation': 'any 后接可数名词复数。' if zh else 'Use the plural after “any”.'}]},
        'diff': [{'Text': 'Thanks for your reply. I ', 'Changed': False}, {'Text': 'have', 'Changed': True}, {'Text': ' attached the report', 'Changed': False}, {'Text': '. Please', 'Changed': True}, {'Text': ' let me know if you have any ', 'Changed': False}, {'Text': 'questions', 'Changed': True}, {'Text': '.', 'Changed': False}]}))
    shoot('review-' + sfx, *review(locale, zh))
    shoot('saved-' + sfx, *saved(locale, zh), height=640)
