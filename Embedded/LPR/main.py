from time import sleep
# from datetime import datetime
from module_lpr import LPR
from module_sonar import SONAR
# from http_module import HTTP
from module_db import DB

def main():
    lpr = LPR()
    # sonar = SONAR()
    # http = HTTP()
    db = DB()

    while True:
        user_input = input(">> ").strip()

        ###################################### sonar

        # dist = sonar.getDist()
        # print(f"Distance: {dist:.5f} m")
        # if(dist>0.1): 
        #     sleep(2)
        #     continue

        # if(user_input!='1'): continue

        ###################################### lpr
        number = "123가 4568"
        number = lpr.getNumber()
        if number.startswith("[ERROR]") or number.startswith("[INFO]"):
            print("[INFO]: No Plate Detected.")
            sleep(1)
            continue

        db.send_car_number(number)
        # print(f"[NUMBER: {number}]")

if __name__ == "__main__":
    main()

