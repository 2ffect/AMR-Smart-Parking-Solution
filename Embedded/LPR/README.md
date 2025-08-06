# LPR System

## How to use
1. Install virtual environment
``` shell
python -m venv venv-lpr
source venv/bin/activate
```
2. Install packages
``` shell
pip install -r requirements.txt
```

3. Open port to ec2 server
``` shell
ssh -L 3306:localhost:3306 -i I13A207T.pem ubuntu@i13a207.p.ssafy.io -N &
```
Or add above line to ~/.bashrc

4. Run program
``` shell
python3 main.py
```