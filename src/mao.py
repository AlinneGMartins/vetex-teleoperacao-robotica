import os
os.environ["OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS"] = "0"

import cv2
import serial
import time
import math
import threading
import mediapipe as mp

PORTA_COM = 'COM8'
BAUD_RATE = 115200

try:
    conexao_usb = serial.Serial(PORTA_COM, BAUD_RATE, timeout=0.01, write_timeout=0.01)
    print(f"Conectado ao ESP32 via USB na porta {PORTA_COM}!")
    time.sleep(2)
except Exception as e:
    print(f"Erro ao conectar na porta {PORTA_COM}: {e}")
    exit()


def joint_angle_deg(a, b, c):
    """Calcula o ângulo interno (0 a 180°) na articulação b formada pelos pontos a-b-c."""
    v1x, v1y, v1z = a.x - b.x, a.y - b.y, (a.z - b.z) * 0.5
    v2x, v2y, v2z = c.x - b.x, c.y - b.y, (c.z - b.z) * 0.5
    norm1 = math.sqrt(v1x * v1x + v1y * v1y + v1z * v1z)
    norm2 = math.sqrt(v2x * v2x + v2y * v2y + v2z * v2z)
    if norm1 < 1e-6 or norm2 < 1e-6:
        return 180.0
    cos_theta = max(-1.0, min(1.0, (v1x * v2x + v1y * v2y + v1z * v2z) / (norm1 * norm2)))
    return math.degrees(math.acos(cos_theta))


# Classe de captura de vídeo em Thread separada para latência zero
class UltraFastCamera:
    def __init__(self, src=0):
        using_msmf = True
        self.cap = cv2.VideoCapture(src, cv2.CAP_MSMF)
        if not self.cap.isOpened():
            using_msmf = False
            self.cap = cv2.VideoCapture(src, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            using_msmf = False
            self.cap = cv2.VideoCapture(src)
        if using_msmf:
            if int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)) != 640 or int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) != 480:
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        else:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
        self.ret, self.frame = self.cap.read()
        self.frame_id = 1 if self.ret else 0
        self.running = True
        self.lock = threading.Lock()
        self.thread = threading.Thread(target=self._update, daemon=True)
        self.thread.start()

    def _update(self):
        while self.running:
            ret, frame = self.cap.read()
            if ret and frame is not None:
                with self.lock:
                    self.frame = frame
                    self.ret = ret
                    self.frame_id += 1
            else:
                time.sleep(0.002)

    def read(self):
        with self.lock:
            if self.frame is not None:
                return self.ret, self.frame, self.frame_id
            return False, None, 0

    def release(self):
        self.running = False
        self.thread.join(timeout=0.5)
        self.cap.release()


mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    model_complexity=0,
    max_num_hands=2,
    min_detection_confidence=0.65,
    min_tracking_confidence=0.60
)

FINGER_JOINTS = [
    (1, 5, 6, 7, 8),    # Indicador
    (2, 9, 10, 11, 12), # Médio
    (3, 13, 14, 15, 16),# Anelar
    (4, 17, 18, 19, 20) # Mínimo
]

cam = UltraFastCamera(0)
ultimo_envio = ""
ultimo_frame_id = -1
ultimo_pulso_enviado = -999
ultimos_dedos_enviados = None
ultimo_tempo_serial = 0.0
pulso_suave = 90.0
dedos_confirmados = [1, 1, 1, 1, 1]
dedos_pendentes = [1, 1, 1, 1, 1]
fps_atual = 30.0
ultimo_tempo_frame = time.perf_counter()

_hand_lock = threading.Lock()
_hand_event = threading.Event()
_pending_rgb = None
_latest_results = None
_worker_running = True


def _hand_worker():
    global _pending_rgb, _latest_results
    while _worker_running:
        if not _hand_event.wait(timeout=0.05):
            continue
        _hand_event.clear()
        if not _worker_running:
            break
        with _hand_lock:
            rgb = _pending_rgb
            _pending_rgb = None
        if rgb is None:
            continue
        try:
            rgb.flags.writeable = False
            _latest_results = hands.process(rgb)
        except Exception:
            time.sleep(0.005)


_hand_thread = threading.Thread(target=_hand_worker, daemon=True)
_hand_thread.start()

try:
    while True:
        success, image, frame_id = cam.read()
        agora = time.perf_counter()
        if not success or image is None or (frame_id == ultimo_frame_id and (agora - ultimo_tempo_frame) < 0.030):
            time.sleep(0.002)
            continue
        ultimo_frame_id = frame_id

        dt_frame = agora - ultimo_tempo_frame
        ultimo_tempo_frame = agora
        if dt_frame > 0:
            fps_atual = (fps_atual * 0.8) + ((1.0 / dt_frame) * 0.2)

        image = cv2.flip(image, 1)
        image_small = cv2.resize(image, (320, 240), interpolation=cv2.INTER_NEAREST)
        image_small_rgb = cv2.cvtColor(image_small, cv2.COLOR_BGR2RGB)

        with _hand_lock:
            _pending_rgb = image_small_rgb
        _hand_event.set()
        results = _latest_results

        if results and results.multi_hand_landmarks:
            seen_hands = []
            for hand_landmarks in results.multi_hand_landmarks:
                lm = hand_landmarks.landmark
                palm_len = math.hypot(lm[9].x - lm[0].x, lm[9].y - lm[0].y)
                palm_wid = math.hypot(lm[17].x - lm[5].x, lm[17].y - lm[5].y)
                palm_scale = max(palm_len, palm_wid, 0.06)
                cx = sum(lm[i].x for i in (0, 5, 9, 13, 17)) / 5.0
                cy = sum(lm[i].y for i in (0, 5, 9, 13, 17)) / 5.0
                wx, wy = lm[0].x, lm[0].y
                if any(
                    math.hypot(cx - scx, cy - scy) < max(0.15, max(palm_scale, sscale) * 1.25)
                    or math.hypot(wx - swx, wy - swy) < max(0.14, max(palm_scale, sscale) * 1.15)
                    for scx, scy, swx, swy, sscale in seen_hands
                ):
                    continue
                seen_hands.append((cx, cy, wx, wy, palm_scale))

                dedos_brutos = [0, 0, 0, 0, 0]
                mp_draw.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # 1. Lógica Polegar (abdução + afastamento da palma + ângulo articular)
                dist_4_17 = math.hypot(lm[4].x - lm[17].x, lm[4].y - lm[17].y)
                dist_3_17 = math.hypot(lm[3].x - lm[17].x, lm[3].y - lm[17].y)
                dist_2_17 = math.hypot(lm[2].x - lm[17].x, lm[2].y - lm[17].y)
                dist_4_9 = math.hypot(lm[4].x - lm[9].x, lm[4].y - lm[9].y) / palm_scale
                dist_4_5 = math.hypot(lm[4].x - lm[5].x, lm[4].y - lm[5].y) / palm_scale
                thumb_ang = joint_angle_deg(lm[1], lm[2], lm[4])

                if (dist_4_17 > dist_3_17 * 1.05 and dist_4_17 > dist_2_17 * 1.04 and dist_4_9 > 0.48 and dist_4_5 > 0.36) or (thumb_ang > 138.0 and dist_4_9 > 0.58 and dist_4_17 > dist_3_17):
                    dedos_brutos[0] = 1

                # 2. Lógica Outros 4 Dedos (distância radial ao pulso + distância MCP + ângulo PIP)
                for f_idx, mcp_i, pip_i, dip_i, tip_i in FINGER_JOINTS:
                    dist_tip_w = math.hypot(lm[tip_i].x - lm[0].x, lm[tip_i].y - lm[0].y)
                    dist_dip_w = math.hypot(lm[dip_i].x - lm[0].x, lm[dip_i].y - lm[0].y)
                    dist_pip_w = math.hypot(lm[pip_i].x - lm[0].x, lm[pip_i].y - lm[0].y)
                    dist_tip_mcp = math.hypot(lm[tip_i].x - lm[mcp_i].x, lm[tip_i].y - lm[mcp_i].y)
                    dist_pip_mcp = math.hypot(lm[pip_i].x - lm[mcp_i].x, lm[pip_i].y - lm[mcp_i].y)
                    pip_ang = joint_angle_deg(lm[mcp_i], lm[pip_i], lm[tip_i])

                    if dist_tip_w > dist_pip_w * 1.04 and dist_tip_w > dist_dip_w * 0.97 and dist_tip_mcp > dist_pip_mcp * 1.14 and pip_ang > 132.0:
                        dedos_brutos[f_idx] = 1

                # Debounce rápido de 2 frames para eliminar ruído
                for i in range(5):
                    if dedos_brutos[i] == dedos_confirmados[i]:
                        dedos_pendentes[i] = dedos_confirmados[i]
                    else:
                        if dedos_pendentes[i] == dedos_brutos[i]:
                            dedos_confirmados[i] = dedos_brutos[i]
                        else:
                            dedos_pendentes[i] = dedos_brutos[i]

                # --- CÁLCULO DE ROTAÇÃO ANATÔMICA DO PULSO (PRONAÇÃO / SUPINAÇÃO 3D) ---
                v1_x = lm[9].x - lm[0].x
                v1_y = lm[9].y - lm[0].y
                v1_z = lm[9].z - lm[0].z

                v2_x = lm[17].x - lm[5].x
                v2_y = lm[17].y - lm[5].y
                v2_z = lm[17].z - lm[5].z

                nx = v1_y * v2_z - v1_z * v2_y
                ny = v1_z * v2_x - v1_x * v2_z
                nz = v1_x * v2_y - v1_y * v2_x

                rotacao_rad = math.atan2(nx, nz)
                rotacao_deg = math.degrees(rotacao_rad)

                ang_bruto = 90.0 - (rotacao_deg / 45.0) * 90.0
                ang_bruto = max(0, min(180, ang_bruto))

                pulso_suave = (pulso_suave * 0.15) + (ang_bruto * 0.85)
                angulo_pulso = int(pulso_suave)

            comando = f"{dedos_confirmados[0]},{dedos_confirmados[1]},{dedos_confirmados[2]},{dedos_confirmados[3]},{dedos_confirmados[4]},{angulo_pulso}\n"

            dedos_mudaram = (dedos_confirmados != ultimos_dedos_enviados)
            pulso_mudou = (abs(angulo_pulso - ultimo_pulso_enviado) >= 2)
            if (dedos_mudaram or pulso_mudou) and (agora - ultimo_tempo_serial >= 0.035):
                if conexao_usb.in_waiting:
                    conexao_usb.read(conexao_usb.in_waiting)
                conexao_usb.write(comando.encode())
                ultimo_envio = comando
                ultimos_dedos_enviados = list(dedos_confirmados)
                ultimo_pulso_enviado = angulo_pulso
                ultimo_tempo_serial = agora
                print(f"Enviado USB: {comando.strip()} | Rotação Palma: {int(rotacao_deg)}°")

            cv2.putText(image, f"Dedos: {dedos_confirmados}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(image, f"Pulso: {angulo_pulso} deg (Rot: {int(rotacao_deg)} deg)", (10, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        cv2.putText(image, f"FPS: {int(fps_atual)}", (image.shape[1] - 120, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 136), 2)
        cv2.imshow('Rastreamento de Mao - USB ESP32', image)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    _worker_running = False
    _hand_event.set()
    _hand_thread.join(timeout=0.5)
    hands.close()
    cam.release()
    cv2.destroyAllWindows()
    conexao_usb.close()
