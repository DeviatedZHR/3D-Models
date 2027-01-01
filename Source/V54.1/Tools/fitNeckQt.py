from pathlib import Path
import os,sys
os.environ['QT_QPA_PLATFORM']='offscreen'
os.environ['QTWEBENGINE_CHROMIUM_FLAGS']='--disable-gpu --disable-background-networking --disable-breakpad --no-first-run'
os.environ['QT_AUTO_SCREEN_SCALE_FACTOR']='0'
from PyQt5.QtCore import QUrl,QTimer
from PyQt5.QtWidgets import QApplication
from PyQt5.QtWebEngineWidgets import QWebEngineView,QWebEngineSettings
T=Path('Temp').resolve()
app=QApplication([])
v=QWebEngineView();v.settings().setAttribute(QWebEngineSettings.ShowScrollBars,False)
q=[('Final',1440,3580),('Small',620,1550)]
def run():
 if not q:app.quit();return
 n,w,h=q[0];v.resize(w,h);v.load(QUrl.fromLocalFile(str(T/f'fitNeck{n}.html')));v.show()
def snap():
 n,w,h=q.pop(0);v.grab().save(str(T/f'fitNeck{n}.png'),'PNG');print(n,v.page().contentsSize());QTimer.singleShot(100,run)
v.loadFinished.connect(lambda ok:QTimer.singleShot(700,snap))
QTimer.singleShot(9000,app.quit);run();app.exec_()

