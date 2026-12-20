#!/usr/bin/env python3
"""Render English certificate translations following the layout of each original."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'assets/documents/certificates/translations'
FONT_DIR = Path('/System/Library/Fonts/Supplemental')
BLUE = '#315f89'
CYAN = '#00a7d0'
INK = '#24292d'
MUTED = '#526171'
FACULTY = 'University of Maribor · Faculty of Electrical Engineering and Computer Science'
NAME = 'Aleksander Kalacun'


def register_fonts():
    pdfmetrics.registerFont(TTFont('Trans', str(FONT_DIR / 'Arial.ttf')))
    pdfmetrics.registerFont(TTFont('TransBold', str(FONT_DIR / 'Arial Bold.ttf')))
    pdfmetrics.registerFontFamily('Trans', normal='Trans', bold='TransBold')
    pdfmetrics.registerFont(TTFont('TransSerif', str(FONT_DIR / 'Times New Roman Bold.ttf')))


def text(c, value, x, top, width, size=12, color=INK, bold=False, center=False, leading=None, markup=False, serif=False):
    style = ParagraphStyle('p', fontName='TransSerif' if serif else ('TransBold' if bold else 'Trans'),
                           fontSize=size, leading=leading or size*1.3, textColor=colors.HexColor(color),
                           alignment=TA_CENTER if center else TA_LEFT)
    p = Paragraph(value if markup else escape(value), style)
    _, h = p.wrap(width, 1000)
    p.drawOn(c, x, top-h)
    return top-h


def rect(c, x, y, w, h, color):
    c.setFillColor(colors.HexColor(color))
    c.rect(x, y, w, h, fill=1, stroke=0)


def start(slug, title, pagesize=A4):
    c = canvas.Canvas(str(OUTPUT / f'{slug}-en.pdf'), pagesize=pagesize)
    c.setTitle(title+' - English reference translation')
    return c


def footer(c, original, w, page=None, dark=False, privacy=False):
    color = '#ffffff' if dark else MUTED
    note = 'English reference translation · Not certified · Original remains authoritative.'
    text(c, note, 30, 35, w-60, 8, color, center=True)
    final = f'Source: {original} · Logos, stamps and signatures are not reproduced.'
    if privacy:
        final += ' Personal birth date omitted.'
    if page:
        final += f' · {page}'
    text(c, final, 30, 23, w-60, 7.5, color, center=True)


def workshop(record):
    slug = record['slug']; w,h = A4; c = start(slug, record['title'])
    facts = dict(record['facts'])
    rect(c, 15, h-102, w-30, 87, CYAN)
    text(c, 'EuroCC · SLING', 35, h-42, w-70, 23, '#ffffff', True)
    text(c, 'CERTIFICATE', 42, h-220, w-84, 34, bold=True, center=True)
    text(c, 'We hereby certify that', 42, h-305, w-84, 14, center=True)
    text(c, NAME, 35, h-354, w-70, 33, CYAN, True, True)
    text(c, 'has completed the training', 42, h-423, w-84, 14, center=True)
    text(c, record['title'], 45, h-465, w-90, 20, bold=True, center=True)
    text(c, 'Training date: '+facts['Training date'], 48, 174, w-96, 14, bold=True)
    rect(c, 15, 47, w-30, 92, '#33393e')
    text(c, record['funding'], 30, 126, w-60, 8.5, '#ffffff', leading=11)
    footer(c, slug+'.pdf', w, '1 / 2'); c.showPage()
    text(c, 'Training duration:', 38, h-64, w-76, 15, bold=True)
    text(c, facts['Training duration'], 38, h-100, w-76, 15, CYAN, True)
    y = text(c, 'Competencies acquired:', 38, h-157, w-76, 15, bold=True)-12
    for value in record['outcomes']:
        y = text(c, '•  '+value, 43, y, w-86, 12, leading=16)-8
    assert y>260, (slug,y)
    col=(w-100)/2
    for i, signer in enumerate(record['signatories']):
        name, _, title = signer.partition(', ')
        x=38 + i*(col+24)
        text(c, name, x, 246, col, 13, bold=True)
        text(c, title, x, 224, col, 10.5, leading=14)
    text(c, 'Certificate no.: '+facts['Certificate number'], 38, 105, w-76, 10)
    text(c, 'Issue date: 9 September (year not printed in the original)', 38, 87, w-76, 10)
    footer(c, slug+'.pdf', w, '2 / 2'); c.showPage(); c.save()


def dean(year, grade, date, slug, original):
    w,h = landscape(A4); c=start(slug, 'Dean’s Award '+str(year), (w,h))
    first = year==2025
    if first:
        rect(c, 0, 0, w,h, BLUE); rect(c, 55, 55, w-110, h-110, '#ffffff')
        x, width=88,w-176
    else:
        rect(c, 0, 0, 190,h, BLUE); rect(c, 0, 0, 15,h, '#234a70')
        x,width=235,w-280
    text(c, FACULTY, x, h-88 if first else h-50, width, 11, BLUE, center=True)
    text(c, 'DEAN’S AWARD', x, h-172 if first else h-119, width, 36, BLUE, True, first, serif=first)
    text(c, 'is presented to the student', x, h-232 if first else h-171, width, 15, center=first)
    text(c, NAME.upper(), x, h-270 if first else h-242, width, 25, BLUE, True, first, serif=first)
    year_level='first' if first else 'second'; academic=f'{year-1}/{year}'
    statement=(f'With this award, I confirm that the student ranks at the very top of the {year_level} year of the university study programme Computer Science and Information Technologies. In the {academic} academic year, he achieved an <b>average grade of {grade}</b> in the {year_level} year of the first-cycle programme. This places him among the <b>top 5% of students in his cohort</b>. I sincerely congratulate the student on this outstanding achievement, the result of diligent work and demonstrated effort, and present him with the Dean’s Award.')
    text(c, statement, x, h-325 if first else h-284, width, 12, center=first, leading=16, markup=True)
    text(c, 'Maribor, '+date, x, 143 if first else 120, width*.43, 11)
    text(c, 'Full Professor Dr. Gorazd Štumberger, university-qualified electrical engineer', x+width*.48, 143 if first else 120, width*.52, 10, center=first)
    footer(c, original, w, dark=first); c.showPage(); c.save()


def top5():
    w,h=A4; c=start('top-5-percent-2026','Certificate of ranking among the top 5%')
    text(c, 'Public Scholarship, Development, Disability and Maintenance Fund of the Republic of Slovenia', 40,h-35,w-80,10,BLUE,True)
    rect(c, 38,h-230,260,116,'#edf4f8'); text(c,'Issuing educational institution',49,h-125,240,10,BLUE,True)
    text(c,'University of Maribor – FERI',49,h-150,240,13,bold=True)
    text(c,'Koroška cesta 46, 2000 Maribor',49,h-180,240,11)
    text(c,'The certificate must be issued after the end of the 2025/2026 academic year.',320,h-140,w-360,11,'#327a31',center=True)
    y=text(c,'CERTIFICATE OF RANKING AMONG THE TOP 5% OF STUDENTS IN THE COHORT',38,h-249,w-76,18,BLUE,True,True)-22
    rows=[('Student:','Aleksander Kalacun'),('Year of study in 2025/2026:','2'),('Study programme:','First-cycle university programme in Computer Science and Information Technologies'),('Ranking:','Among the top 5% of students in the cohort, based on grades obtained in 2025/2026.'),('Student’s average grade in 2025/2026:','10.00'),('Average grade of all students in the same year of the same programme:','8.09')]
    for k,v in rows:
        y=text(c,f'{escape(k)} <b>{escape(v)}</b>',38,y,w-76,11,markup=True,leading=14)-11
    definitions=[('Cohort','All students enrolled regularly, part-time, repeatedly or otherwise in the same year of the same educational programme as the student for whom this institution issues the certificate.'),('Calculation of the average grade','All final numerical grades except the grade of the final thesis obtained from 1 October 2025 to 30 September 2026 are included, regardless of the year to which the completed requirements relate. For two-subject programmes, grades from both subjects are included.'),('Fewer than three grades','For students with fewer than three final numerical grades during this period, all numerical grades obtained in the last two academic years are included.'),('Precision','The average grade is calculated to two decimal places.')]
    for k,v in definitions:
        y=text(c,f'<b>{escape(k)}:</b> {escape(v)}',38,y-4,w-76,9,markup=True,leading=12)-4
    assert y>100,y
    text(c,'Maribor, 13 October 2026',38,99,250,10)
    text(c,'Full Professor Dr. Gorazd Štumberger, Dean',300,99,w-338,10,center=True)
    footer(c,'top_5%.pdf',w); c.showPage(); c.save()


def gamejam():
    w,h=A4;c=start('gamejam-first-place','GameJam first place')
    rect(c,25,48,w-50,h-90,'#167ca5');rect(c,25,h-150,w-50,108,'#22578a')
    text(c,'GAME JAM',50,h-80,w-100,38,'#ffffff',True,True)
    text(c,'1',50,h-222,w-100,100,'#ffdc62',True,True)
    text(c,'FIRST PLACE',50,h-366,w-100,33,'#ffdc62',True,True)
    rect(c,25,h-463,w-50,19,'#317c42')
    text(c,'For the best-developed game at the GAME JAM event!',60,h-510,w-120,24,'#ffffff',True,True)
    text(c,'BEST Maribor · ŠOUM · ACM · IEEE University of Maribor Student Branch · University of Maribor, Faculty of Electrical Engineering and Computer Science',65,155,w-130,10,'#ffffff',center=True)
    text(c,'The original does not print a recipient name or date.',65,82,w-130,9,'#ffffff',center=True)
    footer(c,'gamejam-first-place.pdf',w);c.showPage();c.save()


def hackathon():
    w,h=A4;c=start('hackathon-2025','HackathON 2025 certificate of participation')
    rect(c,0,45,w,h-45,'#32273f')
    text(c,'HackathON',35,h-65,w-70,44,'#ffffff',True,True)
    text(c,'Fly into the future with open science and supercomputing',35,h-140,w-70,14,'#ffffff',center=True)
    text(c,'2025',35,h-201,w-70,35,'#ff6c38',True,True)
    rect(c,45,h-410,w-90,125,'#ef5a28');rect(c,49,h-406,w-98,117,'#ffffff')
    text(c,'CERTIFICATE OF PARTICIPATION IS AWARDED TO:',62,h-307,w-124,13,center=True,bold=True)
    text(c,NAME,62,h-354,w-124,27,bold=True,center=True)
    text(c,'Director of Arnes',w*.55,h-514,w*.38,13,'#ffffff',center=True)
    text(c,'Arnes · Slovenian Society of Informatics · Open Data Slovenia (OPSI) · SLING · EuroCC · Slovenian Open Science Community · University of Ljubljana, Faculty of Computer and Information Science · Slovenian National Commission for UNESCO',49,165,w-98,11,'#ffffff',center=True)
    footer(c,'hackathon-2025.pdf',w);c.showPage();c.save()


def quantum(record):
    w,h=A4;c=start('quantum-programming',record['title']); color='#006987'
    text(c,'REPUBLIC OF SLOVENIA',40,h-56,w-80,15,color,center=True)
    text(c,'UNIVERSITY OF MARIBOR · FERI UM',40,h-81,w-80,14,color,center=True)
    text(c,'CERTIFICATE OF COMPLETION OF A SHORT EDUCATIONAL COURSE',40,h-164,w-80,19,color,True,True)
    text(c,NAME,40,h-256,w-80,22,color,True,True)
    text(c,'fulfilled all requirements on 5 February 2025 for the short educational course',45,h-318,w-90,13,color,center=True)
    text(c,record['title'],45,h-373,w-90,19,color,True,True)
    text(c,'Learning outcomes were assessed and graded.',45,h-432,w-90,13,color,center=True)
    text(c,'Final grade: 10   ·   Total workload: 1 ECTS',45,h-467,w-90,17,color,True,True)
    text(c,'Certificate number: '+dict(record['facts'])['Certificate number'],45,h-535,w-90,10,color,center=True)
    text(c,'Maribor, 5 February 2025',45,h-590,w-90,12,color,center=True)
    text(c,'Dean of FERI UM: Prof. Dr. Gorazd Štumberger',42,210,w-84,12,color)
    text(c,record['funding'],42,145,w-84,8.5,leading=11)
    footer(c,'quantum-programming.pdf',w);c.showPage();c.save()


def sports():
    w,h=A4;c=start('frisbee','Certificate of mandatory content for level 1 sports training')
    text(c,'UNIVERSITY OF LJUBLJANA',38,h-37,w-76,12,'#8e292b',True,True)
    text(c,'Faculty of Sport · Institute of Sport · Centre for Lifelong Learning',38,h-58,w-76,10,center=True)
    text(c,'CERTIFICATE',38,h-116,w-76,24,bold=True,center=True)
    text(c,'We hereby certify that',38,h-157,w-76,12,center=True)
    text(c,NAME,38,h-183,w-76,19,bold=True,center=True)
    y=text(c,'born in Maribor (birth date omitted), participated in the course <b>Mandatory Content for Level 1 Sports Training Programmes</b>, held online (Zoom) from <b>2 to 10 November 2026</b> at the Faculty of Sport in Ljubljana. The course covered the following subjects:',38,h-225,w-76,11,markup=True,leading=14)-10
    topics=[('Responsibility and legislation in sport','Dr. Janez Vodičar, physical education professor (2 hours)','Knowledge of the legal foundations governing sport and the responsibilities arising from the process of conducting sports training.'),('Fundamentals of movement in sport','Prof. Dr. Maja Pajek, physical education professor (5 hours)','Knowledge of motor abilities, physical laws of movement, and the fundamentals of motor control and learning.'),('Fundamentals of sports training','Dr. Samo Rauter, physical education professor (5 hours)','Knowledge and understanding of basic teaching approaches (training goals, contents and methods), methods and resources for developing motor abilities, and ability to conduct and monitor sports training throughout the process.'),('Fundamentals of sports medicine','Domagoj Šutalo, MSc in kinesiology (5 hours)','Knowledge of first aid and basic resuscitation procedures, including use of an automated external defibrillator; ability to administer first aid for musculoskeletal injuries; knowledge of the basics of injury prevention in sport.'),('Psychosocial foundations of sport','Dr. Tanja Kajtna, university-qualified psychologist (5 hours)','Knowledge of developmental psychology (cognitive development, personality traits, motivation) and the foundations and significance of sports psychology (leadership, role of the coach); recognition of social dimensions (communication, ethics, doping, fair play and social inclusion through sport) and forms of violence in sport.')]
    for heading,teacher,body in topics:
        y=text(c,f'<b>{escape(heading)}</b> — {escape(teacher)}',44,y,w-88,10,markup=True,leading=12)-2
        y=text(c,'Knowledge standards: '+body,53,y,w-106,9.5,leading=12)-8
    y=text(c,'The candidate successfully passed the theoretical examination in all subjects.',38,y-4,w-76,11,bold=True)-10
    assert y>100,y
    text(c,'Ljubljana, 17 November 2026',38,y,w-76,10)
    text(c,'CVUŠ Head: Matjaž Kuzma, physical education professor',38,97,245,9)
    text(c,'Vice-Dean for Economic Activities: Assoc. Prof. Dr. Janez Vodičar, physical education professor',310,97,w-348,9)
    footer(c,'frisbee.pdf',w,privacy=True);c.showPage();c.save()


def krka(year):
    """Translate the Krka recognition certificate without reproducing signatures or logos."""
    w, h = A4
    edition, date = {2022: ('52nd', '23 September 2022'),
                     2024: ('54th', '27 September 2024')}[year]
    slug = f'krka-{year}'
    c = start(slug, f'{edition} Krka Prizes - Recognition for a Research Project')
    green = '#123b2b'
    # The green circuit-inspired accent echoes the original's visual hierarchy.
    c.setStrokeColor(colors.HexColor(green))
    c.setLineWidth(10)
    c.setLineCap(1)
    c.line(48, 82, 48, h-90)
    for cy in (82, h-90):
        c.circle(48, cy, 15, stroke=1, fill=0)
    for y, x_end in ((h-213, 203), (h-320, 290)):
        path = c.beginPath()
        path.moveTo(48, y-40); path.lineTo(100, y); path.lineTo(x_end-40, y)
        path.lineTo(x_end, y+39)
        c.drawPath(path, stroke=1, fill=0)
        c.circle(x_end+9, y+48, 13, stroke=1, fill=0)
    text(c, f'{edition.upper()} KRKA PRIZES', 280, h-65, w-320, 15, green, True)
    x, width = 126, w-168
    text(c, NAME.upper(), x, h-365, width, 32, '#3f4542', True, serif=True)
    text(c, 'receives the', x, h-464, width, 15, INK)
    text(c, 'Krka Recognition Award for a Research Project', x, h-503, width, 23, green, True, serif=True)
    roles = [
        ('Aleš Rotar', 'Chair of the Council of the Krka Prizes Fund' if year == 2022 else
         'Member of the Management Board and Chair of the Council of the Krka Prizes Fund'),
        ('Jože Colarič', 'President of the Management Board and Chief Executive Officer of Krka' if year == 2022 else
         'President of the Management Board and Chief Executive Officer, and Chair of the Honorary Committee of the Krka Prizes'),
    ]
    col = (width-18)/2
    for n, (name, role) in enumerate(roles):
        left = x + n*(col+18)
        text(c, name, left, 218, col, 13, INK, True)
        text(c, role, left, 197, col, 10.5, MUTED, leading=14)
    text(c, f'Novo mesto, {date}', x, 71, width, 11)
    if year == 2024:
        text(c, 'KRKA · 70 years', w-158, 71, 125, 10, green, True)
    footer(c, slug+'.pdf', w)
    c.showPage(); c.save()


def main():
    register_fonts(); OUTPUT.mkdir(parents=True,exist_ok=True)
    records=json.loads((ROOT/'tools/certificate-translations.json').read_text())
    for record in records:
        if record['slug'] in ('big-data-python-intro','big-data-python-advanced','cuda-cpp','containers-hpc'):
            workshop(record)
        elif record['slug']=='quantum-programming': quantum(record)
    dean(2025,'9.70','20 November 2025','deans-award-2025','deans_award_2025.pdf')
    dean(2026,'10.00','26 November 2026','dean-award-2026','dean-award-2026.pdf')
    top5(); gamejam(); hackathon(); sports(); krka(2022); krka(2024)
    print('Rendered 13 certificate translations.')


if __name__=='__main__': main()
