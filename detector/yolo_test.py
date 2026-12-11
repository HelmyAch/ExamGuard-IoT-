import cv2
from ultralytics import YOLO

print("Chargement du modèle YOLO...")

model = YOLO("yolo11n.pt")

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("ERREUR : caméra introuvable")
    exit()

print("YOLO est lancé. Appuie sur q pour quitter.")

while True:
    success, frame = camera.read()

    if not success:
        print("Impossible de lire la caméra")
        break

    results = model.predict(
        source=frame,
        conf=0.40,
        verbose=False
    )

    annotated_frame = results[0].plot()

    cv2.imshow("SmartGuard - Test YOLO", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()