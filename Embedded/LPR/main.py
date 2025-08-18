from time import sleep
# from datetime import datetime
from module_lpr import LPR
from module_sonar import SONAR
# from http_module import HTTP
from module_db import DB


def main():
    lpr = LPR()
    sonar = SONAR()
    # http = HTTP()
    db = DB()

    capture_dist = 0.28
    scanning = False

    while True:
        # user_input = input(">> ").strip()
        sleep(0.2)

        ###################################### sonar
        dist = sonar.getDist()
        print(f"Distance: {dist:.5f} m")
        if(dist>capture_dist):
            scanning = True
            continue
        if(scanning==False):
            continue

        ###################################### lpr
        scanning = False
        sleep(1)
        number = lpr.getNumber()
        if number.startswith("[ERROR]") or number.startswith("[INFO]"):
            print("[INFO]: No Plate Detected.")
            sleep(1)
            continue

        ###################################### db
        db.send_car_number(number)

        ######################################
        print(f"[NUMBER: {number}]")

if __name__ == "__main__":
    main()

