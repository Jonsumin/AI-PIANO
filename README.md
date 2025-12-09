# AI Piano – 손가락 제스처 기반 가상 피아노 시스템
#팀명: SMJON(전수민, 김민준)
## 1. 프로젝트 소개
이 프로젝트는 웹캠을 통해 사용자의 손가락 움직임을 인식하여 실제 피아노처럼
21개의 음(C3~B5)을 재생하는 가상 피아노 시스템입니다.  
또한 MusicXML 악보를 불러와 OpenSheetMusicDisplay(OSMD)를 통해 시각화하고,
사용자가 올바른 음을 칠 경우 악보가 실시간으로 하이라이트됩니다.

---

## 2. 사용된 오픈소스 및 역할

### ✔ OpenCV  
- 웹캠 영상 처리  
- BGR → RGB 변환  
- 키보드 UI 렌더링  

### ✔ MediaPipe Hands  
- 21개 손가락 랜드마크 추출  
- TIP-PIP 비교를 통한 ‘눌림(press)’ 판단  
- 손가락 위치를 화면의 피아노 키에 매핑  

### ✔ Pygame  
- 21개 건반음 × 6종 음색(어쿠스틱/일렉트릭/디지털/MIDI/신스/이펙트) 재생  

### ✔ SpeechRecognition  
- 한국어 음성 명령 인식  
- 곡 변경 / 음색 변경 기능 수행  

### ✔ pywebview  
- Python과 HTML(OSMD) 간의 브릿지  
- OSMD로 렌더링된 악보 창 표시  

### ✔ OpenSheetMusicDisplay (OSMD)  
- MusicXML 악보를 HTML에서 시각화  
- Python → JS 함수 호출로 하이라이트 조정  

### ✔ Python Standard Library (xml.etree.ElementTree 등)  
- MusicXML 파싱  
- 노트 리스트 추출 및 인덱스 관리  

---

## 3. 개발 환경

- OS: Windows 10/11  
- Python 버전: 3.10.x  
- 필수 라이브러리: requirements.txt 참고  
----------------------------------------------------
필수 패키지 설치:
pip install -r requirements.txt

(opencv-python
mediapipe
pygame
SpeechRecognition
pywebview
pyaudio
)
---------------------------------------------------------------------------------------
🕹️ 10. 사용 방법 (User Guide)
 1) 프로그램 실행 방법

설치가 완료되면 아래 명령어 한 줄만 입력하면 실행됩니다:

python aipiano.py


실행 후 두 개의 창이 자동으로 열립니다:

OpenCV 창 → 카메라 + 21개 피아노 건반 표시

WebView(OSMD) → 악보(MusicXML) 표시

 2) 연주 방법 
● 1단계: 웹캠 앞에 손을 위치시키기

Mediapipe가 손가락 21개 랜드마크를 자동으로 인식합니다.

● 2단계: 손가락을 굽혀 건반 누르기

TIP(손끝)이 PIP(중간 관절)보다 아래에 있으면 눌림 으로 판단

건반이 초록색으로 반응하고 소리가 재생됩니다.

3) 음성 명령 사용 방법

AI Piano의 음성 인식 기능은 항상 켜져 있지 않습니다.
원할 때만 말할 수 있도록 T 키를 눌러 음성 모드를 켭니다.

 - T 키를 눌러 음성 인식 시작
키보드 T → 음성 명령 듣기 시작
 - T 키를 누른 후 말할 수 있는 명령:

● 피아노 종류 변경
어쿠스틱
일렉트릭
디지털
미디
신스
이펙트

● 곡 변경
키스 더 레인
해피 벌스데이
생일 축하

● 잘못 말하면?

프로그램이 자동으로 아래와 같은 메시지를 보여줍니다:

“해당 피아노 타입을 찾을 수 없습니다”

“해당 곡을 찾을 수 없습니다”

 4) 악보 기능 설명
● 악보 표시

OSMD가 MusicXML 파일을 읽어 웹뷰에 악보를 렌더링합니다.

● 자동 하이라이트

사용자가 정확한 음을 쳐야만 다음 음표가 색으로 표시됩니다.

● 음성 명령으로 악보 즉시 교체

T 키 → 곡 제목 말하기 → 새 악보 자동 로드

----This project uses several open-source libraries (OpenCV, Mediapipe, Pygame, etc...)
All dependencies retain their original licenses.
