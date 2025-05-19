#thread kullandığımzı
from PyQt5 import QtWidgets, QtGui
from PyQt5.QtWidgets import QMainWindow, QApplication
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import QTimer
import sys
import cv2
from panel import Ui_MainWindow
sys.path.append((r"C:\Users\UfukU\Desktop\projeninsonhali\yenipanel\al"))
from mayn import yolo_hdftespit
import os
from mause_tracking import mause_tracking
    
# Thread sınıfını içe aktar

class MyWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.mm_in_grup.setEnabled(False)

        self.yolo_thread = None  # Thread nesnesi
        

        #Mmod butonu ayarı
        self.mmod_acikmi = False
        self.ui.mmod_buton.clicked.connect(self.mmod_acikmi_f)
        #Uygula Butonu Ayarı
        self.ui.ManuelUygulabutonu.clicked.connect(self.ManuelUygula)

        #yarı manuel mod buton ayar
        self.Ymmod_acikmi= False
        self.ui.Ymmod_buton_2.clicked.connect(self.Ymmod_buton_2)

        #otonom mod buton ayar
        self.otonom_acikmi = False
        self.ui.Omod_buton_3.clicked.connect(self.otonom_mod)

        self.kordinat_gonderme = False  # Kordinat gönderme durumu
        self.normalkameratimer()
        # normal kamera modu timer başlatan

        #Yarı manuel mod için kordinat bilgilerini tutan değişkenler
        self.xkor = None
        self.ykor = None
    def normalkameratimer(self):
        self.cap=cv2.VideoCapture(0)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.normalkamera)
        self.timer.start(30)  # 30 ms aralıklarla güncelle
    def kamera_kapat(self):
        if self.cap.isOpened():
            self.cap.release()
        if self.timer.isActive():
            self.timer.stop()
        self.ui.label.clear()
    def normalkamera(self):
         ret,frame= self.cap.read()
         if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame.shape
            bytes_per_line = ch * w
            qimg = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
            self.ui.label.setPixmap(QPixmap.fromImage(qimg))
    def guncelle_label(self, frame):
        """Thread'den gelen frame'i GUI'de gösterir."""
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = frame.shape
        bytes_per_line = ch * w
        qimg = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        self.ui.label.setPixmap(QPixmap.fromImage(qimg))
        # Eğer yarı manuel mod açıksa ve kordinat bilgileri varsa, kordinatları gönder
        if self.Ymmod_acikmi:
            if self.xkor!=None and self.ykor!=None:
                self.kordinat_gonder([self.xkor,self.ykor])
        
        
    def radio_bttn_check(self,mod):
        # Daha önce çalışan thread varsa durdur
                    if self.yolo_thread:
                        self.yolo_thread.stop()
                        self.yolo_thread.wait()  # Thread'in tamamen bitmesini bekle
                        self.yolo_thread = None

                    # Yeni thread oluştur
                    self.yolo_thread = yolo_hdftespit(mod)
                    self.yolo_thread.frame_ready.connect(self.guncelle_label) 
                    #eğer hedef tespit modu seçilmişse yani artık true ise kordinatları gönder
                    if self.kordinat_gonderme:
                        self.yolo_thread.cisim_kordinati.connect(self.kordinat_gonder)                   
                    self.yolo_thread.start()
    def ManuelUygula(self):
        for i in self.ui.mm_in_grup.findChildren(QtWidgets.QRadioButton):
            if i.isChecked():
                name = i.objectName()
                
                if name == "modsuz":

                #daha önce çalışan thread varsa durdur
                    if self.yolo_thread:
                        self.yolo_thread.stop()
                        self.yolo_thread.wait()  # Thread'in tamamen bitmesini bekle
                        self.yolo_thread = None
                    #modsuz kamera açılır
                    self.kamera_kapat()
                    self.normalkameratimer()
                    

                if name == "Hedeftespitcheck":
                     self.kamera_kapat()
                     self.radio_bttn_check("Hedeftespitcheck")
                
                    

                elif name == "Dusmancheck":
                    self.kamera_kapat()
                    self.radio_bttn_check("Dusmancheck")
                elif name == "Dostdusmancheck":
                    self.kamera_kapat()
                    self.radio_bttn_check("Dostdusmancheck")        
    
    #veri geldiğimnde bu fonksiyon çalıştırılacak    
    def kordinat_gonder(self, liste):
       with open ("kordinat.txt", "w") as f:
            f.write(str(liste))
            
    
    def mmod_acikmi_f(self):
        if not self.mmod_acikmi:
            if self.Ymmod_acikmi==True:
                self.Ymmod_acikmi=False
                self.ui.Ymmod_buton_2.setText("AÇ")
                self.ui.Ymmod_buton_2.setChecked(False)
            elif self.otonom_acikmi:
                self.otonom_kapat()
                pass
                
            self.ui.mmod_buton.setText("KAPAT")
            self.mmod_acikmi = True
            self.ui.mm_in_grup.setEnabled(True)
            self.ManuelUygula()

        #eğer manuel mod kapanırsa!
        else:
            self.mmod_acikmi = False
            self.ui.mmod_buton.setText("AÇ")
            for i in self.ui.mm_in_grup.findChildren(QtWidgets.QCheckBox):
                i.setChecked(False)
            self.ui.mm_in_grup.setEnabled(False)
            #eğer manuel mod kapanırsa normal kamera moduna geçme işlemi yapar
            if self.yolo_thread:
                self.yolo_thread.stop()
                self.yolo_thread.wait()  # Thread'in tamamen bitmesini bekle
                self.yolo_thread = None
                self.ui.label.clear()                
                self.kamera_kapat()
                self.normalkameratimer()
    #manuel modu elle kapatmak için fonksiyonum
    def mmod_kapat(self):
            self.mmod_acikmi = False
            self.ui.mmod_buton.setText("AÇ")
            for i in self.ui.mm_in_grup.findChildren(QtWidgets.QCheckBox):
                i.setChecked(False)
            self.ui.mm_in_grup.setEnabled(False)
            #eğer manuel mod kapanırsa normal kamera moduna geçme işlemi yapar
            if self.yolo_thread:
                self.yolo_thread.stop()
                self.yolo_thread.wait()  # Thread'in tamamen bitmesini bekle
                self.yolo_thread = None
                self.ui.label.clear()                
                self.kamera_kapat()
                self.normalkameratimer()
    def Ymod_kapat(self):
        self.Ymmod_acikmi=False
        self.ui.Ymmod_buton_2.setText("AÇ")
            #mouse ile tıkladığımız yerin kordinatını almayı kapatıyoruz
        self.ui.label.mousePressEvent = None
            #eğer yarı manuel mod kapanırsa normal kamera moduna geçme işlemi yapar
        if self.yolo_thread:
                self.yolo_thread.stop()
                self.yolo_thread.wait()  # Thread'in tamamen bitmesini bekle
                self.yolo_thread = None
                self.ui.label.clear()                
                self.kamera_kapat()
                self.normalkameratimer()
    def otonom_kapat(self):
        self.otonom_acikmi=False
        self.kordinat_gonderme=False
        self.ui.Omod_buton_3.setText("AÇ")
            #eğer otonom mod kapanırsa normal kamera moduna geçme işlemi yapar
        if self.yolo_thread:
                self.yolo_thread.stop()
                self.yolo_thread.wait()  # Thread'in tamamen bitmesini bekle
                self.yolo_thread = None
                self.ui.label.clear()                
                self.kamera_kapat()
                self.normalkameratimer()
    def click_event(self,event):
        self.xkor = event.pos().x()
        self.ykor = event.pos().y()


    #Yarı manuel mod butonu için 
    def Ymmod_buton_2(self):
        if self.Ymmod_acikmi==False:
            self.Ymmod_acikmi=True
            self.ui.Ymmod_buton_2.setText("KAPAT")
            #eğer yymod açılırsa manuel modu kapatırız
            if self.mmod_acikmi:
                self.mmod_kapat()
            elif self.otonom_acikmi:
                self.otonom_kapat()
            
            #mouse ile tıkladığımız yerin kordinatını almaya başlıyoruz
            self.ui.label.mousePressEvent = self.click_event


            #yoloyu çalıştır
            self.kamera_kapat()
            self.radio_bttn_check("Dostdusmancheck")    
            #kordinat gönder 
            
            
        else:
            self.Ymmod_acikmi=False
            self.ui.Ymmod_buton_2.setText("AÇ")
            #mouse ile tıkladığımız yerin kordinatını almayı kapatıyoruz
            self.ui.label.mousePressEvent = None
            #eğer yarı manuel mod kapanırsa normal kamera moduna geçme işlemi yapar
            if self.yolo_thread:
                self.yolo_thread.stop()
                self.yolo_thread.wait()  # Thread'in tamamen bitmesini bekle
                self.yolo_thread = None
                self.ui.label.clear()                
                self.kamera_kapat()
                self.normalkameratimer()
    def otonom_mod(self):
        if self.otonom_acikmi==False:
            self.otonom_acikmi=True
            self.ui.Omod_buton_3.setText("KAPAT")
            #eğer otonom mod açılırsa manuel modu veya yarı manuel modu kapatırız
            if self.mmod_acikmi:
                self.mmod_kapat()
            elif self.Ymmod_acikmi:
                self.Ymod_kapat()
            
            #hedef takip modunu açıyoruz yani artık kordinatları kaydetmeye başlıyoruz
            self.kordinat_gonderme=True            
            #yoloyu çalıştır
            self.kamera_kapat()
            self.radio_bttn_check("Dostdusmancheck")
        else:
            self.otonom_acikmi=False
            self.kordinat_gonderme=False
            self.ui.Omod_buton_3.setText("AÇ")
            #eğer otonom mod kapanırsa normal kamera moduna geçme işlemi yapar
            if self.yolo_thread:
                self.yolo_thread.stop()
                self.yolo_thread.wait()  # Thread'in tamamen bitmesini bekle
                self.yolo_thread = None
                self.ui.label.clear()                
                self.kamera_kapat()
                self.normalkameratimer()

        



def win():
    app = QApplication(sys.argv)
    win = MyWindow()
    win.show()
    sys.exit(app.exec_())

win()
