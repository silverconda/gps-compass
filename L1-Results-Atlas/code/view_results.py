"""Optional desktop results viewer. Use --capture for offscreen widget screenshots."""
import sys,os,csv,json
from pathlib import Path
capture='--capture' in sys.argv
if capture:os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PyQt5 import QtCore,QtGui,QtWidgets as Q
R=Path(__file__).resolve().parents[1]
app=Q.QApplication(['GPS L1 results']);app.setStyle('Fusion');w=Q.QWidget();w.setWindowTitle('GPS L1 • results viewer');w.resize(1360,890)
layout=Q.QVBoxLayout(w);title=Q.QLabel('GPS L1 compass   /   Results viewer');title.setStyleSheet('background:#163b48;color:white;font:24px sans-serif;padding:12px;');layout.addWidget(title)
h=Q.QHBoxLayout();layout.addLayout(h);sidebar=Q.QWidget();sidebar.setFixedWidth(285);v=Q.QVBoxLayout(sidebar)
v.addWidget(Q.QLabel('FIGURE INDEX'));lst=Q.QListWidget();v.addWidget(lst);h.addWidget(sidebar)
doc=json.loads((R/'data/plates.json').read_text());rows=list(csv.DictReader(open(R/'data/paired-intervals.csv')))
num=Q.QLabel();num.setWordWrap(True);num.setStyleSheet('background:#e7f0ef;padding:10px;color:#174b56');v.addWidget(num)
img=Q.QLabel();img.setAlignment(QtCore.Qt.AlignCenter);img.setMinimumWidth(750);h.addWidget(img,1)
for i,p in enumerate(doc):lst.addItem(f'{i+1:02d}    {p[1]}')
def select(i):
    file,name,cap,group=doc[i];pix=QtGui.QPixmap(str(R/'figures'/file))
    img.setPixmap(pix.scaled(1000,740,QtCore.Qt.KeepAspectRatio,QtCore.Qt.SmoothTransformation))
    rr=next((r for r in rows if r['scene']==name and r['comparison']=='ground rejection'),None)
    num.setText((f"Paired ground rejection\n{rr['N']} skies  •  1 m baseline\nRMS {float(rr['before']):.4f}° → {float(rr['after']):.4f}°" if rr else group+'\n\n'+cap[:350]))
lst.currentRowChanged.connect(select);lst.setCurrentRow(0);w.show()
if capture:
    for i,key in [(6,'01-water-results'),(8,'02-canyon-results'),(18,'03-solved-field'),(22,'04-boundary-check')]:
        lst.setCurrentRow(i);app.processEvents()
        if not w.grab().save(str(R/'screenshots'/(key+'.png'))):raise RuntimeError('Screenshot save failed')
else:sys.exit(app.exec_())
