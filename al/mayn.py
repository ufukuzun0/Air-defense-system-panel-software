from ultralytics import YOLO
import math
import time
from PyQt5.QtCore import QThread, pyqtSignal
import torch
import cv2



class yolo_hdftespit(QThread):
    frame_ready = pyqtSignal(object)  # Görüntü QLabel'de gösterilecek
    cisim_kordinati = pyqtSignal(list)  # Kordinatları gönderiyoruz

    def __init__(self,mod=None):
        super().__init__()
        #bu kod ile modumuzu tanımlayıp ona göre renk atayacağız        
        self.mod=mod
        self.model = YOLO(r"C:\Users\UfukU\Desktop\al\runs\detect\bir\weights\best.pt")  # tiny model, hızlı ve hafif
        self.threshold = 60
        self.running = True
        self.model.to("cuda")
        self.renk()
        
    #rengi tanımlama kısmı
    def renk(self):      
        if self.mod=="Hedeftespitcheck":
            self.colordost=(0,255,0)
            self.colordüsman=(0,255,0)
            self.dosttext="dost"
            self.düsmantext="dost"
        elif self.mod=="Dusmancheck":
            self.colordost=(0,0,255)
            self.colordüsman=(0,0,255)
            self.dosttext="dusman"
            self.düsmantext="dusman"
        elif self.mod=="Dostdusmancheck":
            self.colordost=(0,255,0)
            self.colordüsman=(0,0,255)
            self.dosttext="dost"
            self.düsmantext="dusman"
    def run(self):
        cap = cv2.VideoCapture(0)
        while self.running:
            start_time = time.time()  # FPS için zaman

            ret, frame = cap.read()
            if not ret:
                continue

            yolo_start = time.time()
            results = self.model(frame,device="cuda")[0]
            # results = self.model(frame)[0]
            yolo_end = time.time()

            yolo_time_ms = (yolo_end - yolo_start) * 1000  # YOLO süre (ms)

            h, w, ch = frame.shape
            font = w / 500


            #uzaklık hesabı için en küçük değeri başta tanımlıyoruz
            self.enkucuk=1000000000000000000000000 
            self.enkucukx=None
            self.enkucuky=None
            for result in results.boxes.data.tolist():
                x1, y1, x2, y2, score, class_id = result
                x1 = 0 if math.isnan(x1) else int(x1)
                y1 = 0 if math.isnan(y1) else int(y1)
                x2 = 0 if math.isnan(x2) else int(x2)
                y2 = 0 if math.isnan(y2) else int(y2)
                score = 0 if math.isnan(score) else int(score * 100)
                class_id = 0 if math.isnan(class_id) else int(class_id)

                if score >= self.threshold:


                    # sonraki kısım 
                    if class_id == 1:
                        color = self.colordüsman
                        name = self.düsmantext
                    elif class_id == 0:
                        color = self.colordost
                        name = self.dosttext
                    else:
                        color = (255, 255, 0)
                        name = "Bilinmeyen"

                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
                    cv2.putText(frame, f"{name} %{score}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, font, color, 3)
                    
                    #kordinat kaydetme kısmı
                    if name == "dusman":
                        # self.balon_kordinati=[]
                        balon_ortaw= int((x1 + x2) / 2)
                        balon_ortay= int((y1 + y2) / 2)
                        # self.balon_kordinati.append((balon_ortaw,balon_ortay))
                    # en yakın olanını hesaplama kısmı
                        self.uzaklik=((int(w/2)-balon_ortaw)**2+(int(h/2)-balon_ortay)**2)**0.5

                    #eğer en şuanki kordinatı alınan cisim en kucukten daha kucukse artık en kucuğumuz o
                    # o zaman biz o kordinatı göndericez ama bu kordinatı for döngüsünün dışında göndericez
                        if self.uzaklik<self.enkucuk:
                            self.enkucuk=self.uzaklik
                            self.enkucukx=balon_ortaw
                            self.enkucuky=balon_ortay
                        


            #sadece düşmanların konumunu alırız!
                # for döngüsü bitti ve artık mutlak en yakın cisim kordinatlarımız elimizde
            if self.enkucukx!=None and self.enkucuky!=None:
                    self.cisim_kordinati.emit([int(self.enkucukx),int(self.enkucuky)])


            # FPS hesapla
            end_time = time.time()
            fps = 1.0 / (end_time - start_time)

            # FPS ve YOLO süresini yaz
            cv2.putText(frame, f"FPS: {fps:.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
            cv2.putText(frame, f"YOLO: {yolo_time_ms:.1f} ms", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

            #bizim imlecimizi çizme kısmı
            self.genisort=int(w/2)
            self.yukseklort=int(h/2)
            # cv2.rectangle(frame, (self.genisort,self.yukseklort), (self.genisort+1,self.yukseklort+1), (0, 0, 255), 3)
            cv2.line(frame, (self.genisort-5,self.yukseklort), (self.genisort+5,self.yukseklort), (0, 0, 255), 4)
            cv2.line(frame, (self.genisort,self.yukseklort-5), (self.genisort,self.yukseklort+5), (0, 0, 255), 4)

            #bilgi gönderme kısmı
            self.frame_ready.emit(frame)

        cap.release()

    def stop(self):
        self.running = False
        self.quit()
        self.wait()
        cv2.destroyAllWindows()

