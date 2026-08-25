# Botones y LEDs en ESP32 (Wokwi/MicroPython) con integración YOLO

## 1. Esquema en Wokwi

Componentes: ESP32 DevKit, botón rojo, botón azul, LED rojo con resistencia, LED verde con resistencia.

| Componente | Pin ESP32 | Función |
|---|---|---|
| Botón rojo | D4 | Entrada, PULL_UP interno |
| Botón azul | D5 | Entrada, PULL_UP interno |
| LED rojo (con resistencia) | D25 | Salida digital |
| LED verde (con resistencia) | D26 | Salida digital |
| Segundas patas de botones/LEDs | GND | Retorno a tierra |

Lógica de `main.py`:

- Botón rojo presionado -> enciende LED rojo (representa "carro detectado").
- Botón azul presionado -> enciende LED verde (representa "moto detectada").
- El programa también escucha comandos por el puerto serial USB (`CARRO`, `MOTO`, `LIMPIAR`), que es el canal usado en la integración con YOLO del punto 3.

Para probarlo: crear un proyecto ESP32 + MicroPython en wokwi.com y reemplazar `main.py` y `diagram.json` por los de este repositorio.

## 2. Arquitectura YOLO

El flujo típico de este tipo de integración es:

1. Una cámara conectada a una PC captura video en tiempo real.
2. Un modelo YOLO procesa cada cuadro y obtiene la clase y la confianza de cada objeto detectado.
3. Cuando la clase detectada es de interés, la PC envía un comando por un canal de comunicación (serial USB) al microcontrolador.
4. El microcontrolador recibe el comando y actúa sobre el hardware conectado.

## 3. Integración YOLO + ESP32

Objetivo: al detectar el carro de juguete se enciende el LED rojo; al detectar la moto de juguete se enciende el LED verde.

Arquitectura:

```
Cámara (PC) -> YOLOv8 (yolo_deteccion.py) -> Puerto serial USB -> ESP32 (main.py) -> LED rojo/verde
```

Paso a paso:

1. El ESP32 corre `main.py`, que escucha línea por línea el puerto USB y enciende el LED correspondiente al recibir `CARRO` o `MOTO`, o apaga ambos con `LIMPIAR`.
2. `yolo_deteccion.py` corre en la PC usando `yolov8n.pt`, modelo preentrenado en COCO que ya incluye las clases `car` y `motorcycle`, por lo que no requiere reentrenamiento.
3. Por cada cuadro procesado se revisan las cajas detectadas; si la clase es `car` o `motorcycle` y su confianza supera 0.5, se genera el comando `CARRO` o `MOTO` respectivamente.
4. El comando solo se reenvía cuando cambia respecto al último enviado, para no saturar el puerto serial.
5. `pyserial` abre el mismo puerto que usa el ESP32, a 115200 baudios, y envía el comando seguido de salto de línea.

Puesta en marcha:

1. Cargar `main.py` en el ESP32 (Thonny, ampy o mpremote).
2. Conectar el ESP32 por USB a la PC.
3. Instalar dependencias: `pip install ultralytics opencv-python pyserial`.
4. Ajustar `PUERTO_SERIAL` en `yolo_deteccion.py` al puerto asignado.
5. Ejecutar `python yolo_deteccion.py` y mostrar los juguetes a la cámara.
