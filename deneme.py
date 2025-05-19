from PyQt5 import QtWidgets, QtCore
from PyQt5.QtWidgets import QMainWindow, QApplication
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import QTimer,Qt
import sys
from panel import Ui_MainWindow
from mause_tracking import mause_tracking
import cv2

class MainWindow(QMainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        
        # Kamera başlatma
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("Kamera açılamadı!")
            return
        
        # Timer ile kameradan görüntü al
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)  # 30 ms'de bir güncelle
        
        # Label'a tıklama olayını bağla
        self.ui.label.mousePressEvent = self.label_clicked
    
    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            # OpenCV görüntüsünü Qt formatına çevir
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame.shape
            bytes_per_line = ch * w
            qt_image = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qt_image)
            
            # Label'a görüntüyü yerleştir
            self.ui.label.setPixmap(pixmap.scaled(
                self.ui.label.width(),
                self.ui.label.height(),
                Qt.KeepAspectRatio
            ))
    
    def label_clicked(self, event):
        # Tıklanan noktanın koordinatlarını al
        print(event.pos())
        # x = event.pos().x()
        # y = event.pos().y()
        # print(f"Tıklanan koordinat: ({x}, {y})")
    
    def closeEvent(self, event):
        # Pencere kapatıldığında kamerayı serbest bırak
        if self.cap.isOpened():
            self.cap.release()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())