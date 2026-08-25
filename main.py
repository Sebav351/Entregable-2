from machine import Pin
import time
import sys
import select

PIN_BOTON_ROJO = 4
PIN_BOTON_AZUL = 5
PIN_LED_ROJO = 25
PIN_LED_VERDE = 26

boton_rojo = Pin(PIN_BOTON_ROJO, Pin.IN, Pin.PULL_UP)
boton_azul = Pin(PIN_BOTON_AZUL, Pin.IN, Pin.PULL_UP)
led_rojo = Pin(PIN_LED_ROJO, Pin.OUT)
led_verde = Pin(PIN_LED_VERDE, Pin.OUT)

led_rojo.value(0)
led_verde.value(0)

poll_serial = select.poll()
poll_serial.register(sys.stdin, select.POLLIN)


def encender(carro=False, moto=False):
    led_rojo.value(1 if carro else 0)
    led_verde.value(1 if moto else 0)


def revisar_comando_serial():
    if poll_serial.poll(0):
        linea = sys.stdin.readline().strip().upper()
        if linea == "CARRO":
            encender(carro=True)
        elif linea == "MOTO":
            encender(moto=True)
        elif linea == "LIMPIAR":
            encender()


while True:
    if boton_rojo.value() == 0:
        encender(carro=True)
        time.sleep_ms(200)
    elif boton_azul.value() == 0:
        encender(moto=True)
        time.sleep_ms(200)

    revisar_comando_serial()
    time.sleep_ms(50)
