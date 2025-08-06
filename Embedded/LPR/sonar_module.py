from gpiozero import DistanceSensor
from time import sleep


class SONAR:
    def __init__(self):
        # load sonar sensor
        self.sensor = DistanceSensor(echo=24, trigger=23)

    def getDist(self):
        return self.sensor.distance
