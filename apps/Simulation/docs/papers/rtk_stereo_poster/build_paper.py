#!/usr/bin/env python3
"""Build a one-page Korean paper from frozen ENU evaluation metrics.

Run with a Python environment containing python-docx. No simulator, solver,
sensor generator, or frozen result is modified. Figures and tables are native
Word objects, and the chart carries an embedded editable data workbook.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import statistics
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from docx.opc.part import Part, XmlPart
from docx.opc.packuri import PackURI
from docx.shared import Cm, Mm, Pt, RGBColor


HERE = Path(__file__).resolve().parent
SIMULATION = HERE.parents[2]
ANALYSIS = SIMULATION / 'recordings/stereo_v1_1/paper1_v1_2_001/analysis_versions/analysis_9cfd7c6cd10b'
OUTPUT = HERE / 'rtk_stereo_poster_ko.docx'
FONT = 'Noto Serif CJK KR'
SANS = 'Noto Sans CJK KR'
METHODS = ['M0_sensor_only', 'A_rtk_independent', 'B_rtk_joint',
           'C_no_drone_rtk_joint', 'ORACLE_true_camera_pose']
YAW = [(0, 0), (0, .5), (0, -.5), (.5, .5), (-.5, -.5), (.5, -.5), (-.5, .5)]


def extract():
    source = ANALYSIS / 'evaluation_metrics.csv'
    source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    expected_hash = next(line.split()[0] for line in (ANALYSIS / 'analysis_checksums.sha256').read_text().splitlines()
                         if line.split()[-1].lstrip('./') == 'evaluation_metrics.csv')
    assert source_hash == expected_hash, 'Frozen evaluation CSV checksum mismatch'
    groups = defaultdict(list)
    keys = set()
    with source.open(newline='', encoding='utf-8-sig') as stream:
        reader = csv.DictReader(stream)
        for row in reader:
            if row.get('data_scope') != 'all_data':
                continue
            # The CSV carries both the declared path and original run identity.
            if not row['calibration_run_id'].startswith('G0-P2-'):
                continue
            method = row.get('method')
            if method not in METHODS:
                continue
            variant = row.get('attitude_variant')
            if method in METHODS[1:4] and variant != 'RPY_IMU':
                continue
            yaw = row.get('yaw_case')
            if yaw not in [f'Y{i}' for i in range(7)]:
                continue
            key = (row['calibration_run_id'], row['evaluation_run_id'], row['trial_index'], yaw, method, variant)
            assert key not in keys, key
            keys.add(key)
            assert row['evaluation_status'] == 'EVALUATED', row
            assert float(row['valid_measurement_rate']) == 1.0
            groups[(yaw, method)].append(row)
    result = {}
    for i in range(7):
        yaw = f'Y{i}'
        result[yaw] = {}
        for method in METHODS:
            rows = groups[(yaw, method)]
            assert len(rows) == 500, (yaw, method, len(rows))
            result[yaw][method] = {
                'case_count': len(rows),
                'mean_case_rmse_m': statistics.fmean(float(x['position_3d_rmse_m']) for x in rows),
                'mean_case_p95_m': statistics.fmean(float(x['position_3d_p95_m']) for x in rows),
            }
    evidence = {
        'analysis_id': ANALYSIS.name,
        'source': str(source.relative_to(SIMULATION)),
        'source_sha256': source_hash,
        'scope': 'G0/P2/all_data; existing Y0..Y6; RPY_IMU for A/B/C; M0 and ORACLE controls',
        'count': len(keys), 'aggregation': 'arithmetic mean of per-case RMSE or P95, not pooled frames',
        'sampling_unit': 'five recorded calibration/evaluation run pairs, each with 100 offline sensor MC draws',
        'coordinate_contract': 'positions and errors world ENU metres; rays optical RDF; R_WC optical to ENU; yaw table degrees; calculations radians',
        'methods': result,
        'literature_checked_utc_date': '2026-11-04',
        'literature': [
            {'doi': '10.1155/2022/8573315', 'url': 'https://onlinelibrary.wiley.com/doi/10.1155/2022/8573315', 'scope': 'publisher metadata and full-text Sections 2 and 3'},
            {'doi': '10.1109/JSEN.2019.2893809', 'url': 'https://arxiv.org/abs/1901.07242', 'scope': 'author metadata and abstract; no numerical results reused'},
        ],
    }
    (HERE / 'evidence.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n')
    return result


def xlsx_data(labels, values):
    """Small formula-free embedded chart source, not an external dependency."""
    out = io.BytesIO()
    def esc(s):
        from xml.sax.saxutils import escape
        return escape(str(s))
    rows = ['<row r="1"><c r="A1" t="inlineStr"><is><t>방법</t></is></c><c r="B1" t="inlineStr"><is><t>사례별 3D RMSE 평균 m</t></is></c></row>']
    for i, (label, value) in enumerate(zip(labels, values), 2):
        rows.append(f'<row r="{i}"><c r="A{i}" t="inlineStr"><is><t>{esc(label)}</t></is></c><c r="B{i}"><v>{value:.15g}</v></c></row>')
    files = {
        '[Content_Types].xml': '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>',
        '_rels/.rels': '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        'xl/workbook.xml': '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Data" sheetId="1" r:id="rId1"/></sheets></workbook>',
        'xl/_rels/workbook.xml.rels': '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>',
        'xl/worksheets/sheet1.xml': '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>' + ''.join(rows) + '</sheetData></worksheet>',
    }
    with ZipFile(out, 'w', ZIP_DEFLATED) as z:
        for name, text in files.items(): z.writestr(name, text)
    return out.getvalue()


def native_chart(doc, results):
    labels = ['M0', 'A', 'B', 'C', '참 자세 진단']
    values = [results['Y1'][m]['mean_case_rmse_m'] for m in METHODS]
    cat_points = ''.join(f'<c:pt idx="{i}"><c:v>{x}</c:v></c:pt>' for i, x in enumerate(labels))
    val_points = ''.join(f'<c:pt idx="{i}"><c:v>{x:.15g}</c:v></c:pt>' for i, x in enumerate(values))
    colors = ['6B7280', '1D4E89', '447BA9', 'B26A1B', '467458']
    bars = ''.join(f'<c:dPt><c:idx val="{i}"/><c:spPr><a:solidFill><a:srgbClr val="{x}"/></a:solidFill><a:ln><a:noFill/></a:ln></c:spPr></c:dPt>' for i, x in enumerate(colors))
    txpr = '<c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="800"><a:solidFill><a:srgbClr val="333333"/></a:solidFill><a:latin typeface="Arial"/><a:ea typeface="Noto Sans CJK KR"/></a:defRPr></a:pPr><a:endParaRPr lang="ko-KR"/></a:p></c:txPr>'
    xml = f'''<c:chartSpace xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
    <c:lang val="ko-KR"/><c:chart><c:autoTitleDeleted val="1"/><c:plotArea><c:layout/>
    <c:barChart><c:barDir val="bar"/><c:grouping val="clustered"/><c:varyColors val="1"/>
    <c:ser><c:idx val="0"/><c:order val="0"/><c:tx><c:v>3D RMSE 평균 m</c:v></c:tx>{bars}<c:cat><c:strRef><c:f>Data!$A$2:$A$6</c:f><c:strCache><c:ptCount val="5"/>{cat_points}</c:strCache></c:strRef></c:cat><c:val><c:numRef><c:f>Data!$B$2:$B$6</c:f><c:numCache><c:formatCode>0.000</c:formatCode><c:ptCount val="5"/>{val_points}</c:numCache></c:numRef></c:val></c:ser>
    <c:dLbls><c:showLegendKey val="0"/><c:showVal val="0"/><c:showCatName val="0"/><c:showSerName val="0"/></c:dLbls><c:gapWidth val="70"/><c:axId val="10"/><c:axId val="20"/></c:barChart>
    <c:catAx><c:axId val="10"/><c:scaling><c:orientation val="maxMin"/></c:scaling><c:delete val="0"/><c:axPos val="l"/><c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/>{txpr}<c:crossAx val="20"/><c:crosses val="min"/><c:auto val="1"/><c:lblAlgn val="ctr"/><c:lblOffset val="100"/></c:catAx>
    <c:valAx><c:axId val="20"/><c:scaling><c:logBase val="10"/><c:orientation val="minMax"/><c:max val="1000"/><c:min val="0.1"/></c:scaling><c:delete val="0"/><c:axPos val="b"/><c:majorGridlines><c:spPr><a:ln w="6000"><a:solidFill><a:srgbClr val="DDDDDD"/></a:solidFill></a:ln></c:spPr></c:majorGridlines><c:numFmt formatCode="0.###" sourceLinked="0"/><c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/>{txpr}<c:crossAx val="10"/><c:crosses val="max"/><c:crossBetween val="between"/></c:valAx>
    </c:plotArea><c:plotVisOnly val="1"/><c:dispBlanksAs val="gap"/></c:chart><c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr><c:externalData r:id="rId1"><c:autoUpdate val="0"/></c:externalData></c:chartSpace>'''
    part = XmlPart(PackURI('/word/charts/chart1.xml'), 'application/vnd.openxmlformats-officedocument.drawingml.chart+xml', parse_xml(xml), doc.part.package)
    embedded = Part(PackURI('/word/embeddings/chart_data.xlsx'), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', xlsx_data(labels, values), doc.part.package)
    part.relate_to(embedded, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/package')
    rid = doc.part.relate_to(part, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/chart')
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    drawing = parse_xml(f'''<w:drawing xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{int(Mm(84))}" cy="{int(Mm(40))}"/><wp:docPr id="1" name="Y1 방법별 위치오차" descr="초기 yaw 좌 0도 우 0.5도 조건의 사례별 3D RMSE 평균. 로그 축 단위 m. M0 119.475 A 1.180 B 1.180 C 26.951 참 자세 진단 1.142."/><wp:cNvGraphicFramePr/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/chart"><c:chart r:id="{rid}"/></a:graphicData></a:graphic></wp:inline></w:drawing>''')
    p.add_run()._r.append(drawing)


def style_run(run, size=None, bold=None, family=None):
    run.font.name = family or FONT
    if size: run.font.size = Pt(size)
    if bold is not None: run.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0)
    f = run._element.get_or_add_rPr().rFonts
    f.set(qn('w:eastAsia'), family or FONT)


def para(doc, text, style=None, size=None):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.widow_control = True
    for line in text.split('\n'):
        if p.runs: p.add_run().add_break()
        style_run(p.add_run(line), size)
    return p


def heading(doc, text):
    p = para(doc, text, 'Heading 1')
    p.paragraph_format.keep_with_next = True
    return p


def table(doc, results):
    cap = para(doc, '표 1  초기 yaw 조건별 3D RMSE 사례평균', 'Caption')
    cap.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=4)
    t.autofit = False
    widths = [28, 19, 18.5, 18.5]
    for c, w in zip(t.columns, widths): c.width = Mm(w)
    for c, label in zip(t.rows[0].cells, ['좌 우 yaw (°)', 'M0 (m)', 'A (m)', 'B (m)']): c.text = label
    for i in range(7):
        row = t.add_row()
        left, right = YAW[i]
        vals = [f'{left:+g}, {right:+g}'.replace('+0,', '0,').replace(', +0', ', 0')]
        vals += [f'{results[f"Y{i}"][m]["mean_case_rmse_m"]:.3f}' for m in METHODS[:3]]
        for c, v in zip(row.cells, vals): c.text = v
    for idx, row in enumerate(t.rows):
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement('w:cantSplit'))
        if idx == 0: trpr.append(OxmlElement('w:tblHeader'))
        for c, w in zip(row.cells, widths):
            c.width = Mm(w)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            pr = c._tc.get_or_add_tcPr()
            shade = OxmlElement('w:shd'); shade.set(qn('w:fill'), 'E9EDF2' if idx == 0 else 'FFFFFF');pr.append(shade)
            margin = OxmlElement('w:tcMar')
            for edge in ('top', 'bottom', 'left', 'right'):
                e = OxmlElement('w:' + edge); e.set(qn('w:w'), '48');e.set(qn('w:type'), 'dxa');margin.append(e)
            pr.append(margin)
            for p in c.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                for r in p.runs: style_run(r, 8.3, idx == 0, SANS)
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement('w:' + edge); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4');e.set(qn('w:color'), 'D9D9D9');borders.append(e)
    t._tbl.tblPr.append(borders)
    para(doc, '각 값은 기록 실행쌍 5개 × 센서 MC100의 500개 사례 평균이다. A와 B는 RPY_IMU 조건이다.', 'Caption')


def build():
    results = extract()
    d = Document()
    s = d.sections[0]
    s.page_width = Mm(210);s.page_height = Mm(297)
    s.top_margin = Mm(17);s.bottom_margin = Mm(17)
    s.left_margin = Mm(17);s.right_margin = Mm(17)
    s.header_distance = Mm(6);s.footer_distance = Mm(6)
    normal = d.styles['Normal']
    normal.font.name = FONT;normal.font.size = Pt(9.3)
    normal._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), FONT)
    normal.paragraph_format.line_spacing = 1.12
    normal.paragraph_format.space_after = Pt(3)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for name in ('Title', 'Subtitle', 'Heading 1', 'Caption'):
        st = d.styles[name];st.font.name = SANS;st.font.color.rgb = RGBColor(0, 0, 0)
        st._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), SANS)
        for border in st._element.xpath('./w:pPr/w:pBdr'):
            border.getparent().remove(border)
        fonts = st._element.get_or_add_rPr().rFonts
        for attr in list(fonts.attrib):
            if 'theme' in attr.lower(): del fonts.attrib[attr]
    d.styles['Title'].font.size = Pt(15)
    d.styles['Title'].font.bold = True
    d.styles['Title'].paragraph_format.space_after = Pt(5)
    d.styles['Heading 1'].font.size = Pt(10)
    d.styles['Heading 1'].font.bold = True
    d.styles['Heading 1'].paragraph_format.space_before = Pt(6)
    d.styles['Heading 1'].paragraph_format.space_after = Pt(3)
    d.styles['Caption'].font.size = Pt(8)
    d.styles['Caption'].font.italic = False
    d.styles['Caption'].font.bold = False
    d.styles['Caption'].paragraph_format.space_after = Pt(3)
    d.styles['Caption'].paragraph_format.line_spacing = 1.05
    p = para(d, '장거리 지상 스테레오의 RTK 보조 자세 보정과\n잔여 위치오차 분석', 'Title')
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = para(d, '요약  장거리 지상 스테레오의 저장 기록에서 초기 yaw 오차에 따른 RTK 보조 보정의 효과를 분석하였다. 선택 경로의 7개 초기 조건에서 무보정 3D RMSE 사례평균은 1.29–311.13 m였으며, 카메라별 보정과 공동 보정은 모두 약 1.18 m였다. 실제 카메라 위치·자세를 적용한 진단에서도 1.14 m가 남아, 자세 보정 이외의 잔여오차를 분석할 필요가 있다.', size=8.8)
    p.paragraph_format.space_after = Pt(3)
    para(d, '주제어  장거리 스테레오  RTK  자세 보정  초기 yaw 오차  시뮬레이션', size=8.2)
    s = d.add_section(WD_SECTION_START.CONTINUOUS)
    cols = s._sectPr.find(qn('w:cols'));cols.set(qn('w:num'), '2');cols.set(qn('w:space'), '454')
    heading(d, '1 서론')
    para(d, '장거리 스테레오에서는 작은 방향오차가 위치오차로 증폭될 수 있다. RTK 탑재 UAV를 이용한 보정[1]과 정보량에 따른 자료 선택[2]이 연구되었다. 본 연구는 초기 yaw 조건을 바꾼 동일 기록에서 RTK 보조 보정의 효과와 잔여오차를 정량화하는 사례 분석이다.')
    heading(d, '2 실험 구성과 방법')
    para(d, 'Gazebo와 PX4 기반 39개 슬롯 캠페인 중 G0의 사전 선정 경로 P2를 분석하였다. 기선은 25 m, 영상은 1280 × 720 px, 초점거리는 8241.65 px, 광축 고각은 20°이다. P2는 북방향 400→300 m 구간의 동방향 진폭 6 m 활모양 경로이며, 별도 V0는 북방향 600→400 m에서 평가한다. P2는 V0 위치오차를 보기 전 공분산 점수로 선정하였다.')
    para(d, '카메라 광학 중심을 측정값에 고정하고, A는 카메라별 자세를 추정하며 B는 표적의 잠재 위치와 드론 RTK 관측을 공유해 양쪽 자세를 공동 추정한다. C는 드론 RTK 없이 영상쌍을 사용한다. A/B/C는 카메라 IMU의 유한한 roll/pitch 사전정보를 사용하는 RPY_IMU 조건이다. M0는 피팅 없이 측정 위치·IMU와 초기 yaw를 사용한다.')
    para(d, '카메라·드론 RTK의 ENU 표준편차는 (0.02, 0.02, 0.04) m, 카메라 IMU roll/pitch는 0.02°인 합성 모델이다. 입력은 YOLO bbox 중심이며, GT는 센서 생성과 평가에만 사용한다. 위치·오차는 world ENU [east, north, up] m, 광선은 optical RDF [right, down, forward]이고 R_WC는 RDF를 ENU로 변환한다. 초기 yaw만 표 1과 같이 바꾸고 기록 실행쌍 5개마다 센서 MC100을 적용하였다. 보정 자세는 V0에서 재추정하지 않는다.')
    table(d, results)
    p = d.add_paragraph()
    p.paragraph_format.space_before = Pt(0);p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(1)
    r = p.add_run();r.font.size = Pt(1);r.add_break(WD_BREAK.COLUMN)
    heading(d, '3 결과와 고찰')
    para(d, 'M0의 RMSE 사례평균은 1.289–311.130 m로 변했다. 좌우에 같은 부호의 0.5°를 준 조건은 약 4.6 m, 반대 부호 조건은 142.9–311.1 m였다. A와 B는 7개 초기 조건 모두 약 1.180 m였다. 두 방법의 사례평균 차이는 약 0.25 mm로 작았다.')
    native_chart(d, results)
    para(d, '그림 1  좌 0° 우 +0.5° 초기 yaw 조건의 방법별 RMSE 사례평균. 가로축은 로그 척도(m)이다. 참 자세는 평가 전용 진단이다.', 'Caption')
    para(d, '그림 1의 C는 26.951 m였다. 같은 영상에 실제 카메라 위치·자세를 적용해도 1.142 m가 남았다. 검출 중심과 물리적 기준점의 차이, 시간 대응, 삼각측량 등의 기여도는 분리하지 않았다. 이 진단값은 이론적 오차 하한을 뜻하지 않는다.')
    para(d, '결과는 한 경로·설정의 조건부 관찰이다. yaw 조건은 추정 초기값 변경이며 실제 카메라 배치를 바꾼 7회 실험이 아니다. MC100은 독립 비행 100회를 뜻하지 않는다. 사후 추종 오차 P95는 캠페인 39개 실행 모두 1 m를 초과하여 명령 경로의 재현성에 한계가 있다. 실장비 검증과 수치형 정확도 합격 판정은 수행하지 않았다.')
    heading(d, '4 결론')
    para(d, '선정 경로의 초기 yaw 7조건에서 A/B는 약 1.18 m의 RMSE를 보였으며 무보정 상태의 큰 초기오차를 줄였다. 후속 연구에서는 관측 기준점과 시각 대응의 오차를 분리하고, 보지 않은 기록과 실장비에서 재현성을 검증할 필요가 있다.')
    heading(d, '참고문헌')
    para(d, '[1] Y. Zhang et al., “Camera Calibration for Long-Distance Photogrammetry Using Unmanned Aerial Vehicles,” Journal of Sensors, 2022, Art. 8573315. doi:10.1155/2022/8573315.', size=7.7)
    para(d, '[2] T. Schneider et al., “Observability-aware Self-Calibration of Visual and Inertial Sensors for Ego-Motion Estimation,” IEEE Sensors Journal, 19(10), 3846–3860, 2019. doi:10.1109/JSEN.2019.2893809.', size=7.7)
    for p in d.paragraphs[-2:]:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(2)
    d.core_properties.title = '장거리 지상 스테레오의 RTK 보조 자세 보정과 잔여 위치오차 분석'
    d.core_properties.subject = '한국어 1쪽 단문 논문 초안'
    d.core_properties.author = ''
    d.core_properties.keywords = 'RTK, stereo, attitude calibration, simulation'
    d.save(OUTPUT)
    # Keep a machine-readable paragraph preimage for evidence-backed review.
    content = '\n\n'.join(p.text for p in d.paragraphs if p.text)
    (HERE / 'paper_text.txt').write_text(content + '\n', encoding='utf-8')
    with ZipFile(OUTPUT) as z:
        assert 'word/charts/chart1.xml' in z.namelist()
        assert 'word/embeddings/chart_data.xlsx' in z.namelist()
        chart = ET.fromstring(z.read('word/charts/chart1.xml'))
        cns = {'c': 'http://schemas.openxmlformats.org/drawingml/2006/chart'}
        points = chart.findall('.//c:numCache/c:pt/c:v', cns)
        assert len(points) == 5
        for point, method in zip(points, METHODS):
            assert abs(float(point.text) - results['Y1'][method]['mean_case_rmse_m']) < 1e-10
    print(json.dumps({'output': str(OUTPUT), 'matched_rows': 17500, 'native_charts': 1, 'editable_tables': 1, 'chars': len(content)}, ensure_ascii=False))


if __name__ == '__main__':
    build()
