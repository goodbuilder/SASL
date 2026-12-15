"""Render the instruction's packaged text content; never import simulation code."""
import argparse
import json
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replace', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    output = root/'01_작업지시서_v2_2.pdf'
    if output.exists() and not args.replace:
        raise FileExistsError(output)
    payload = json.loads((root/'09_document_source.json').read_text())
    pdfmetrics.registerFont(TTFont('InstructionKR',str(root/'resources/NanumGothic-Regular.ttf')))
    pdfmetrics.registerFontFamily('InstructionKR', normal='InstructionKR',bold='InstructionKR')
    styles = {
        'title':ParagraphStyle('title',fontName='InstructionKR',fontSize=18,leading=25,spaceAfter=15,wordWrap='CJK'),
        'p':ParagraphStyle('body',fontName='InstructionKR',fontSize=9.5,leading=14.5,spaceAfter=9,wordWrap='CJK'),
        'h':ParagraphStyle('heading',fontName='InstructionKR',fontSize=11.5,leading=17,spaceBefore=8,spaceAfter=6,keepWithNext=True,wordWrap='CJK'),
        'code':ParagraphStyle('code',fontName='Courier',fontSize=8,leading=12,spaceAfter=10,wordWrap='CJK',backColor=colors.HexColor('#f1f4f6'),borderPadding=7),
        'cell':ParagraphStyle('cell',fontName='InstructionKR',fontSize=9,leading=13,wordWrap='CJK'),
    }
    def text(value):
        value=value.replace('\u2212','-').replace('\u2013','-').replace('\u2014','-')
        return escape(value).replace('\n','<br/>')
    story=[]
    for page_index,(title,blocks) in enumerate(payload['pages'],1):
        if page_index>1:story.append(PageBreak())
        story.append(Paragraph(text(f'{page_index}. {title}'),styles['title']))
        for kind,body in blocks:
            if kind!='table':
                story.append(Paragraph(text(body),styles[kind]))
                continue
            data=[[Paragraph(text(v),styles['cell']) for v in row] for row in body]
            widths=([180,335] if ('파라미터' in title or '실행 증거' in title) else [115,400]) if len(body[0])==2 else [90,210,215]
            table=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
            table.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5ecf1')),
                ('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#637b8d')),
                ('LINEBELOW',(0,-1),(-1,-1),.4,colors.HexColor('#a9b7c2')),
                ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),
                ('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),
                ('BOTTOMPADDING',(0,0),(-1,-1),6),
            ]))
            story.extend([table,Spacer(1,10)])
    def footer(canvas,doc):
        canvas.saveState();canvas.setFont('InstructionKR',8);canvas.setFillColor(colors.HexColor('#52616c'))
        canvas.drawString(40,23,'작업지시서 v2.2 / 원시자료 수집 / 실제 수집 상태 미검증')
        canvas.drawRightString(A4[0]-40,23,str(doc.page));canvas.restoreState()
    doc=SimpleDocTemplate(str(output),pagesize=A4,leftMargin=40,rightMargin=40,topMargin=37,bottomMargin=40,
                          title='작업지시서 v2.2 신규 원시자료 39회 수집',author='SASL Simulation')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    print(output)


if __name__=='__main__':main()
