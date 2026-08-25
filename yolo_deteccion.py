import time
import cv2
import serial
from ultralytics import YOLO

PUERTO_SERIAL = "COM5"
BAUDIOS = 115200
UMBRAL_CONFIANZA = 0.5

CLASES_INTERES = {
    "car": "CARRO",
    "motorcycle": "MOTO",
}


def main():
    modelo = YOLO("yolov8n.pt")
    esp32 = serial.Serial(PUERTO_SERIAL, BAUDIOS, timeout=1)
    time.sleep(2)

    camara = cv2.VideoCapture(0)
    ultimo_comando = None

    while True:
        ok, cuadro = camara.read()
        if not ok:
            break

        resultado = modelo(cuadro, verbose=False)[0]
        comando = "LIMPIAR"

        for caja in resultado.boxes:
            clase = modelo.names[int(caja.cls[0])]
            confianza = float(caja.conf[0])
            if clase in CLASES_INTERES and confianza >= UMBRAL_CONFIANZA:
                comando = CLASES_INTERES[clase]
                break

        if comando != ultimo_comando:
            esp32.write((comando + "\n").encode())
            ultimo_comando = comando

        cv2.imshow("Deteccion YOLO", resultado.plot())
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camara.release()
    cv2.destroyAllWindows()
    esp32.close()


if __name__ == "__main__":
    main()
