import cv2
from PyQt5.QtCore import  Qt
from PyQt5.QtWidgets import QLabel
class mause_tracking:
    def __init__(self, label):
        self.label = label
        self.click_point =None
        self.label.setMouseTracking(True)
        self.label.mousePressEvent = self.mause
        self.kordinat=None
        
    def mause(self,event):
        if event.button() == Qt.LeftButton:
            # Sol fare tıklaması olduğunda koordinatları al
            self.click_point = event.pos()
            # Koordinatları label üzerinde göster
            #             # Koordinatları bir değişkene kaydet
            

            # Burada istediğiniz işlemleri yapabilirsiniz
            # Örneğin, koordinatları bir dosyaya yazabilir veya başka bir işlem yapabilirsiniz
            

        

