"""Set editable chart axes to log10 without changing cached source metrics."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys
from lxml import etree as E
p=Path(sys.argv[1]);n={'c':'http://schemas.openxmlformats.org/drawingml/2006/chart'}
with ZipFile(p) as z: members={x.filename:z.read(x.filename) for x in z.infolist()}
patched=0
for name,data in list(members.items()):
 if '/charts/chart' in name and name.endswith('.xml'):
  root=E.fromstring(data)
  for ax in root.findall('.//c:valAx',n):
   scaling=ax.find('c:scaling',n)
   for tag in ('logBase','min','max'):
    for old in scaling.findall('c:'+tag,n):scaling.remove(old)
   scaling.insert(0,E.Element('{'+n['c']+'}logBase',val='10'))
   for tag,val in [('max','1000'),('min','0.1')]:
    E.SubElement(scaling,'{'+n['c']+'}'+tag,val=val)
  for ax in root.findall('.//c:catAx',n):
   for old in ax.findall('c:crossesAt',n):ax.remove(old)
   crosses=ax.find('c:crosses',n)
   if crosses is None: crosses=E.SubElement(ax,'{'+n['c']+'}crosses')
   crosses.set('val','min')
  for smooth in root.findall('.//c:smooth',n):smooth.set('val','0')
  members[name]=E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
  patched+=1
assert patched==2,patched
with ZipFile(p,'w',ZIP_DEFLATED) as z:
 for name,data in members.items():z.writestr(name,data)
print('Applied native log10 axes to two editable charts; cached values unchanged.')
