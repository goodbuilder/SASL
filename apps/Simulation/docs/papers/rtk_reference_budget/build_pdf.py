#!/usr/bin/env python3
"""Render reviewed HTML as PDF using reportlab and beautifulsoup4.

Packaged Nanum Gothic font: fonts/OFL.txt;
source google/fonts ofl/nanumgothic/NanumGothic-Regular.ttf.
"""
from pathlib import Path
from html import escape
import re
from bs4 import BeautifulSoup, NavigableString
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether

HERE=Path(__file__).resolve().parent
pdfmetrics.registerFont(TTFont('PaperKR',str(HERE/'fonts/NanumGothic-Regular.ttf')))
pdfmetrics.registerFontFamily('PaperKR',normal='PaperKR',bold='PaperKR',italic='PaperKR',boldItalic='PaperKR')
pdfmetrics.registerFont(TTFont('PaperMath',str(HERE/'fonts/DejaVuSans.ttf')))
pdfmetrics.registerFontFamily('PaperMath',normal='PaperMath',bold='PaperMath',italic='PaperMath',boldItalic='PaperMath')
styles={
 'p':ParagraphStyle('body',fontName='PaperKR',fontSize=9.5,leading=15,spaceAfter=7,wordWrap='CJK'),
 'h1':ParagraphStyle('title',fontName='PaperKR',fontSize=17,leading=25,spaceAfter=16,wordWrap='CJK',keepWithNext=True),
 'h2':ParagraphStyle('section',fontName='PaperKR',fontSize=12,leading=18,spaceBefore=13,spaceAfter=8,keepWithNext=True,wordWrap='CJK'),
 'h3':ParagraphStyle('subsection',fontName='PaperKR',fontSize=10.5,leading=16,spaceBefore=8,spaceAfter=6,keepWithNext=True,wordWrap='CJK'),
 'caption':ParagraphStyle('caption',fontName='PaperKR',fontSize=8,leading=12,spaceAfter=6,wordWrap='CJK'),
 'cell':ParagraphStyle('cell',fontName='PaperKR',fontSize=7.5,leading=11,wordWrap='CJK'),
 'eq':ParagraphStyle('eq',fontName='PaperKR',fontSize=8.5,leading=16,spaceAfter=9,backColor=colors.HexColor('#f2f5f8'),wordWrap='CJK'),
}

def inline(node):
 if isinstance(node,NavigableString):
  # Keep math and Latin combining accents in the math-capable font.
  return ''.join(escape(part) if re.search('[가-힣ㄱ-ㅎㅏ-ㅣ]',part)
                 else '<font name="PaperMath">'+escape(part)+'</font>'
                 for part in re.split('([가-힣ㄱ-ㅎㅏ-ㅣ]+)',str(node).replace('\u3000','  ')) if part)
 content=''.join(inline(x) for x in node.children)
 if node.name=='br':return '<br/>'
 if node.name in ('b','i','sub','sup'):return f'<{node.name}>{content}</{node.name}>'
 if node.name=='em':return '<i>'+content+'</i>'
 if node.name=='small':return '<font size="11">'+content+'</font>'
 if node.name=='a' and node.get('href','').startswith('http'):
  return '<link href="'+escape(node['href'],quote=True)+'" color="#175899">'+content+'</link>'
 return content

soup=BeautifulSoup((HERE/'manuscript.html').read_text(),'html.parser')
story=[];width=A4[0]-88
for node in soup.html.children:
 name=getattr(node,'name',None)
 if name in ('h1','h2','h3','p'):
  content=inline(node)
  if name=='h1':
   first,second=str(next(node.strings)).split(' RTK ',1)
   content=inline(NavigableString(first))+'<br/>'+inline(NavigableString('RTK '+second))+'<br/>'+inline(node.find('small'))
  story.append(Paragraph(content,styles[name]))
 elif name=='div':story.append(Paragraph(inline(node),styles['eq']))
 elif name=='table':
  rows=[[Paragraph(inline(c),styles['cell']) for c in tr.find_all(['td','th'],recursive=False)] for tr in node.find_all('tr')]
  table=Table(rows,colWidths=[width/len(rows[0])]*len(rows[0]),repeatRows=1,hAlign='LEFT')
  table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#edf2f6')),
   ('GRID',(0,0),(-1,-1),.4,colors.HexColor('#bac8d5')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
   ('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),
   ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
  story.append(KeepTogether([Paragraph(inline(node.find('caption')),styles['caption']),table,Spacer(1,10)]))
 elif name=='figure':
  story.append(KeepTogether([Image(str(HERE/'paired_deltas.png'),width=width,height=width*.4),
                            Paragraph(inline(node.find('figcaption')),styles['caption'])]))
 elif name=='ol':
  for i,li in enumerate(node.find_all('li',recursive=False),1):story.append(Paragraph(str(i)+'. '+inline(li),styles['p']))

def footer(canvas,doc):
 canvas.saveState();canvas.setFont('PaperKR',8);canvas.setFillColor(colors.HexColor('#536170'))
 canvas.drawString(44,27,'SASL Simulation · 익명 내부 심사본')
 canvas.drawRightString(A4[0]-44,27,str(doc.page));canvas.restoreState()

doc=SimpleDocTemplate(str(HERE/'manuscript.pdf'),pagesize=A4,leftMargin=44,rightMargin=44,
 topMargin=42,bottomMargin=44,title=soup.title.get_text(),author='Anonymous internal review')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print('Rendered manuscript.pdf from unchanged reviewed HTML')
