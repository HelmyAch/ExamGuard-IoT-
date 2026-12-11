import cv2

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("ERREUR : caméra introuvable")
    exit()

print("Caméra ouverte. Appuie sur q pour quitter.")

while True:
    success, frame = camera.read()

    if not success:
        print("Impossible de lire la caméra")
        break

    cv2.imshow("Test webcam", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()