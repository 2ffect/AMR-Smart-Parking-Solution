import json
import math
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app

from models import Car, ParkingSpot, CarLog, db

from algo.planner import (
    build_entry_steps_hardcoded,
    build_exit_steps_hardcoded,
    build_move_steps_hardcoded,
)
from algo.manual_plans import MANUAL_ENTRY_PLANS, MANUAL_EXIT_PLANS, MANUAL_MOVE_PATHS

socketio = None
ACTIVE_CARRIES = {}  # { car_number: {...} }
NEXT_CHAIN = None    # 체인 다음 단계 예약

parking_bp = Blueprint("parking", __name__, url_prefix="/parking")
robot_bp = Blueprint("robot", __name__, url_prefix="/robot")


# 유틸
def _get_spot_xy(code: str):
    s = ParkingSpot.query.filter_by(spot_code=code).first()
    if not s or s.x is None or s.y is None:
        return None
    return int(s.x), int(s.y)


def codes_to_coords(codes):
    coords = []
    for code in codes:
        s = ParkingSpot.query.filter_by(spot_code=code).first()
        if s and s.x is not None and s.y is not None:
            coords.append({"x": int(s.x), "y": int(s.y), "spot_code": s.spot_code})
    return coords


def _serialize_recent_logs(limit=10):
    logs = (
        db.session.query(CarLog, ParkingSpot.spot_code)
        .join(ParkingSpot, CarLog.spot_id == ParkingSpot.id)
        .order_by(CarLog.created_at.desc())
        .limit(limit)
        .all()
    )
    result = []
    for log, spot_code in logs:
        label = {
            "entry": "입차",
            "exit": "출차",
            "move": f"이동 ({log.message})",
        }.get(log.action_type, "기타")
        emoji = {"entry": "🟢", "exit": "🔴", "move": "🔵"}.get(log.action_type, "⚪")
        result.append(
            {
                "action_type": log.action_type,
                "type": log.action_type,
                "car_number": log.car_number,
                "time": log.created_at.strftime("%H:%M") if log.created_at else "",
                "spot": spot_code,
                "label": f"{emoji} {label}",
            }
        )
    return result


def _broadcast_full_state():
    cars = Car.query.join(ParkingSpot, Car.current_spot_id == ParkingSpot.id).all()
    car_data = [
        {
            "car_number": car.car_number,
            "spot": car.current_spot.spot_code,
            "status": "입차",
            "entry_time": car.created_at.strftime("%H:%M") if car.created_at else "",
            "entry_date": car.created_at.strftime("%Y-%m-%d") if car.created_at else "",
        }
        for car in cars
    ]

    spots = ParkingSpot.query.all()
    spot_data = []
    for spot in spots:
        car = Car.query.filter_by(current_spot_id=spot.id).first()
        spot_data.append(
            {
                "id": spot.id,
                "spot_code": spot.spot_code,
                "occupied": spot.is_occupied,
                "robot": bool(spot.robot),
                "car": {
                    "car_number": car.car_number,
                    "entry_time": car.created_at.strftime("%H:%M") if car and car.created_at else "",
                    "entry_date": car.created_at.strftime("%Y-%m-%d") if car and car.created_at else "",
                } if car else None,
            }
        )

    logs_data = _serialize_recent_logs(10)
    if socketio:
        socketio.emit("update_cars", {"cars": car_data})
        socketio.emit("update_spots", {"spots": spot_data})
        socketio.emit("update_logs", logs_data)


def register_socket_handlers(io):
    global socketio
    socketio = io

    @socketio.on("connect")
    def handle_connect():
        _broadcast_full_state()
        r = ParkingSpot.query.filter_by(robot=True).first()
        if r:
            socketio.emit("robot_position", {"x": r.x, "y": r.y, "spot_code": r.spot_code}, namespace="/")

    @socketio.on("request_update")
    def handle_request_update():
        _broadcast_full_state()


# 조회 API
@parking_bp.route("/api/cars", methods=["GET"])
def get_cars():
    cars = Car.query.join(ParkingSpot, Car.current_spot_id == ParkingSpot.id).all()
    result = []
    for car in cars:
        result.append(
            {
                "car_number": car.car_number,
                "created_at": car.created_at.strftime("%Y-%m-%d %H:%M:%S") if car.created_at else None,
                "spot_code": car.current_spot.spot_code,
                "spot_id": car.current_spot.id,
                "status": "입차",
                "entry_time": car.created_at.strftime("%H:%M") if car.created_at else "",
                "entry_date": car.created_at.strftime("%Y-%m-%d") if car.created_at else "",
            }
        )
    return current_app.response_class(response=json.dumps(result, ensure_ascii=False), mimetype="application/json")


@parking_bp.route("/api/spots", methods=["GET"])
def get_spots():
    spots = ParkingSpot.query.all()
    result = []
    for spot in spots:
        car = Car.query.filter_by(current_spot_id=spot.id).first()
        result.append(
            {
                "id": spot.id,
                "spot_code": spot.spot_code,
                "occupied": spot.is_occupied,
                "robot": bool(spot.robot),
                "car": {
                    "car_number": car.car_number,
                    "entry_time": car.created_at.strftime("%H:%M") if car and car.created_at else "",
                    "entry_date": car.created_at.strftime("%Y-%m-%d") if car and car.created_at else "",
                } if car else None,
            }
        )
    return jsonify(result)


@parking_bp.route("/api/logs", methods=["GET"])
def get_logs():
    return jsonify(_serialize_recent_logs(10))


# 입차
@parking_bp.route("/detect", methods=["POST"])
def detect_car():
    data = request.json or {}
    car_number = data.get("car_number")
    plan_key = data.get("plan_key")

    if not car_number:
        return jsonify({"error": "차량 번호가 없습니다"}), 400
    if not plan_key or plan_key not in MANUAL_ENTRY_PLANS:
        return jsonify({"error": "유효한 plan_key가 필요합니다"}), 400

    existing_car = Car.query.get(car_number)
    if existing_car:
        if car_number in ACTIVE_CARRIES and ACTIVE_CARRIES[car_number].get("mode") == "exit":
            return jsonify({"error": "해당 차량은 출차 진행 중입니다."}), 409

        if existing_car.current_spot_id is None:
            try:
                db.session.delete(existing_car)
                db.session.commit()
                current_app.logger.warning(f"[detect] stale car cleaned: {car_number}")
            except Exception:
                db.session.rollback()
                current_app.logger.exception(f"[detect] failed to clean stale car: {car_number}")
        else:
            if socketio:
                socketio.emit("new_car_detected", {
                    "car_number": existing_car.car_number,
                    "entry_time": existing_car.created_at.strftime("%H:%M") if existing_car.created_at else "",
                    "entry_date": existing_car.created_at.strftime("%Y-%m-%d") if existing_car.created_at else "",
                    "spot": existing_car.current_spot.spot_code if existing_car.current_spot else None,
                })
            return jsonify({"message": "이미 등록된 차량 입니다."}), 200

    spec = MANUAL_ENTRY_PLANS[plan_key]
    target_code = spec["target_spot"]
    path_codes = spec["path_codes"]

    target_spot = ParkingSpot.query.filter_by(spot_code=target_code).first()
    if not target_spot:
        return jsonify({"error": f"지정 스팟({target_code})을 찾을 수 없음"}), 404
    if target_spot.is_occupied:
        return jsonify({"error": f"지정 스팟({target_code})이 점유되어 있음"}), 409

    now = datetime.now()
    new_car = Car(car_number=car_number, created_at=now, current_spot_id=None)
    db.session.add(new_car)
    db.session.commit()

    ACTIVE_CARRIES[car_number] = {
        "mode": "entry",
        "target_code": target_code,
        "path_codes": list(path_codes),
    }

    if socketio:
        socketio.emit("new_car_detected", {
            "car_number": car_number,
            "entry_time": now.strftime("%H:%M"),
            "entry_date": now.strftime("%Y-%m-%d"),
            "spot": target_spot.spot_code,
        })

        cars = Car.query.join(ParkingSpot, Car.current_spot_id == ParkingSpot.id).all()
        car_data = [{
            "car_number": c.car_number,
            "spot": c.current_spot.spot_code,
            "spot_id": c.current_spot.id,
            "status": "입차",
            "entry_time": c.created_at.strftime("%H:%M") if c.created_at else "",
            "entry_date": c.created_at.strftime("%Y-%m-%d") if c.created_at else "",
        } for c in cars]
        socketio.emit("update_cars", {"cars": car_data})

        spots = ParkingSpot.query.all()
        spot_data = []
        for s in spots:
            cc = Car.query.filter_by(current_spot_id=s.id).first()
            spot_data.append({
                "id": s.id,
                "spot_code": s.spot_code,
                "occupied": s.is_occupied,
                "car": ({
                    "car_number": cc.car_number,
                    "entry_time": cc.created_at.strftime("%H:%M") if cc and cc.created_at else "",
                    "entry_date": cc.created_at.strftime("%Y-%m-%d") if cc and cc.created_at else "",
                } if cc else None)
            })
        socketio.emit("update_spots", {"spots": spot_data})
        socketio.emit("update_logs", _serialize_recent_logs(10))

    steps = build_entry_steps_hardcoded(car_number, path_codes)
    if not steps:
        return jsonify({"error": "입차 수동 플랜을 빌드할 수 없습니다"}), 500

    ParkingSpot.query.filter_by(robot=True).update({"robot": False})
    target_spot.robot = True
    db.session.commit()
    if socketio:
        socketio.emit("robot_position", {"x": target_spot.x, "y": target_spot.y, "spot_code": target_spot.spot_code}, namespace="/")
        socketio.emit("plan_created", {
            "mode": "entry", "car_number": car_number, "spot_code": target_spot.spot_code, "steps": steps
        }, namespace="/")
        socketio.emit("robot_plan", {
            "mode": "entry", "car_number": car_number, "path": codes_to_coords(path_codes)
        }, namespace="/")

    return jsonify({"message": "입차 진행중", "spot": target_spot.spot_code})


# 출차
@parking_bp.route("/exit", methods=["POST"])
def exit_car():
    global NEXT_CHAIN

    data = request.json or {}
    car_number = data.get("car_number")
    plan_key = data.get("plan_key")

    if not car_number:
        return jsonify({"success": False, "error": "car_number가 필요합니다"}), 400
    if not plan_key or plan_key not in MANUAL_EXIT_PLANS:
        return jsonify({"success": False, "error": "유효한 plan_key가 필요합니다"}), 400

    car = Car.query.get(car_number)
    if not car:
        return jsonify({"success": False, "error": "차량을 찾을 수 없습니다"}), 404

    spec = MANUAL_EXIT_PLANS[plan_key]
    from_code = spec["from_spot"]
    approach = list(spec["approach_codes"])
    exit_codes = list(spec["exit_codes"])
    return_codes = list(spec["return_to_entry_codes"])

    real_spot = ParkingSpot.query.get(car.current_spot_id)
    if not real_spot or real_spot.spot_code != from_code:
        return jsonify({"success": False, "error": f"차량 실제 위치({real_spot.spot_code if real_spot else '?'})와 from_spot({from_code}) 불일치"}), 409

    # 사전 이동이 있다면 먼저 수행
    pre = spec.get("pre_move")
    if pre:
        pre_from = ParkingSpot.query.filter_by(spot_code=pre["from_code"]).first()
        pre_to = ParkingSpot.query.filter_by(spot_code=pre["to_code"]).first()
        blocker = Car.query.filter_by(current_spot_id=(pre_from.id if pre_from else None)).first()
        if blocker and pre_from and pre_to:
            mv_steps = build_move_steps_hardcoded(
                blocker.car_number,
                list(pre["approach_codes"]),
                list(pre["move_codes"]),
                list(pre.get("return_codes", [])),
            )
            if not mv_steps:
                return jsonify({"success": False, "error": "사전 이동 플랜 빌드 실패"}), 500

            NEXT_CHAIN = {
                "mode": "exit",
                "car_number": car_number,
                "from_code": from_code,
                "approach": list(approach),
                "exit": list(exit_codes),
                "return": list(return_codes),
            }

            ACTIVE_CARRIES[blocker.car_number] = {
                "mode": "move",
                "from_code": pre["from_code"],
                "to_code": pre["to_code"],
                "from_spot_id": pre_from.id,
                "to_spot_id": pre_to.id,
                "return_last": (pre.get("return_codes") or [None])[-1],
            }

            start_code = pre["approach_codes"][0] if pre["approach_codes"] else pre["from_code"]
            start_spot = ParkingSpot.query.filter_by(spot_code=start_code).first()
            if start_spot:
                ParkingSpot.query.filter_by(robot=True).update({"robot": False})
                start_spot.robot = True
                db.session.commit()
                if socketio:
                    socketio.emit("robot_position", {"x": start_spot.x, "y": start_spot.y, "spot_code": start_spot.spot_code}, namespace="/")

            if socketio:
                socketio.emit("plan_created", {
                    "mode": "move",
                    "car_number": blocker.car_number,
                    "from_code": pre["from_code"],
                    "target_code": pre["to_code"],
                    "steps": mv_steps,
                }, namespace="/")
                payload = {
                    "mode": "move",
                    "car_number": blocker.car_number,
                    "approach": codes_to_coords(pre["approach_codes"]),
                    "move": codes_to_coords(pre["move_codes"]),
                }
                if pre.get("return_codes"):
                    payload["return"] = codes_to_coords(pre["return_codes"])
                socketio.emit("robot_plan", payload, namespace="/")

            return jsonify({"success": True, "message": "사전 이동부터 진행"}), 200

    steps = build_exit_steps_hardcoded(car_number, approach, exit_codes, return_codes)
    if not steps:
        return jsonify({"success": False, "error": "출차 수동 플랜을 빌드할 수 없습니다"}), 500

    start_code = approach[0]
    start_spot = ParkingSpot.query.filter_by(spot_code=start_code).first()
    if start_spot:
        ParkingSpot.query.filter_by(robot=True).update({"robot": False})
        start_spot.robot = True
        db.session.commit()
        if socketio:
            socketio.emit("robot_position", {"x": start_spot.x, "y": start_spot.y, "spot_code": start_spot.spot_code}, namespace="/")

    if socketio:
        socketio.emit("plan_created", {
            "mode": "exit", "car_number": car_number, "spot_code": real_spot.spot_code,
            "target_code": exit_codes[-1], "steps": steps
        }, namespace="/")
        socketio.emit("robot_plan", {
            "mode": "exit",
            "car_number": car_number,
            "approach": codes_to_coords(approach),
            "exit": codes_to_coords(exit_codes),
            "return": codes_to_coords(return_codes),
        }, namespace="/")

    ACTIVE_CARRIES[car_number] = {
        "mode": "exit",
        "from_code": from_code,
        "from_spot_id": real_spot.id,
        "exit_last": exit_codes[-1],
        "return_last": return_codes[-1],
        "exit_done": False,
        "picked": False,
    }

    return jsonify({"success": True, "message": "출차 진행중"})


# 수동 이동
@parking_bp.route("/move", methods=["POST"])
def move_car():
    data = request.json or {}
    car_number = data.get("car_number")
    current_spot_id = data.get("current_spot")
    target_spot_id = data.get("target_spot")
    if not car_number or target_spot_id is None:
        return jsonify({"success": False, "error": "필수 데이터 누락"}), 400
    if current_spot_id == target_spot_id:
        return jsonify({"success": False, "error": "같은 주차면으로는 이동할 수 없습니다."}), 400

    car = Car.query.get(car_number)
    current_spot = ParkingSpot.query.get(current_spot_id) if current_spot_id else None
    target_spot = ParkingSpot.query.get(target_spot_id)
    if not car or not target_spot:
        return jsonify({"success": False, "error": "차량 또는 주차면 정보 없음"}), 404
    if current_spot_id and car.current_spot_id != current_spot_id:
        return jsonify({"success": False, "error": "선택된 현재 주차면 정보가 실제와 다릅니다."}), 409
    if target_spot.is_occupied:
        return jsonify({"success": False, "error": "이동 대상 주차면이 이미 점유됨"}), 409

    from_code = current_spot.spot_code if current_spot else None
    to_code = target_spot.spot_code

    if to_code in ("ENTRY", "EXIT"):
        return jsonify({"success": False, "error": "ENTRY/EXIT 로의 이동은 허용되지 않습니다."}), 400

    spec = MANUAL_MOVE_PATHS.get(
        (from_code, to_code),
        {"approach_codes": [from_code], "move_codes": [from_code, to_code]},
    )
    approach = list(spec["approach_codes"])
    move_codes = list(spec["move_codes"])
    return_codes = list(spec.get("return_codes", []))

    steps = build_move_steps_hardcoded(car_number, approach, move_codes, return_codes if return_codes else None)
    if not steps:
        return jsonify({"success": False, "error": "이동 수동 플랜을 빌드할 수 없습니다"}), 500

    ACTIVE_CARRIES[car_number] = {
        "mode": "move",
        "from_code": from_code,
        "to_code": to_code,
        "from_spot_id": current_spot.id if current_spot else None,
        "to_spot_id": target_spot.id,
        "return_last": (return_codes[-1] if return_codes else None),
    }

    start_code = approach[0] if approach else from_code
    start_spot = ParkingSpot.query.filter_by(spot_code=start_code).first() if start_code else None
    if start_spot:
        ParkingSpot.query.filter_by(robot=True).update({"robot": False})
        start_spot.robot = True
        db.session.commit()
        if socketio:
            socketio.emit("robot_position", {"x": start_spot.x, "y": start_spot.y, "spot_code": start_spot.spot_code}, namespace="/")

    if socketio:
        socketio.emit("plan_created", {
            "mode": "move",
            "car_number": car_number,
            "from_code": from_code,
            "target_code": to_code,
            "steps": steps
        }, namespace="/")
        payload = {
            "mode": "move",
            "car_number": car_number,
            "approach": codes_to_coords(approach),
            "move": codes_to_coords(move_codes),
        }
        if return_codes:
            payload["return"] = codes_to_coords(return_codes)
        socketio.emit("robot_plan", payload, namespace="/")

    return jsonify({"success": True, "message": "이동 진행중"})


@parking_bp.route("/assign", methods=["POST"])
def assign_car():
    data = request.json or {}
    car_number = data.get("car_number")
    spot_code = data.get("spot_code")
    if not car_number or not spot_code:
        return jsonify({"error": "필수 데이터 누락"}), 400

    car = Car.query.get(car_number)
    spot = ParkingSpot.query.filter_by(spot_code=spot_code).first()
    if not car or not spot:
        return jsonify({"error": "차량 또는 주차면 없음"}), 404
    if spot.is_occupied:
        return jsonify({"error": "이미 점유된 주차면"}), 409

    car.current_spot_id = spot.id
    spot.is_occupied = True
    db.session.commit()
    if socketio:
        socketio.emit("update_request")
    return jsonify({"message": "차량 주차 배정 완료"})


# 로봇 API
def _nint(v: float) -> int:
    return int(math.floor(v + 0.5))


def _point_to_code_from_db():
    rows = ParkingSpot.query.with_entities(ParkingSpot.spot_code, ParkingSpot.x, ParkingSpot.y).all()
    mapping = {}
    for code, x, y in rows:
        if x is None or y is None:
            continue
        try:
            mapping[(int(x), int(y))] = code
        except (ValueError, TypeError):
            continue
    return mapping


def find_spot_by_xy(x: float, y: float):
    x = float(x)
    y = float(y)
    ix = _nint(x)
    iy = _nint(y)
    point_to_code = _point_to_code_from_db()
    return point_to_code.get((ix, iy))


def _maybe_process_carry_at_spot(spot_code: str):
    global NEXT_CHAIN

    if not ACTIVE_CARRIES or not spot_code:
        return

    car_number, carry = next(iter(ACTIVE_CARRIES.items()))
    mode = carry.get("mode")

    if mode == "entry":
        target_code = carry["target_code"]
        if spot_code == target_code:
            car = Car.query.get(car_number)
            target_spot = ParkingSpot.query.filter_by(spot_code=target_code).first()
            if car and target_spot:
                try:
                    car.current_spot_id = target_spot.id
                    target_spot.is_occupied = True
                    db.session.add(CarLog(
                        car_number=car_number, spot_id=target_spot.id,
                        action_type="entry", message="carry-commit", created_at=datetime.now()
                    ))
                    db.session.commit()
                except Exception:
                    db.session.rollback()
                else:
                    ACTIVE_CARRIES.pop(car_number, None)
                    if socketio:
                        socketio.emit("entry_committed", {"car_number": car_number}, namespace="/")
                        socketio.emit("update_cars", namespace="/")
                        socketio.emit("update_spots", namespace="/")
                        socketio.emit("update_logs", _serialize_recent_logs(10), namespace="/")

    elif mode == "exit":
        exit_last = carry["exit_last"]
        return_last = carry["return_last"]

        if not carry.get("picked") and spot_code == carry.get("from_code"):
            car = Car.query.get(car_number)
            from_spot = ParkingSpot.query.filter_by(spot_code=carry.get("from_code")).first()
            if car and from_spot:
                try:
                    from_spot.is_occupied = False
                    car.current_spot_id = None
                    db.session.commit()
                    carry["picked"] = True
                except Exception:
                    db.session.rollback()
                else:
                    if socketio:
                        socketio.emit("update_cars", namespace="/")
                        socketio.emit("update_spots", namespace="/")
                        socketio.emit("update_logs", _serialize_recent_logs(10), namespace="/")

        if not carry.get("exit_done") and spot_code == exit_last:
            car = Car.query.get(car_number)
            if car:
                try:
                    sid = carry.get("from_spot_id")
                    if sid is None:
                        fs = ParkingSpot.query.filter_by(spot_code=carry.get("from_code")).first()
                        sid = fs.id if fs else None

                    if sid is not None:
                        db.session.add(CarLog(
                            car_number=car_number,
                            spot_id=sid,
                            action_type="exit",
                            message="carry-commit",
                            created_at=datetime.now()
                        ))
                    else:
                        current_app.logger.warning(f"[exit commit] missing from_spot for {car_number}, skip log")

                    db.session.delete(car)
                    db.session.commit()
                except Exception:
                    db.session.rollback()
                else:
                    carry["exit_done"] = True
                    if socketio:
                        socketio.emit("exit_committed", {"car_number": car_number}, namespace="/")
                        socketio.emit("update_cars", namespace="/")
                        socketio.emit("update_spots", namespace="/")
                        socketio.emit("update_logs", _serialize_recent_logs(10), namespace="/")

        elif carry.get("exit_done") and spot_code == return_last:
            entry_spot = ParkingSpot.query.filter_by(spot_code=return_last).first()
            if entry_spot:
                try:
                    ParkingSpot.query.filter_by(robot=True).update({"robot": False})
                    entry_spot.robot = True
                    db.session.commit()
                except Exception:
                    db.session.rollback()
            ACTIVE_CARRIES.pop(car_number, None)
            if socketio:
                socketio.emit("return_committed", {"car_number": car_number}, namespace="/")

    elif mode == "move":
        to_code = carry.get("to_code")
        return_last = carry.get("return_last")
        move_done = carry.get("move_done", False)

        if not move_done and spot_code == to_code:
            car = Car.query.get(car_number)
            to_spot_id = carry.get("to_spot_id")
            from_spot_id = carry.get("from_spot_id")
            from_code = carry.get("from_code")

            to_spot = ParkingSpot.query.get(to_spot_id) if to_spot_id else None
            from_spot = ParkingSpot.query.get(from_spot_id) if from_spot_id else None

            if car and to_spot:
                try:
                    car.current_spot_id = to_spot.id
                    if from_spot:
                        from_spot.is_occupied = False
                    to_spot.is_occupied = True
                    db.session.add(CarLog(
                        car_number=car_number,
                        spot_id=to_spot.id,
                        action_type="move",
                        message=f"{from_code or '-'} → {to_code}",
                        created_at=datetime.now()
                    ))
                    db.session.commit()
                except Exception:
                    db.session.rollback()
                else:
                    carry["move_done"] = True
                    if socketio:
                        socketio.emit("move_committed", {"car_number": car_number}, namespace="/")
                        socketio.emit("update_cars", namespace="/")
                        socketio.emit("update_spots", namespace="/")
                        socketio.emit("update_logs", _serialize_recent_logs(10), namespace="/")

            if not return_last:
                ACTIVE_CARRIES.pop(car_number, None)

        elif move_done and return_last and spot_code == return_last:
            entry_spot = ParkingSpot.query.filter_by(spot_code=return_last).first()
            if entry_spot:
                try:
                    ParkingSpot.query.filter_by(robot=True).update({"robot": False})
                    entry_spot.robot = True
                    db.session.commit()
                except Exception:
                    db.session.rollback()
            ACTIVE_CARRIES.pop(car_number, None)
            if socketio:
                socketio.emit("return_committed", {"car_number": car_number}, namespace="/")

            # 체인 다음 단계가 예약되어 있으면 즉시 출차 시작
            if NEXT_CHAIN and NEXT_CHAIN.get("mode") == "exit":
                main_cn = NEXT_CHAIN.get("car_number")
                from_code = NEXT_CHAIN.get("from_code")
                approach = NEXT_CHAIN.get("approach") or [from_code]
                exit_path = NEXT_CHAIN.get("exit") or [from_code, "EXIT"]
                ret_path = NEXT_CHAIN.get("return") or ["EXIT", "ENTRY"]

                car2 = Car.query.get(main_cn)
                real_spot = ParkingSpot.query.filter_by(spot_code=from_code).first()
                if car2 and real_spot:
                    steps2 = build_exit_steps_hardcoded(main_cn, list(approach), list(exit_path), list(ret_path))
                    if steps2:
                        start_code = approach[0]
                        start_spot = ParkingSpot.query.filter_by(spot_code=start_code).first()
                        if start_spot:
                            try:
                                ParkingSpot.query.filter_by(robot=True).update({"robot": False})
                                start_spot.robot = True
                                db.session.commit()
                            except Exception:
                                db.session.rollback()
                            if socketio:
                                socketio.emit("robot_position", {"x": start_spot.x, "y": start_spot.y, "spot_code": start_spot.spot_code}, namespace="/")

                        if socketio:
                            socketio.emit("plan_created", {
                                "mode": "exit", "car_number": main_cn, "spot_code": from_code,
                                "target_code": exit_path[-1], "steps": steps2
                            }, namespace="/")
                            socketio.emit("robot_plan", {
                                "mode": "exit",
                                "car_number": main_cn,
                                "approach": codes_to_coords(approach),
                                "exit": codes_to_coords(exit_path),
                                "return": codes_to_coords(ret_path),
                            }, namespace="/")

                        ACTIVE_CARRIES[main_cn] = {
                            "mode": "exit",
                            "from_code": from_code,
                            "from_spot_id": real_spot.id,
                            "exit_last": exit_path[-1],
                            "return_last": ret_path[-1],
                            "exit_done": False,
                            "picked": False,
                        }
                NEXT_CHAIN = None


@robot_bp.route("/position", methods=["POST"])
def robot_position():
    data = request.get_json(force=True) or {}
    x = data.get("x")
    y = data.get("y")
    if x is None or y is None:
        return jsonify({"ok": False, "error": "x,y required"}), 400

    try:
        x = float(x)
        y = float(y)
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "x,y must be numbers"}), 400

    spot_code = find_spot_by_xy(x, y)

    _maybe_process_carry_at_spot(spot_code)

    if spot_code:
        try:
            prev = ParkingSpot.query.filter_by(robot=True).first()
            if (not prev) or (prev.spot_code != spot_code):
                if prev:
                    prev.robot = False
                cur = ParkingSpot.query.filter_by(spot_code=spot_code).first()
                if cur:
                    cur.robot = True
                db.session.commit()
        except Exception:
            db.session.rollback()

    carry_payload = None
    if ACTIVE_CARRIES:
        cn, carry = next(iter(ACTIVE_CARRIES.items()))
        if carry.get("mode") == "exit" and carry.get("exit_done"):
            carry_payload = {"mode": "return", "picked": False}
        else:
            carry_payload = {
                "car_number": cn,
                "mode": carry.get("mode"),
                "picked": bool(carry.get("picked")),
            }

    if socketio:
        socketio.emit(
            "robot_position",
            {"x": x, "y": y, "spot_code": spot_code, "carry": carry_payload},
            namespace="/",
        )

    return jsonify({"ok": True, "spot_code": spot_code})


@robot_bp.route("/current", methods=["GET"])
def robot_current():
    r = ParkingSpot.query.filter_by(robot=True).first()
    if not r:
        return jsonify({"spot_code": None})
    return jsonify({"spot_code": r.spot_code, "x": int(r.x) if r.x is not None else None, "y": int(r.y) if r.y is not None else None})


@robot_bp.route("/map", methods=["GET"])
def robot_map():
    rows = ParkingSpot.query.with_entities(ParkingSpot.spot_code, ParkingSpot.x, ParkingSpot.y).all()
    data = {}
    for code, x, y in rows:
        if x is None or y is None:
            continue
        try:
            data[code] = [int(x), int(y)]
        except (TypeError, ValueError):
            continue
    return jsonify(data)


@robot_bp.route("/mark-spot", methods=["POST"])
def robot_mark_spot():
    data = request.get_json(force=True) or {}
    spot_code = data.get("spot_code")
    if not spot_code:
        return jsonify({"ok": False, "error": "spot_code required"}), 400

    target = ParkingSpot.query.filter_by(spot_code=spot_code).first()
    if not target:
        return jsonify({"ok": False, "error": "spot not found"}), 404

    try:
        ParkingSpot.query.filter_by(robot=True).update({"robot": False})
        target.robot = True
        db.session.commit()

        if socketio:
            socketio.emit(
                "robot_position",
                {"x": target.x, "y": target.y, "spot_code": target.spot_code},
                namespace="/"
            )

        _maybe_process_carry_at_spot(target.spot_code)

        return jsonify({"ok": True, "spot_code": target.spot_code})
    except Exception as e:
        db.session.rollback()
        return jsonify({"ok": False, "error": str(e)}), 500


