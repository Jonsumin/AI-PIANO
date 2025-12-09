import cv2
import mediapipe as mp
import pygame
import threading
import speech_recognition as sr
import webview
from collections import deque
import xml.etree.ElementTree as ET  #  MusicXML 파싱용 파이썬 표준 라이브러리
import time

# 1) 기본 설정

NOTE_NAMES = [
    "C3", "D3", "E3", "F3", "G3", "A3", "B3",
    "C4", "D4", "E4", "F4", "G4", "A4", "B4",
    "C5", "D5", "E5", "F5", "G5", "A5", "B5"
]

current_key = None
current_index = 0
current_piano_type = "acoustic"

# 노래 관리 변수
current_song_name = None
current_song_notes = []   # MusicXML에서 추출된 노트 리스트 저장

PIANO_TYPES = ["acoustic", "electric", "digital", "midi", "synth", "effect"]

# 음성 명령으로 부를 수 있는 곡 리스트
SONG_MAP = {
    "키스 더 레인": "kiss_the_rain",
    "kiss the rain": "kiss_the_rain",
    "해피 벌스데이": "happy_birthday",
    "생일 축하": "happy_birthday",
    "happy birthday": "happy_birthday",
    "링링": "linh_linh",
}

# 음성 명령 → 피아노 타입 매핑
VOICE_PIANO = {
    "어쿠스틱": "acoustic",
    "일렉트릭": "electric",
    "디지털": "digital",
    "미디": "midi",
    "신스": "synth",
    "이펙트": "effect"
}

#  음원 스팸 방지 (각 노트 최소 1초 딜레이)
last_play_time = {note: 0 for note in NOTE_NAMES}
MIN_DELAY = 1  # 1초 간격으로만 같은 음 재생 가능


#  MusicXML 파일에서 노트 추출 함수
def extract_notes_from_musicxml(song_name):
    notes_list = []
    file_path = "scores/" + song_name + ".musicxml"

    try:
        tree = ET.parse(file_path)
        root = tree.getroot()

        # MusicXML 내부의 모든 <note> 태그 순회
        for note_element in root.findall('.//note'):
            pitch_element = note_element.find('pitch')
            if pitch_element is not None:
                step = pitch_element.find('step').text
                octave = pitch_element.find('octave').text
                note_string = step + octave
                notes_list.append(note_string)

    except FileNotFoundError:
        print(f"[ERROR] 파일이 존재하지 않습니다: {file_path}")
    except Exception as e:
        print(f"[ERROR] : {e}")

    return notes_list


# 2) 음원 로딩

pygame.mixer.init()
sounds = {}


def load_sounds():
    for ptype in PIANO_TYPES:
        sounds[ptype] = {}
        for note in NOTE_NAMES:
            try:
                sounds[ptype][note] = pygame.mixer.Sound(f"sounds6sets/{ptype}/{note}.wav")
            except:
                print(f"[WARN] 음원 없음: {ptype}/{note}")


load_sounds()


# 음 재생 함수 (딜레이 포함)
def play_note(note):
    global current_index, current_song_notes

    # 스팸 방지 — 1초 안에 같은 음 두 번 재생 금지
    now = time.time()
    if now - last_play_time[note] < MIN_DELAY:
        return
    last_play_time[note] = now

    # 악보가 로드되어 있는 경우: "정답 체크 모드"
    if current_song_notes and current_index < len(current_song_notes):
        expected_note = current_song_notes[current_index]

        # 맞는 음을 쳤을 때
        if note == expected_note:
            print(f"✅ 정답: {note}")

            if current_piano_type in sounds and note in sounds[current_piano_type]:
                sounds[current_piano_type][note].play()

            current_index += 1
            window.evaluate_js(f"highlightNoteAtIndex({current_index})")

        # 틀렸을 때
        else:
            print(f"❌ 틀림: 입력 {note}, 정답 {expected_note}")
            if current_piano_type in sounds and note in sounds[current_piano_type]:
                sounds[current_piano_type][note].play()

    # 악보가 없을 경우: 자유 연주 모드
    else:
        if current_piano_type in sounds and note in sounds[current_piano_type]:
            sounds[current_piano_type][note].play()


# 3) 음성 인식 기능

recognizer = sr.Recognizer()     # SpeechRecognition 인식기 생성
mic = sr.Microphone()            # 기본 마이크 사용


def listen_voice(window):
    """음성 명령으로 피아노 음색/곡 변경"""
    global current_piano_type, current_index, current_song_name, current_song_notes

    print("🎤 원하는 피아노 종류 또는 노래명을 말씀하세요:")

    with mic as source:
        recognizer.adjust_for_ambient_noise(source)  # 주변 소음 보정
        audio = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(audio, language="ko-KR").lower()
        print("➡ 인식된 음성:", text)

        # 1) 피아노 종류 변경
        for k, v in VOICE_PIANO.items():
            if k in text:
                current_piano_type = v
                print(f"🎹 피아노 종류 변경됨 → {v}")
                return

        # 2) 곡 변경
        for k, v in SONG_MAP.items():
            if k in text:
                print(f"🎵 곡 로드 → {v}")

                # WebView 내 HTML 함수 호출 → OSMD로 악보 변경
                window.evaluate_js(f"setScore('{v}')")

                current_song_name = v
                current_song_notes = extract_notes_from_musicxml(v)
                print(f"🎵 악보 로드 완료: 총 {len(current_song_notes)}개 노트")

                current_index = 0

                # 첫 번째 노트 하이라이트
                if current_song_notes:
                    window.evaluate_js(f"highlightNoteAtIndex({current_index})")

                return

        print("❌ 해당하는 노래를 찾을 수 없습니다.")

    except Exception as e:
        print("❌ 음성 인식 실패:", e)


# 4) WEBVIEW 설정 (OSMD 악보 창)

window = webview.create_window("Sheet Music", "sheet.html", width=800, height=300)



# 5) Mediapipe Hands 초기화
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

FINGERS = [4, 8, 12, 16, 20]
PIP_MAP = {4: 3, 8: 6, 12: 10, 16: 14, 20: 18}

finger_pressed = {}
smooth_buffer = {i: deque(maxlen=5) for i in range(21)}


# 6) 카메라 실행 + 건반 UI + 손가락 인식

def start_camera():
    """OpenCV + Mediapipe를 이용하여 손가락 위치를 감지하고 21건반 UI 표시"""

    global current_key

    cap = cv2.VideoCapture(0)
    rows = 3
    cols = 7
    key_h = 120

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)      # 좌우 반전 (거울 모드)
        frame = cv2.resize(frame, (900, 900))

        h, w, _ = frame.shape
        key_w = w // cols
        piano_top = h - rows * key_h

        #  피아노 UI 그리기
        for r in range(rows):
            for c in range(cols):
                idx = r * 7 + c
                note = NOTE_NAMES[idx]

                x1 = c * key_w
                y1 = piano_top + r * key_h
                x2 = x1 + key_w
                y2 = y1 + key_h

                # 현재 눌린 건반은 초록색으로 강조
                if current_key == idx:
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), -1)
                else:
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 255), 2)

                cv2.putText(frame, note, (x1 + 10, y1 + 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 0), 3)

        # Mediapipe를 위한 RGB 변환
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        # 손이 검출된 경우
        if result.multi_hand_landmarks:
            for hl in result.multi_hand_landmarks:

                # 손 뼈대 랜드마크 그리기
                mp_draw.draw_landmarks(frame, hl, mp_hands.HAND_CONNECTIONS)

                for fid in FINGERS:
                    tip = hl.landmark[fid]
                    pip = hl.landmark[PIP_MAP[fid]]

                    x = int(tip.x * w)
                    y = int(tip.y * h)

                    # 피아노 영역 위에 손이 없는 경우 → 눌림 취소
                    if y < piano_top:
                        finger_pressed[fid] = False
                        continue

                    # 어느 건반을 눌렀는지 계산
                    row = min(max((y - piano_top) // key_h, 0), rows - 1)
                    col = min(max(x // key_w, 0), cols - 1)

                    idx = int(row * 7 + col)
                    note = NOTE_NAMES[idx]

                    # TIP/PIP 비교로 굽힘 판단
                    bent = tip.y > pip.y + 0.02
                    straight = tip.y < pip.y - 0.01

                    # 손가락이 처음 눌렸을 때
                    if bent and not finger_pressed.get(fid, False):
                        current_key = idx
                        play_note(note)
                        finger_pressed[fid] = True

                    # 다시 펴졌을 때 → 눌림 해제
                    elif straight:
                        finger_pressed[fid] = False

                    # 더 이상 누르지 않는다면 하이라이트 해제
                    if current_key == idx and not bent:
                        current_key = None

        cv2.imshow("AI Piano – 21 Keys", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == 27:   # ESC
            break

        if key == ord('t'):
            print("🎤 음성 인식을 시작합니다…")
            t = threading.Thread(target=listen_voice, args=(window,), daemon=True)
            t.start()

    cap.release()
    cv2.destroyAllWindows()

# 7) 프로그램 실행

webview.start(start_camera)
