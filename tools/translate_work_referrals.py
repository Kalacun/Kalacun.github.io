#!/usr/bin/env python3
"""Render English translations of the three student-work referrals using ReportLab."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'assets/documents/certificates/translations'
FONT_DIR = Path('/System/Library/Fonts/Supplemental')
BLUE = colors.HexColor('#1478bf')
GREEN = colors.HexColor('#f2f8e6')
INK = colors.HexColor('#18252d')
MUTED = colors.HexColor('#55616b')
W, H = landscape(A4)
FACULTY = 'Faculty of Electrical Engineering and Computer Science, Maribor'

RECORDS = [
    dict(slug='lis', employer='University of Maribor', employer_id='0104957',
         address='Slomškov trg 15, 2000 Maribor', vat='SI71674705',
         recipient=['University of Maribor', FACULTY, 'Koroška cesta 46, 2000 Maribor'],
         number='1026045032', issued='13 November 2026', start='13 November 2026',
         end='30 September 2027', role='Research (175)',
         location='Intelligent Systems Laboratory'),
    dict(slug='izum1', employer='IZUM', employer_id='6400015',
         address='Prešernova ulica 17, 2000 Maribor', vat='SI98148486',
         recipient=['IZUM', 'Prešernova ulica 17, 2000 Maribor'],
         number='1025003655', issued='3 April 2025', start='3 April 2025',
         end='30 September 2025', role='Research work (A082)'),
    dict(slug='izum2', employer='IZUM', employer_id='6400015',
         address='Prešernova ulica 17, 2000 Maribor', vat='SI98148486',
         recipient=['IZUM', 'Prešernova ulica 17, 2000 Maribor'],
         number='1025030226', issued='15 September 2025', start='1 October 2025',
         end='30 September 2026', role='Research work (A082)'),
]

TERMS = [
    'The employer undertakes to ensure occupational safety and health measures for the ŠS member. ŠS bears no material liability or liability for damages for the work of its members, as each ŠS member is independently responsible for their work.',
    'The employer must confirm a copy of the valid referral for the ŠS member at the start of work. Articles 19 to 21 of the Rules on the Conditions for Carrying Out the Activities of Employment Agencies apply to the handling of the referral.',
    'On the basis of the received record of hours worked, we will issue an invoice in accordance with the applicable legislation.',
    'We will transfer the earnings to the member of ŠS d.o.o. immediately after the invoice is paid. The invoice is payable within 8 days of issue unless otherwise agreed or prescribed. By receiving and signing the referral, the employer declares that it is fully familiar with and accepts the current General Terms and Conditions of ŠS d.o.o., published at http://www.studentski-servis.com/o-nas/splosni-pogoji, which form an integral part of the referral.',
    'The employer undertakes to calculate and pay the ŠS member for the hours actually worked, taking into account the minimum gross hourly rate. The member receives the corresponding net amount after calculation and payment of the pension and disability insurance contribution of 15.50% of the agreed gross hourly rate, reduced by 10% for standardised expenses.',
]


def register_fonts():
    pdfmetrics.registerFont(TTFont('Referral', str(FONT_DIR / 'Arial.ttf')))
    pdfmetrics.registerFont(TTFont('ReferralBold', str(FONT_DIR / 'Arial Bold.ttf')))


def paragraph(c, text, x, top, width, size=10, leading=13, bold=False, color=INK):
    style = ParagraphStyle('p', fontName='ReferralBold' if bold else 'Referral',
                           fontSize=size, leading=leading, textColor=color, alignment=TA_LEFT)
    item = Paragraph(escape(text).replace("\n", "<br/>"), style)
    _, height = item.wrap(width, H)
    item.drawOn(c, x, top-height)
    return top-height


def line(c, x, y, width):
    c.setStrokeColor(BLUE)
    c.setLineWidth(.45)
    c.line(x, y, x+width, y)


def box(c, x, top, width, height, label, rows):
    c.setFillColor(GREEN)
    c.rect(x, top-height, width, height, stroke=0, fill=1)
    y = paragraph(c, label, x+11, top-9, width-22, 9, 12, color=BLUE)-5
    for value, bold in rows:
        y = paragraph(c, value, x+11, y, width-22, 10, 13, bold=bold)-3
    return y


def render(record):
    target = OUTPUT / f'{record["slug"]}-en.pdf'
    c = canvas.Canvas(str(target), pagesize=(W, H))
    c.setTitle(f'Student-work referral {record["number"]} - English reference translation')
    c.setAuthor('English translation for Aleksander Kalacun’s academic website')
    left, main, right = 34, 286, W-34
    side_w, main_w = 230, right-main

    paragraph(c, 'e-Študentski servis', left, H-29, side_w, 17, 20, True, BLUE)
    paragraph(c, 'Student employment service', left, H-54, side_w, 9, 12, color=MUTED)
    paragraph(c, 'STUDENT-WORK REFERRAL', main, H-28, main_w, 21, 25, True)
    paragraph(c, 'English reference translation', main, H-56, main_w, 10, 13, color=BLUE)

    box(c, left, H-83, side_w, 112, 'Employer’s registered office', [
        (record['employer_id'], False), (record['employer'], True),
        (record['address'], False), ('VAT ID: '+record['vat'], False)])
    y = box(c, left, H-210, side_w, 202, 'Notification / issuing branch', [
        ('ŠS d.o.o. – Maribor branch', True), ('Slovenska ul. 16, 2000 Maribor', False),
        ('Tel. 02 230 29 23; fax 02 230 29 20', False), ('maribor@studentski-servis.com', False)])
    paragraph(c, 'Before work begins, the employer confirms the referral in the online business portal.',
              left+11, y-15, side_w-22, 10, 14)

    y = paragraph(c, 'Addressee', main, H-85, main_w, 9, 12, color=BLUE)-3
    for i, value in enumerate(record['recipient']):
        y = paragraph(c, value, main, y, main_w, 11, 14, bold=(i == 0))-1
    y = paragraph(c, 'Referral no. '+record['number'], main, H-148, main_w, 17, 20, True, BLUE)-10
    line(c, main, y, main_w)
    y -= 9
    paragraph(c, 'Issue date: '+record['issued'], main, y, 222, 10, 13)
    paragraph(c, 'Issued for: Aleksander Kalacun', main+225, y, main_w-225, 11, 14, True)
    y -= 21
    paragraph(c, 'Date of birth: [omitted]', main, y, 222, 9, 12, color=MUTED)
    paragraph(c, 'Member tax no.: [omitted]', main+225, y, main_w-225, 9, 12, color=MUTED)
    y -= 17
    y = paragraph(c, 'Faculty/school: '+FACULTY, main, y, main_w, 10, 13)-7
    line(c, main, y, main_w)
    y -= 9
    y = paragraph(c, 'Type of work: '+record['role'], main, y, main_w, 13, 16, True)-6
    y = paragraph(c, 'Referral validity / authorised work period', main, y, main_w, 9, 12, color=BLUE)-2
    y = paragraph(c, record['start']+' – '+record['end'], main, y, main_w, 13, 16, True)-5
    if record.get('location'):
        y = paragraph(c, 'Work location: '+record['location'], main, y, main_w, 10, 13, True)-4
    line(c, main, y, main_w)
    y -= 9
    for i, term in enumerate(TERMS, 1):
        paragraph(c, str(i)+'.', main, y, 13, 8, 10, color=BLUE)
        y = paragraph(c, term, main+14, y, main_w-14, 8, 10, color=INK)-3
    assert y >= 76, (record['slug'], y)

    paragraph(c, 'Employer: confirmed at the start of work (as marked in the original)', left, 160, side_w, 9, 12, True)
    paragraph(c, 'Issuer: ŠS d.o.o. (ŠS)\nRegistered office: Slovenska c. 40, 1000 Ljubljana\nVAT ID: SI93360894', left, 118, side_w, 9, 12)
    line(c, left, 62, W-2*left)
    paragraph(c, 'Unofficial English reference translation. Original document remains authoritative. Personal birth date and tax number omitted; original logos, stamps and signatures are not reproduced.', left, 54, W-2*left, 8, 10, color=MUTED)
    paragraph(c, 'Source: '+record['slug']+'.png  |  www.studentski-servis.com', left, 27, W-2*left, 8, 10, color=MUTED)
    c.showPage()
    c.save()
    print(target.relative_to(ROOT))


if __name__ == '__main__':
    register_fonts()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for record in RECORDS:
        render(record)
