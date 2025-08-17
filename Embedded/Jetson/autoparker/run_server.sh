#!/bin/bash

tmux new-session \; \
  split-window -h \; \
  split-window -v \; \
  select-pane -t 0 \; \
  split-window -v \; \
  send-keys -t 0 "ssh -i ~/I13A207T.pem ubuntu@i13a207.p.ssafy.io 'cd ~/flask-server2 && source venv/bin/activate && nohup python app.py > flask.log 2>&1 &' && echo '✅ Flask server started on EC2 (log: flask.log)'" C-m \; \
  send-keys -t 1 "ros2 launch robot_control ec2_bridge.launch.py server:=http://i13a207.p.ssafy.io:8000" C-m \; \
  send-keys -t 2 "while ! ros2 topic list | grep -q \"/grid\"; do echo Waiting for /grid...; sleep 1; done; ros2 topic echo /grid --qos-durability volatile --qos-reliability best_effort --qos-depth 1" C-m \; \
  send-keys -t 3 "while ! ros2 topic list | grep -q \"/state_check\"; do echo Waiting for /state_check...; sleep 1; done; ros2 topic echo /state_check --qos-durability volatile --qos-reliability best_effort --qos-depth 1" C-m

