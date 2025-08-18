from gpiozero import DistanceSensor
from time import sleep

sensor = DistanceSensor(echo=24, trigger=23)

while True:
    d = sensor.distance
    print(f"Distance: {d:.5f} m")
    sleep(0.2)

