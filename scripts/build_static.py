#!/usr/bin/env python3
"""content.js의 글마다 '그대로 읽을 수 있는' 페이지를 만듭니다.

홈페이지의 글 화면(disease.html 등)은 브라우저가 자바스크립트로 그려서,
ChatGPT·Perplexity·Claude 같은 AI 검색의 수집 프로그램에는 빈 페이지로 보입니다.
이 스크립트는 같은 글을 HTML에 글자 그대로 담은 페이지를 만듭니다.

만드는 것
- column/<slug>.html  : 글 1편마다 1개 (검색엔진용 병원·글 정보 포함)
- column/index.html   : 전체 글 목록
- llms.txt            : AI용 병원 소개 + 글 목록
- sitemap.xml         : <!-- column-static --> 구간을 새로 씀
- columns·disease·exam·clinic·tms.html : <!-- column-links --> 구간(noscript 글 링크)을 새로 씀

사용법: 저장소 맨 위 폴더에서  python3 scripts/build_static.py
글을 추가·수정한 뒤 매번 실행하고, 바뀐 파일을 함께 커밋합니다.
"""
import html
import json
import os
import re
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://www.smartneuro.co.kr'
OUT = os.path.join(ROOT, 'column')

CLINIC = {
    'name': '삼성스마트신경과 부산점',
    'phone': '051-558-5898',
    'address': '부산광역시 동래구 중앙대로 1523 SK허브스카이 2층',
    'area': '동래 온천장역',
    'hours': [
        '평일 09:00–18:00 (화·목 19:00까지)',
        '토요일 08:30–13:00',
        '점심시간 12:30–14:00',
        '일요일·법정공휴일 휴진',
    ],
    'summary': ('신경과 전문의 3인이 진료하는 신경과의원입니다. 병원 안에 MRI·MRA(뇌, 경추·요추)를 갖추어 '
                '두통은 일차성·이차성 두통을, 어지럼증은 귀에서 오는 말초성과 뇌에서 오는 중추성을 함께 감별하고 치료합니다. '
                '수면다원검사·양압기 치료, 정량뇌파, 비디오안진검사, 뇌혈류·경동맥초음파, 자율신경검사, 신경전도·근전도검사, '
                '경두개자기자극(TMS), 물리치료실을 운영합니다.'),
}

GROUPS = [
    ('headache', '두통'), ('dizziness', '어지럼증'), ('sleep', '수면장애'),
    ('autonomic', '자율신경장애'), ('peripheral', '말초신경질환'), ('other', '기타 신경질환'),
]
GROUP_NAME = dict(GROUPS)


def load_articles():
    s = open(os.path.join(ROOT, 'content.js'), encoding='utf-8').read()
    key = 'window.SN_ARTICLES = '
    i = s.index(key) + len(key)
    data, _ = json.JSONDecoder().raw_decode(s, i)
    return data


def original_url(slug, a):
    """사진·그림이 함께 나오는 원래 화면 주소."""
    if slug == 'tms':
        return SITE + '/tms.html'
    if slug.startswith('exam-'):
        return SITE + '/exam.html?slug=' + a.get('parent', '')
    return SITE + '/disease.html?d=' + slug


def kind(slug):
    return '검사 안내' if slug.startswith('exam-') else ('치료 안내' if slug == 'tms' else '질환 안내')


def esc(t):
    return html.escape(t, quote=True)


def segs_html(segs):
    out = []
    for seg in segs or []:
        text, strong = seg[0], (seg[1] if len(seg) > 1 else 0)
        out.append('<strong>%s</strong>' % esc(text) if strong else esc(text))
    return ''.join(out)


def segs_text(segs):
    return ''.join(seg[0] for seg in segs or [])


def blocks_html(blocks):
    out = []
    for b in blocks:
        t = b.get('t')
        if t == 'h2':
            out.append('<h2>%s</h2>' % segs_html(b.get('segs')))
        elif t == 'h3':
            out.append('<h3>%s</h3>' % segs_html(b.get('segs')))
        elif t == 'p':
            out.append('<p>%s</p>' % segs_html(b.get('segs')))
        elif t == 'ctitle':
            out.append('<p class="ctitle">%s</p>' % segs_html(b.get('segs')))
        elif t in ('ul', 'check'):
            cls = ' class="check"' if t == 'check' else ''
            items = ''.join('<li>%s</li>' % segs_html(it) for it in b.get('items', []))
            out.append('<ul%s>%s</ul>' % (cls, items))
        elif t == 'img':
            src = '../assets/photos/' + b.get('src', '')
            cap = b.get('caption', '')
            out.append('<figure><img src="%s" alt="%s" loading="lazy"><figcaption>%s</figcaption></figure>'
                       % (esc(src), esc(cap), esc(cap)))
    return '\n'.join(out)


STYLE = '''
body{margin:0;background:#fcfbf8;color:#25303b;font-family:'Noto Sans KR',sans-serif;line-height:1.75;word-break:keep-all;overflow-wrap:break-word}
a{color:#1f6fb5;text-decoration:none}a:hover{text-decoration:underline}
header{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 20px;border-bottom:1px solid #e2e5ea;background:#fff}
header img{height:38px;width:auto;display:block}
header .cta{background:#1f6fb5;color:#fff;padding:9px 16px;border-radius:4px;font-weight:700;font-size:14px;white-space:nowrap}
main{max-width:820px;margin:0 auto;padding:36px 24px 72px}
.crumb{font-size:13px;color:#6b7480}
h1{font-size:32px;line-height:1.35;margin:10px 0 10px}
.summary{font-size:17px;color:#4b5562}
h2{font-size:23px;margin:40px 0 12px;line-height:1.4}
h3{font-size:19px;margin:28px 0 8px}
p,li{font-size:16px}
.ctitle{font-weight:700;margin:24px 0 6px}
ul.check{list-style:none;padding-left:0}ul.check li{padding-left:1.6em;position:relative}ul.check li:before{content:'✓';position:absolute;left:0;color:#2a8a7e;font-weight:700}
figure{margin:24px 0}figure img{max-width:100%;height:auto;border-radius:8px;border:1px solid #e2e5ea}figcaption{font-size:13px;color:#6b7480;margin-top:6px}
.note{margin-top:40px;padding:16px 18px;background:#f1f5f9;border-radius:8px;font-size:15px}
footer{border-top:1px solid #e2e5ea;padding:24px;font-size:14px;color:#4b5562;text-align:center;line-height:1.8}
.list h2{font-size:20px;margin-top:32px}.list li{margin:6px 0}.list .s{display:block;font-size:14px;color:#6b7480}
@media (max-width:640px){h1{font-size:25px}h2{font-size:20px}main{padding:28px 18px 56px}header img{height:30px}}
'''


def clinic_jsonld():
    return {
        '@type': ['MedicalClinic', 'MedicalBusiness'],
        '@id': SITE + '/#clinic',
        'name': CLINIC['name'],
        'url': SITE + '/',
        'telephone': '+82-51-558-5898',
        'medicalSpecialty': 'Neurologic',
        'address': {
            '@type': 'PostalAddress',
            'streetAddress': '중앙대로 1523 SK허브스카이 2층',
            'addressLocality': '동래구',
            'addressRegion': '부산광역시',
            'addressCountry': 'KR',
        },
    }


def page(title, desc, canonical, body, jsonld):
    ld = json.dumps(jsonld, ensure_ascii=False)
    return '''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="{clinic}">
<link rel="icon" type="image/png" href="../assets/favicon-64.png">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700;900&display=swap" rel="stylesheet">
<style>{style}</style>
<script type="application/ld+json">{ld}</script>
</head>
<body>
<header>
  <a href="../index.html"><img src="../assets/logo-wordmark.svg" alt="삼성스마트신경과 부산점"></a>
  <a class="cta" href="../index.html#reserve">진료상담</a>
</header>
<main>
{body}
</main>
<footer>
  <strong>{clinic}</strong> · 신경과 전문의 3인 진료<br>
  {address} ({area}) · 대표전화 <a href="tel:{phone}">{phone}</a><br>
  {hours}
</footer>
</body>
</html>
'''.format(title=esc(title), desc=esc(desc), canonical=esc(canonical), clinic=esc(CLINIC['name']),
           style=STYLE, ld=ld.replace('</', '<\\/'), body=body, address=esc(CLINIC['address']),
           area=esc(CLINIC['area']), phone=CLINIC['phone'], hours=' · '.join(esc(h) for h in CLINIC['hours']))


def article_page(slug, a):
    url = '%s/column/%s.html' % (SITE, slug)
    group = GROUP_NAME.get(a.get('parent'), kind(slug))
    body = '''<div class="crumb"><a href="../index.html">홈</a> &gt; <a href="./index.html">원장칼럼</a> &gt; {group}</div>
<h1>{title}</h1>
<p class="summary">{summary}</p>
{blocks}
<div class="note">이 글은 {clinic} 신경과 전문의가 환자분들께 드리는 건강 정보입니다. 증상이 비슷하다고 스스로 진단하지 마시고 진료를 통해 확인하세요.<br>
<a href="{orig}">그림과 함께 보기</a> · <a href="./index.html">다른 글 보기</a> · 진료 문의 <a href="tel:{phone}">{phone}</a></div>'''.format(
        group=esc(group), title=esc(a['title']), summary=esc(a.get('summary', '')),
        blocks=blocks_html(a.get('blocks', [])), clinic=esc(CLINIC['name']),
        orig=esc(original_url(slug, a)), phone=CLINIC['phone'])
    ld = {
        '@context': 'https://schema.org',
        '@graph': [
            clinic_jsonld(),
            {
                '@type': 'MedicalWebPage',
                '@id': url,
                'url': url,
                'name': a['title'],
                'headline': a['title'],
                'description': a.get('summary', ''),
                'inLanguage': 'ko',
                'about': {'@type': 'MedicalCondition' if not slug.startswith('exam-') and slug != 'tms'
                          else 'MedicalProcedure', 'name': a['title']},
                'publisher': {'@id': SITE + '/#clinic'},
                'author': {'@id': SITE + '/#clinic'},
                'isPartOf': {'@type': 'WebSite', 'name': CLINIC['name'], 'url': SITE + '/'},
            },
        ],
    }
    return page('%s | %s' % (a['title'], CLINIC['name']), a.get('summary', ''), url, body, ld)


def index_page(arts):
    parts = ['<div class="crumb"><a href="../index.html">홈</a> &gt; 원장칼럼</div>',
             '<h1>원장칼럼 — 신경과 질환·검사 안내</h1>',
             '<p class="summary">%s</p>' % esc(CLINIC['summary']), '<div class="list">']
    sections = GROUPS + [('_exam', '검사·치료 안내')]
    for key, name in sections:
        if key == '_exam':
            items = [(s, a) for s, a in arts.items() if s.startswith('exam-') or s == 'tms']
        else:
            items = [(s, a) for s, a in arts.items() if a.get('parent') == key]
        if not items:
            continue
        parts.append('<h2>%s</h2><ul>' % esc(name))
        for s, a in items:
            parts.append('<li><a href="./%s.html">%s</a><span class="s">%s</span></li>'
                         % (esc(s), esc(a['title']), esc(a.get('summary', ''))))
        parts.append('</ul>')
    parts.append('</div>')
    url = SITE + '/column/'
    ld = {'@context': 'https://schema.org', '@graph': [clinic_jsonld(), {
        '@type': 'CollectionPage', 'url': url, 'name': '원장칼럼', 'inLanguage': 'ko',
        'publisher': {'@id': SITE + '/#clinic'}}]}
    return page('원장칼럼 | %s' % CLINIC['name'],
                '삼성스마트신경과 부산점 신경과 전문의가 쓴 두통·어지럼증·수면장애·자율신경·말초신경 질환과 검사 안내 글 모음.',
                url, '\n'.join(parts), ld)


def llms_txt(arts):
    lines = ['# %s' % CLINIC['name'], '', '> ' + CLINIC['summary'], '',
             '- 주소: %s (%s)' % (CLINIC['address'], CLINIC['area']),
             '- 대표전화: %s' % CLINIC['phone'],
             '- 진료시간: ' + ', '.join(CLINIC['hours']),
             '- 홈페이지: %s/' % SITE, '', '## 원장칼럼 (질환·검사 안내)', '']
    for s, a in arts.items():
        lines.append('- [%s](%s/column/%s.html): %s' % (a['title'], SITE, s, a.get('summary', '')))
    return '\n'.join(lines) + '\n'


def update_sitemap(arts):
    path = os.path.join(ROOT, 'sitemap.xml')
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'\n?  <!-- column-static start -->.*?<!-- column-static end -->', '', s, flags=re.S)
    dates = dict(re.findall(r'disease\.html\?d=([a-z0-9-]+)</loc><lastmod>([0-9-]+)', s))
    today = datetime.date.today().isoformat()
    rows = ['  <!-- column-static start -->',
            '  <url><loc>%s/column/</loc><lastmod>%s</lastmod></url>' % (SITE, today)]
    for slug in arts:
        rows.append('  <url><loc>%s/column/%s.html</loc><lastmod>%s</lastmod></url>'
                    % (SITE, slug, dates.get(slug, '2026-12-14')))
    rows.append('  <!-- column-static end -->')
    s = s.replace('</urlset>', '\n'.join(rows) + '\n</urlset>')
    open(path, 'w', encoding='utf-8').write(s)


LINK_PAGES = ['columns.html', 'disease.html', 'exam.html', 'clinic.html', 'tms.html']


def update_link_pages(arts):
    """자바스크립트로 그려지는 페이지에도, 자바스크립트를 실행하지 않는 AI 수집 프로그램이
    따라갈 수 있는 글 목록 링크(noscript)를 넣습니다."""
    items = ''.join('<li><a href="./column/%s.html">%s</a></li>' % (esc(sl), esc(a['title'])) for sl, a in arts.items())
    block = ('<!-- column-links start --><noscript><p>삼성스마트신경과 부산점 원장칼럼(질환·검사 안내): '
             '<a href="./column/">전체 글 목록</a></p><ul>%s</ul></noscript><!-- column-links end -->' % items)
    for name in LINK_PAGES:
        path = os.path.join(ROOT, name)
        t = open(path, encoding='utf-8').read()
        if '<!-- column-links start -->' in t:
            t = re.sub(r'<!-- column-links start -->.*?<!-- column-links end -->', lambda m: block, t, flags=re.S)
        else:
            assert t.count('<body>\n') == 1, name
            t = t.replace('<body>\n', '<body>\n' + block + '\n', 1)
        open(path, 'w', encoding='utf-8').write(t)


def main():
    arts = load_articles()
    os.makedirs(OUT, exist_ok=True)
    for slug, a in arts.items():
        with open(os.path.join(OUT, slug + '.html'), 'w', encoding='utf-8') as f:
            f.write(article_page(slug, a))
    # content.js에서 사라진 글의 페이지는 지움
    for name in os.listdir(OUT):
        if name.endswith('.html') and name != 'index.html' and name[:-5] not in arts:
            os.remove(os.path.join(OUT, name))
    with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(index_page(arts))
    with open(os.path.join(ROOT, 'llms.txt'), 'w', encoding='utf-8') as f:
        f.write(llms_txt(arts))
    update_sitemap(arts)
    update_link_pages(arts)
    print('글 페이지 %d개 + 목록 + llms.txt + sitemap 갱신' % len(arts))


if __name__ == '__main__':
    main()
