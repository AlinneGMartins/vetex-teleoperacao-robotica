"""
InMoov Robot Web Platform - FastAPI Server
Bridges Python Computer Vision & Multi-Protocol Industrial Hardware
(Serial UART, Direct TCP/IP Sockets, ROS 2 / ROS Bridge) with Modern Web Client.
"""

import os
import time
import json
import asyncio
import threading
from typing import Optional, List
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Request
from fastapi.responses import StreamingResponse, FileResponse, Response, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from core.system_state import SystemManager
from core.gesture_classifier import GESTURE_DEFINITIONS
from core.auth_manager import VetexAuthManager

# Global manager instance (Mão) - usa câmera primária (índice 0) e auto-detecção USB da mão
manager = SystemManager(serial_port="AUTO", camera_src=0)
auth_manager = VetexAuthManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(">>> Servidor InMoov Industrial Web Iniciado com Sucesso!")
    yield
    print(">>> Encerrando conexões e liberando recursos...")
    manager.shutdown()


app = FastAPI(
    title="InMoov Robotics & Industrial Teleoperation Platform",
    description="Central de Controle, Visão Computacional 3D e Teleoperação Industrial (UART / TCP / ROS 2)",
    version="2.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_PUBLIC_API_PATHS = {
    "/api/status",
    "/api/auth/me",
    "/api/auth/login",
    "/api/auth/logout",
}


def _extract_session_user(request: Request):
    token = request.cookies.get(auth_manager.COOKIE_NAME)
    if not token:
        auth_hdr = request.headers.get("Authorization", "")
        if auth_hdr.lower().startswith("bearer "):
            token = auth_hdr[7:].strip()
    return auth_manager.validate_token(token)


# Proteção de acesso por sessão autenticado + headers anti-cache para arquivos locais
@app.middleware("http")
async def security_and_cache_middleware(request: Request, call_next):
    path = request.url.path
    if path.startswith("/api/") and path not in _PUBLIC_API_PATHS and request.method != "OPTIONS":
        user = _extract_session_user(request)
        if not user:
            return JSONResponse(
                status_code=401,
                content={
                    "authenticated": False,
                    "detail": "Autenticação obrigatória. Faça login na Tela de Login VETEX.",
                },
            )
        request.state.user = user

    response = await call_next(request)
    if path == "/" or path.startswith(("/static", "/css", "/js")):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response


# Models for REST payload
class LoginPayload(BaseModel):
    username: str
    password: str
    remember: Optional[bool] = False


class OperatorCreatePayload(BaseModel):
    username: str
    password: str
    nome_completo: str
    role: Optional[str] = "OPERADOR"


class ModePayload(BaseModel):
    mode: str

class ManualCommandPayload(BaseModel):
    fingers: List[int]
    finger_positions: Optional[List[int]] = None
    wrist_angle: Optional[int] = 90
    gesture_name: Optional[str] = "Comando Manual"

class PresetPayload(BaseModel):
    code: str
    wrist_angle: Optional[int] = 90

class VoicePayload(BaseModel):
    text: str

class SerialConnectPayload(BaseModel):
    port: str
    baud_rate: Optional[int] = 115200

class CommModePayload(BaseModel):
    comm_mode: str
    port: Optional[str] = None
    baud_rate: Optional[int] = None
    tcp_host: Optional[str] = None
    tcp_port: Optional[int] = None
    tcp_format: Optional[str] = None
    ros_host: Optional[str] = None
    ros_port: Optional[int] = None
    ros_topic: Optional[str] = None
    ros_frame_id: Optional[str] = None

class ConfigPayload(BaseModel):
    min_detection_confidence: Optional[float] = None
    min_tracking_confidence: Optional[float] = None
    smoothing_factor: Optional[float] = None
    invert_wrist: Optional[bool] = None
    # Industrial Modules Config
    fail_safe_enabled: Optional[bool] = None
    fail_safe_max_frames: Optional[int] = None
    fail_safe_policy: Optional[str] = None
    anti_jitter_enabled: Optional[bool] = None
    anti_jitter_strength: Optional[float] = None
    deadzone_mm: Optional[float] = None
    workspace_x_max: Optional[float] = None
    workspace_y_max: Optional[float] = None
    workspace_z_max: Optional[float] = None

class HandsModePayload(BaseModel):
    max_hands: int

class HandFilterPayload(BaseModel):
    filter: str

class VisionAdvancedPayload(BaseModel):
    pose_6dof_enabled: Optional[bool] = None
    depth_sensor_mode: Optional[str] = None
    calibrate_zero: Optional[bool] = False
    hud_filter_mode: Optional[str] = None

class CybersecurityPayload(BaseModel):
    tls_enabled: Optional[bool] = None
    auth_enabled: Optional[bool] = None
    auth_token: Optional[str] = None
    heartbeat_enabled: Optional[bool] = None
    max_latency_ms: Optional[float] = None
    simulated_latency_ms: Optional[float] = None
    reset_watchdog: Optional[bool] = False

class HapticsTestPayload(BaseModel):
    collision_active: bool
    resistance_multiplier: Optional[float] = 1.0

class HapticIngestPayload(BaseModel):
    packet: str  # Ex: "INMOOV_HAPTIC_V2|I0:240,I1:75,I2:510,I3:80,I4:75,I5:120|F0:1.2,F1:0.0,F2:4.5,F3:0.0,F4:0.0|ERR:0"

class WebRTCOfferPayload(BaseModel):
    sdp: str
    type: Optional[str] = "offer"
    codec_preference: Optional[str] = "H.264 / VP8"
    bitrate_kbps: Optional[int] = 2400

class WebRTCIceCandidatePayload(BaseModel):
    session_id: str
    candidate: str
    sdpMid: Optional[str] = "0"
    sdpMLineIndex: Optional[int] = 0

class WebRTCDataChannelPayload(BaseModel):
    fingers: Optional[List[int]] = None
    wrist_angle: Optional[int] = 90
    cartesian_mm: Optional[dict] = None
    bitrate_kbps: Optional[int] = None
    stream_mode: Optional[str] = None

class TeachRepeatPayload(BaseModel):
    action: str  # "start_record", "stop_record", "play", "stop_play", "delete"
    routine_name: Optional[str] = None
    loop: Optional[bool] = False
    speed: Optional[float] = 1.0


# --- Video Streaming Endpoint (Hand / Main Camera) ---
async def gen_frames():
    """Generates continuous MJPEG video stream asynchronously."""
    last_version = -1
    while True:
        frame_bytes, _telemetry, version = manager.vision.get_jpeg_frame()
        if frame_bytes is not None and version != last_version:
            last_version = version
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            await asyncio.sleep(0.002)
        else:
            await asyncio.sleep(0.008)


@app.get("/api/video_feed")
async def video_feed():
    return StreamingResponse(
        gen_frames(), 
        media_type="multipart/x-mixed-replace; boundary=frame",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate, max-age=0",
            "Pragma": "no-cache"
        }
    )


@app.get("/api/camera_frame")
async def camera_frame():
    """Returns the latest single JPEG frame."""
    frame_bytes, _telemetry, _ = manager.vision.get_jpeg_frame()
    if frame_bytes is not None:
        return Response(
            content=frame_bytes,
            media_type="image/jpeg",
            headers={
                "Cache-Control": "no-cache, no-store, must-revalidate, max-age=0",
                "Pragma": "no-cache",
                "Expires": "0"
            }
        )
    return Response(status_code=204)


# --- Autenticação & Auditoria de Operadores ---
@app.get("/api/auth/me")
async def auth_me(request: Request):
    user = _extract_session_user(request)
    return {
        "authenticated": bool(user),
        "user": user,
        "hwid": auth_manager.station_hwid,
    }


@app.post("/api/auth/login")
async def auth_login(payload: LoginPayload, request: Request):
    client_ip = request.client.host if request.client else "127.0.0.1"
    res = auth_manager.login(
        username=payload.username,
        password=payload.password,
        ip_origem=client_ip,
        remember=bool(payload.remember),
    )
    if not res:
        raise HTTPException(status_code=401, detail="Usuário ou senha inválidos.")

    user = res["user"]
    manager._add_history(
        "ACESSO",
        f"Login: {user['nome_completo']} ({user['username']})",
        user["role"],
        "Autenticado",
        f"IP: {client_ip}",
    )

    response = JSONResponse(
        content={
            "success": True,
            "authenticated": True,
            "user": user,
            "message": f"Bem-vindo, {user['nome_completo']}!",
        }
    )
    response.set_cookie(
        key=auth_manager.COOKIE_NAME,
        value=res["token"],
        max_age=res["max_age"],
        httponly=True,
        samesite="lax",
        path="/",
    )
    return response


@app.post("/api/auth/logout")
async def auth_logout(request: Request):
    token = request.cookies.get(auth_manager.COOKIE_NAME)
    closed = auth_manager.logout(token)
    try:
        manager.stop_camera()
    except Exception:
        pass
    if closed:
        manager._add_history(
            "ACESSO",
            f"Logout: {closed['nome_completo']} ({closed['username']})",
            "-",
            "Encerrado",
        )
    response = JSONResponse(content={"success": True, "authenticated": False, "message": "Sessão encerrada."})
    response.delete_cookie(key=auth_manager.COOKIE_NAME, path="/")
    return response


@app.get("/api/auth/sessions")
async def auth_sessions(limit: int = 30):
    return {"sessions": auth_manager.list_sessions(limit=limit)}


@app.get("/api/auth/operators")
async def auth_list_operators(request: Request):
    user = getattr(request.state, "user", None)
    if not user or user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Acesso restrito a administradores.")
    return {"operators": auth_manager.list_operators()}


@app.post("/api/auth/operators", status_code=201)
async def auth_create_operator(payload: OperatorCreatePayload, request: Request):
    user = getattr(request.state, "user", None)
    if not user or user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Acesso restrito a administradores.")
    try:
        op = auth_manager.create_operator(
            username=payload.username,
            password=payload.password,
            nome_completo=payload.nome_completo,
            role=payload.role or "OPERADOR",
        )
        return {"success": True, "operator": op}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


# --- REST Endpoints ---
@app.get("/api/status")
async def get_status(request: Request):
    if not _extract_session_user(request):
        return {
            "authenticated": False,
            "system": {"status_text": "BLOQUEADO (LOGIN)", "is_halted": False},
        }
    telemetry = manager.get_full_telemetry()
    telemetry["authenticated"] = True
    return telemetry


@app.get("/api/gestures")
async def get_gestures():
    return GESTURE_DEFINITIONS


@app.post("/api/mode")
async def set_mode(payload: ModePayload):
    success, msg = manager.set_mode(payload.mode)
    if not success:
        raise HTTPException(status_code=400, detail=msg)
    return {"success": True, "message": msg, "mode": manager.mode}


@app.post("/api/manual")
async def manual_command(payload: ManualCommandPayload):
    success, msg = manager.execute_manual_command(
        payload.fingers, 
        wrist_angle=payload.wrist_angle, 
        gesture_name=payload.gesture_name,
        finger_positions=payload.finger_positions,
    )
    return {"success": success, "message": msg}


@app.post("/api/preset")
async def preset_command(payload: PresetPayload):
    success, msg = manager.execute_preset_gesture(payload.code, wrist_angle=payload.wrist_angle)
    return {"success": success, "message": msg}


@app.post("/api/voice")
async def voice_command(payload: VoicePayload):
    success, msg, code = manager.execute_voice_command(payload.text)
    return {"success": success, "message": msg, "gesture_code": code}


@app.post("/api/emergency_stop")
async def emergency_stop():
    manager.emergency_stop()
    return {"success": True, "message": "Parada de emergência acionada!"}


@app.post("/api/reset_stop")
async def reset_stop():
    manager.reset_emergency_stop()
    return {"success": True, "message": "Sistema reativado com sucesso."}


@app.get("/api/serial/ports")
async def list_ports():
    return manager.serial.list_ports(force_refresh=True)


@app.get("/api/serial/hw_status")
async def get_serial_hardware_status():
    """Consulta diretamente a linha STATUS do firmware ESP32 (MAOROBO_PROP_V3) conectado na porta serial."""
    return manager.serial.query_hardware_status()


@app.post("/api/serial/auto_detect")
async def serial_auto_detect():
    """Analisa as entradas USB disponíveis e direciona a comunicação UART para a mão conectada."""
    success, msg, port_info = manager.serial.auto_detect_and_connect()
    manager._add_history(
        "COMUNICAÇÃO",
        "Auto-Detecção USB da Mão InMoov",
        manager.serial.get_status().get("endpoint_label", "-"),
        "Conectado" if success else "Indisponível",
        msg
    )
    return {
        "success": success,
        "message": msg,
        "detected_port": port_info,
        "serial": manager.serial.get_status()
    }


@app.post("/api/serial/connect")
async def serial_connect(payload: SerialConnectPayload):
    success, msg = manager.serial.connect(payload.port, payload.baud_rate, allow_auto_fallback=True)
    return {"success": success, "message": msg, "serial": manager.serial.get_status()}


@app.post("/api/serial/disconnect")
async def serial_disconnect():
    manager.serial.disconnect()
    return {"success": True, "message": "Canal de comunicação desconectado."}


@app.post("/api/comm/mode")
async def set_communication_mode(payload: CommModePayload):
    """Switches between SERIAL_UART, TCP_SOCKET, and ROS2_BRIDGE transport architectures."""
    cfg = payload.model_dump(exclude_none=True)
    success, msg = manager.serial.set_comm_mode(payload.comm_mode, cfg)
    manager._add_history(
        "COMUNICAÇÃO",
        f"Arquitetura: {payload.comm_mode}",
        manager.serial.get_status().get("endpoint_label", "-"),
        "Ativo" if success else "Simulação",
        msg
    )
    return {
        "success": success,
        "message": msg,
        "serial": manager.serial.get_status()
    }


@app.post("/api/config")
async def update_config(payload: ConfigPayload):
    manager.vision.update_settings(
        min_det_conf=payload.min_detection_confidence,
        min_track_conf=payload.min_tracking_confidence,
        smoothing=payload.smoothing_factor,
        invert_wrist=payload.invert_wrist
    )
    manager.vision.update_industrial_settings(
        fail_safe_enabled=payload.fail_safe_enabled,
        fail_safe_max_frames=payload.fail_safe_max_frames,
        fail_safe_policy=payload.fail_safe_policy,
        anti_jitter_enabled=payload.anti_jitter_enabled,
        anti_jitter_strength=payload.anti_jitter_strength,
        deadzone_mm=payload.deadzone_mm,
        workspace_x_max=payload.workspace_x_max,
        workspace_y_max=payload.workspace_y_max,
        workspace_z_max=payload.workspace_z_max
    )
    manager._add_history(
        "CONFIG",
        "Parâmetros Industriais e Visão Atualizados",
        f"Fail-Safe: {manager.vision.fail_safe_max_frames}f | Anti-Jitter: {int(manager.vision.anti_jitter_strength*100)}%",
        "Salvo"
    )
    return {"success": True, "message": "Configurações de visão e módulos industriais atualizados com sucesso."}


@app.post("/api/camera/toggle")
async def toggle_camera():
    active = manager.toggle_camera()
    return {"success": True, "camera_active": active, "message": "Câmera ativada" if active else "Câmera desativada (standby)"}


@app.post("/api/camera/start")
async def start_camera():
    manager.start_camera()
    return {"success": True, "camera_active": True, "message": "Câmera ativada"}


@app.post("/api/camera/stop")
async def stop_camera():
    manager.stop_camera()
    return {"success": True, "camera_active": False, "message": "Câmera desativada (standby)"}


@app.post("/api/vision/hands_mode")
async def set_hands_mode(payload: HandsModePayload):
    manager.set_hands_mode(payload.max_hands)
    return {"success": True, "max_hands": manager.vision.max_hands, "message": f"Modo alterado para {manager.vision.max_hands} mão(s)"}


@app.post("/api/vision/hand_filter")
async def set_hand_filter(payload: HandFilterPayload):
    mode = manager.set_hand_filter(payload.filter)
    return {
        "success": True,
        "hand_filter": mode,
        "message": f"Detecção configurada para {mode}"
    }


@app.post("/api/vision/advanced")
async def configure_vision_advanced(payload: VisionAdvancedPayload):
    res = manager.vision.configure_vision_advanced(
        pose_6dof_enabled=payload.pose_6dof_enabled,
        depth_sensor_mode=payload.depth_sensor_mode,
        calibrate_zero=bool(payload.calibrate_zero),
        hud_filter_mode=payload.hud_filter_mode
    )
    if payload.calibrate_zero:
        manager._add_history("CALIBRAÇÃO 3D", "Zero Estéreo / Profundidade Calibrado", f"Offset Z: {res['depth']['z_offset_mm']:+.1f} mm", "Calibrado")
    elif payload.hud_filter_mode:
        manager._add_history("HUD TÁTICO", f"Modo Visual: {payload.hud_filter_mode}", "-", "Ativo")
    elif payload.depth_sensor_mode:
        manager._add_history("SENSOR 3D", f"Perfil Estéreo: {payload.depth_sensor_mode}", "-", "Ativo")
    return {"success": True, "message": "Configuração avançada de visão 3D e HUD atualizada.", "data": res}


@app.post("/api/cybersecurity")
async def configure_cybersecurity(payload: CybersecurityPayload):
    status = manager.serial.update_cybersecurity(
        tls_enabled=payload.tls_enabled,
        auth_enabled=payload.auth_enabled,
        auth_token=payload.auth_token,
        heartbeat_enabled=payload.heartbeat_enabled,
        max_latency_ms=payload.max_latency_ms,
        simulated_latency_ms=payload.simulated_latency_ms,
        reset_watchdog=bool(payload.reset_watchdog)
    )
    if payload.reset_watchdog:
        manager.reset_emergency_stop()
    return {"success": True, "message": "Segurança cibernética e Watchdog atualizados.", "cybersecurity": status}


@app.post("/api/haptics/test")
async def test_haptics_collision(payload: HapticsTestPayload):
    fb = manager.force_feedback.set_collision_test(payload.collision_active, payload.resistance_multiplier or 1.0)
    manager.vision.collision_hud_alert = bool(payload.collision_active)
    manager.vision.collision_hud_text = "RESISTENCIA / COLISAO FISICA DETECTADA NOS SERVOS!" if payload.collision_active else ""
    if payload.collision_active:
        manager._add_history("HAPTICS", "⚠️ Alerta de Colisão / Resistência Física", f"Corrente: {fb['total_current_ma']} mA", "Alerta")
    return {"success": True, "force_feedback": fb, "message": "Estado de Force Feedback atualizado."}


@app.post("/api/haptics/ingest")
async def ingest_physical_haptics(payload: HapticIngestPayload):
    """Ingests a physical INMOOV_HAPTIC_V2 telemetry frame from ACS712/INA219 current & FSR force sensors."""
    manager.serial.ingest_haptic_line(payload.packet)
    res = manager.force_feedback.ingest_haptic_v2_packet(payload.packet)
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("message", "Pacote inválido"))
    fb = manager.force_feedback.update(
        manager.current_robot_state.get("fingers", [1, 1, 1, 1, 1]),
        manager.current_robot_state.get("wrist_angle", 90),
        manager.vision.stress_level_pct,
        manager.vision.fail_safe_triggered
    )
    manager.vision.collision_hud_alert = bool(fb.get("collision_detected", False))
    manager.vision.collision_hud_text = fb.get("alert_message", "")
    manager._add_history(
        "HAPTIC V2",
        "📡 Frame Físico INMOOV_HAPTIC_V2 Ingerido",
        payload.packet[:56],
        "Colisão" if fb.get("collision_detected") else "Nominal",
        f"Pico FSR: {fb.get('peak_force_n', 0)} N | ΔI: +{fb.get('max_discrepancy_ma', 0)} mA"
    )
    return {"success": True, "result": res, "force_feedback": fb}


# --- WebRTC Signaling & Low-Latency DataChannel Endpoints ---
@app.post("/api/webrtc/offer")
async def webrtc_offer(payload: WebRTCOfferPayload):
    """Handles WebRTC SDP Offer handshake and returns SDP Answer + transport parameters."""
    ans = manager.webrtc.create_offer_response(
        sdp_offer=payload.sdp,
        offer_type=payload.type or "offer",
        codec_preference=payload.codec_preference or "H.264 / VP8",
        bitrate_kbps=payload.bitrate_kbps or 2400
    )
    manager._add_history(
        "WEBRTC",
        f"⚡ Sessão WebRTC Negociada ({ans['transport']['codec']})",
        ans["session_id"],
        "Conectado",
        f"Bitrate: {ans['transport']['bitrate_kbps']} kbps | Latência Est.: {ans['transport']['estimated_latency_ms']} ms"
    )
    return ans


@app.post("/api/webrtc/ice_candidate")
async def webrtc_ice_candidate(payload: WebRTCIceCandidatePayload):
    """Registers an ICE candidate for an active WebRTC peer session."""
    return manager.webrtc.add_ice_candidate(
        session_id=payload.session_id,
        candidate=payload.candidate,
        sdp_mid=payload.sdpMid or "0",
        sdp_mline_index=payload.sdpMLineIndex or 0
    )


@app.post("/api/webrtc/datachannel")
async def webrtc_datachannel(payload: WebRTCDataChannelPayload):
    """Processes unordered SCTP RTCDataChannel command vectors or stream mode updates."""
    if payload.stream_mode:
        st = manager.webrtc.set_stream_mode(payload.stream_mode, bitrate_kbps=payload.bitrate_kbps)
        return {"success": True, "webrtc": st}
    manager.webrtc.record_datachannel_packet(bitrate_kbps=payload.bitrate_kbps)
    if payload.fingers is not None:
        manager.execute_manual_command(
            payload.fingers,
            wrist_angle=payload.wrist_angle or 90,
            gesture_name="WebRTC DataChannel (SCTP)"
        )
    return {"success": True, "webrtc": manager.webrtc.get_status()}


@app.get("/api/webrtc/status")
async def webrtc_status():
    return manager.webrtc.get_status()


@app.post("/api/teach_repeat")
async def control_teach_repeat(payload: TeachRepeatPayload):
    act = (payload.action or "").strip().lower()
    if act == "start_record":
        ok, msg = manager.teach_repeat.start_recording(payload.routine_name or "Rotina Industrial")
        manager._add_history("TEACH & REPEAT", f"🔴 Gravação Iniciada: {manager.teach_repeat.current_routine_name}", "-", "Gravando")
    elif act == "stop_record":
        ok, msg = manager.teach_repeat.stop_recording()
        manager._add_history("TEACH & REPEAT", f"💾 Trajetória Salva: {manager.teach_repeat.current_routine_name}", "-", "Salvo", msg)
    elif act == "play":
        ok, msg = manager.teach_repeat.start_playback(
            payload.routine_name,
            manager.dispatch_teach_waypoint,
            loop=bool(payload.loop),
            speed=float(payload.speed or 1.0)
        )
        if ok:
            manager._add_history("TEACH & REPEAT", f"▶️ Reproduzindo: {payload.routine_name}", f"Loop: {payload.loop} | {payload.speed}x", "Em Execução")
    elif act == "stop_play":
        ok, msg = manager.teach_repeat.stop_playback()
        manager._add_history("TEACH & REPEAT", "⏹️ Reprodução Autônoma Interrompida", "-", "Parado")
    elif act == "delete":
        ok, msg = manager.teach_repeat.delete_routine(payload.routine_name)
    else:
        raise HTTPException(status_code=400, detail=f"Ação Teach & Repeat inválida: {act}")

    return {
        "success": ok,
        "message": msg,
        "teach_repeat": manager.teach_repeat.get_status()
    }


# --- WebSocket Telemetry Stream ---
@app.websocket("/ws")
async def websocket_telemetry(websocket: WebSocket):
    token = websocket.cookies.get(auth_manager.COOKIE_NAME)
    if not auth_manager.validate_token(token):
        await websocket.close(code=4401)
        return
    await websocket.accept()
    try:
        while True:
            timed_out = False
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=0.033)
                action = json.loads(data)
                cmd_type = action.get("type")
                
                if cmd_type == "SET_MODE":
                    manager.set_mode(action.get("mode"))
                elif cmd_type == "MANUAL_COMMAND":
                    manager.execute_manual_command(
                        action.get("fingers", [1,1,1,1,1]),
                        action.get("wrist_angle", 90),
                        action.get("gesture_name", "Manual")
                    )
                elif cmd_type == "PRESET_GESTURE":
                    manager.execute_preset_gesture(
                        action.get("code"),
                        action.get("wrist_angle", 90)
                    )
                elif cmd_type == "VOICE_COMMAND":
                    manager.execute_voice_command(action.get("text", ""))
                elif cmd_type == "EMERGENCY_STOP":
                    manager.emergency_stop()
                elif cmd_type == "RESET_STOP":
                    manager.reset_emergency_stop()
            except asyncio.TimeoutError:
                timed_out = True
            except Exception:
                pass

            telemetry = manager.get_full_telemetry()
            await websocket.send_json(telemetry)
            if not timed_out:
                await asyncio.sleep(0.025)
            
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"[WS Error]: {e}")


# ─── SYSTEM SHUTDOWN (Encerrar Projeto) Endpoint ─────────────────────────────

@app.post("/api/system/shutdown")
async def shutdown_system():
    """Cleanly terminates the InMoov server (including uvicorn reloader parent) and releases hardware."""
    import signal
    def _delayed_exit():
        time.sleep(0.4)
        try:
            parent_pid = os.getppid()
            if parent_pid and parent_pid != os.getpid():
                os.kill(parent_pid, signal.SIGTERM)
        except Exception:
            pass
        os._exit(0)

    try:
        manager.shutdown()
    except Exception as e:
        print(f"[Shutdown Error]: {e}")

    threading.Thread(target=_delayed_exit, daemon=True).start()
    return {
        "success": True,
        "message": "Sistema VETEX InMoov encerrado com sucesso. Câmera e conexões liberadas."
    }


# --- Static Files Mount ---
static_dir = os.path.join(os.path.dirname(__file__), "static")
css_dir = os.path.join(static_dir, "css")
js_dir = os.path.join(static_dir, "js")
img_dir = os.path.join(static_dir, "img")
os.makedirs(img_dir, exist_ok=True)
os.makedirs(static_dir, exist_ok=True)
os.makedirs(css_dir, exist_ok=True)
os.makedirs(js_dir, exist_ok=True)

app.mount("/static", StaticFiles(directory=static_dir), name="static")
app.mount("/css", StaticFiles(directory=css_dir), name="css")
app.mount("/js", StaticFiles(directory=js_dir), name="js")
app.mount("/img", StaticFiles(directory=img_dir), name="img")


@app.get("/")
async def index():
    return FileResponse(
        os.path.join(static_dir, "index.html"),
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate, max-age=0",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )


@app.get("/manual")
async def get_manual():
    manual_path = os.path.join(os.path.dirname(__file__), "MANUAL_DO_SISTEMA.md")
    if os.path.exists(manual_path):
        return FileResponse(manual_path, media_type="text/markdown; charset=utf-8")
    raise HTTPException(status_code=404, detail="Manual não encontrado.")


@app.get("/documentacao")
async def get_documentacao():
    doc_path = os.path.join(os.path.dirname(__file__), "DOCUMENTACAO_TECNICA.md")
    if os.path.exists(doc_path):
        return FileResponse(doc_path, media_type="text/markdown; charset=utf-8")
    raise HTTPException(status_code=404, detail="Documentação técnica não encontrada.")


if __name__ == "__main__":
    import uvicorn
    print("Iniciando servidor InMoov em http://127.0.0.1:8000 ...")
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=False)
