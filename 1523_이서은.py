import sys
import os 
import random
import subprocess 
from functools import partial  

def install(pkg):
    subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

try:
    import pandas as pd
    import requests
    from PyQt6.QtWidgets import *
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QApplication 
    
except ImportError:
    for p in ["pandas", "requests", "PyQt6"]: 
        install(p)
    
    try:
        import pandas as pd
        import requests
        from PyQt6.QtWidgets import *
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QApplication
    except ImportError as e:
        print("pip install pandas requests PyQt6 입력")
        sys.exit(1)

API = "aa5a07aee719a0b37dabc0115df1fd2b"

class R(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Moodify")
        self.setFixedSize(500, 600)
        self.setStyleSheet("background-color: #FFF;")
        
        if parent:
            pg = parent.geometry()
            x = pg.x() + (pg.width() - 500) // 2
            y = pg.y() + (pg.height() - 600) // 2
        else:
            s = QApplication.primaryScreen().geometry()
            x = (s.width() - 500) // 2
            y = (s.height() - 600) // 2
        self.move(x, y)
        
        self.i = 0   
        self.c = []  
        self.d = None 
        
        m = QVBoxLayout()
        m.setContentsMargins(30, 30, 30, 30)
        m.setSpacing(20)
        
        cb = QPushButton("✕")
        cb.setFixedSize(30, 30)
        cb.setStyleSheet("QPushButton {background-color: #E0E0E0; border: none; border-radius: 15px; font-size: 16px;} QPushButton:hover {background-color: #D0D0D0;}")
        cb.clicked.connect(self.close)
        
        cl = QHBoxLayout()
        cl.addStretch()
        cl.addWidget(cb)
        m.addLayout(cl)
        
        # 노래제목
        self.t = QLabel()
        self.t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.t.setWordWrap(True)
        self.t.setStyleSheet("font-size: 24px; font-weight: bold; color: #000; padding: 20px;")
        m.addWidget(self.t)
        
        self.a = QLabel()
        self.a.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.a.setWordWrap(True)
        self.a.setStyleSheet("font-size: 18px; color: #666; padding: 10px;")
        m.addWidget(self.a)
        
        self.mo = QLabel()
        self.mo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.mo.setStyleSheet("font-size: 16px; color: #999; padding: 5px;")
        m.addWidget(self.mo)
        
        self.nb = QPushButton("Next Song")
        self.nb.setFixedSize(150, 40)
        self.nb.setStyleSheet("QPushButton {background-color: #E0E0E0; border: none; border-radius: 5px; font-size: 14px; font-weight: bold;} QPushButton:hover {background-color: #D0D0D0;}")
        self.nb.clicked.connect(self.nx)
        m.addWidget(self.nb, alignment=Qt.AlignmentFlag.AlignCenter)
        
        m.addStretch()
        self.setLayout(m)
    
    def set(self, c, d):
        self.c = c
        self.d = d
        self.i = 0
        if self.c:
            self.display(self.c[0])
    
    # 다음노래
    def nx(self):
        if not self.c:
            return
        self.i = (self.i + 1) % len(self.c) # 리스트 순환
        self.display(self.c[self.i])
    
    # 노래정보
    def display(self, idx):
        if self.d is None or idx >= len(self.d):
            return
        r = self.d.iloc[idx]
        self.t.setText(str(r.get('title', 'Unknown')))
        self.a.setText(str(r.get('artist', 'Unknown')))


class M(QMainWindow):
    def __init__(self):
        super().__init__()
        self.d = None 
        self.r = None 
        
        self.mt = {
            'happy': (0.9, 0.7, 0.8, 0.6),
            'sad': (0.2, 0.3, 0.2, 0.3),
            'chill': (0.5, 0.4, 0.5, 0.4),
            'energetic': (0.7, 0.9, 0.9, 0.8),
            'romantic': (0.6, 0.5, 0.7, 0.4),
            'calm': (0.4, 0.3, 0.4, 0.3),
            'angry': (0.3, 0.8, 0.3, 0.9),
            'peaceful': (0.5, 0.3, 0.6, 0.2),
            'confident': (0.8, 0.7, 0.8, 0.7),
            'hopeful': (0.7, 0.6, 0.7, 0.5),
            'joyful': (0.9, 0.8, 0.9, 0.7),
            'dreamy': (0.5, 0.4, 0.6, 0.3),
            'stressed': (0.3, 0.7, 0.2, 0.8),
            'relaxed': (0.6, 0.4, 0.6, 0.3),
            'bored': (0.4, 0.4, 0.3, 0.4),
            'lonely': (0.2, 0.4, 0.2, 0.3),
        }
        
        self.init()
        self.load()
        
    def init(self):
        self.setWindowTitle("Moodify")
        self.setGeometry(100, 100, 1000, 700)
        self.setStyleSheet("background-color: #F5F5F5;")
        
        w = QWidget()
        self.setCentralWidget(w)
        
        m = QVBoxLayout()
        m.setSpacing(30)
        m.setContentsMargins(40, 30, 40, 30)
        
        tl = QLabel("Song Recommender")
        tl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tl.setStyleSheet("font-size: 31px; font-weight: bold; color: #000; padding: 20px;")
        m.addWidget(tl)
        
        # 감정
        em = ["happy", "sad", "chill", "energetic", "romantic", "calm", "angry", "peaceful", "confident", "hopeful", "joyful", "dreamy", "stressed", "relaxed", "bored", "lonely"]
        bg = QGridLayout()
        bg.setSpacing(15)
        
        for i, e in enumerate(em):
            row = i // 4
            col = i % 4
            b = QPushButton(e.capitalize())
            b.setFixedSize(180, 50)
            b.setStyleSheet("QPushButton {background-color: #E0E0E0; border: 1px solid #CCC; border-radius: 5px; font-size: 15px; font-weight: bold;} QPushButton:hover {background-color: #D0D0D0;}")
            
            # --- 수정된 부분: lambda 대신 partial 사용 ---
            # partial(함수이름, 인자) 형태로 쓰면 람다 없이 동작합니다.
            b.clicked.connect(partial(self.click, e))
            
            bg.addWidget(b, row, col)
        
        m.addLayout(bg)
        
        # 날씨
        wl = QVBoxLayout()
        wl.setSpacing(10)
        
        wi = QHBoxLayout()
        self.ci = QLineEdit()
        self.ci.setPlaceholderText("도시를 입력하세요")
        self.ci.setStyleSheet("QLineEdit {padding: 10px; font-size: 14px; border: 1px solid #CCC; border-radius: 5px; background-color: #FFF;}")
        wi.addWidget(self.ci)
        
        self.wb = QPushButton("Get Weather")
        self.wb.setStyleSheet("QPushButton {background-color: #E0E0E0; border: 1px solid #CCC; border-radius: 5px; font-size: 15px; font-weight: bold; padding: 10px 20px;} QPushButton:hover {background-color: #D0D0D0;}")
        self.wb.clicked.connect(self.weather)
        wi.addWidget(self.wb)
        
        wl.addLayout(wi)
        
        self.l = QLabel("")
        self.l.setStyleSheet("font-size: 19px; color: #666; padding: 10px;")
        self.l.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wl.addWidget(self.l)
        
        m.addLayout(wl)
        m.addStretch()
        
        w.setLayout(m)
    
    # 노래파일 
    def load(self):
        p = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), 'music_data.csv')
        

        
        try:
            self.d = pd.read_csv(p)
            req = ['title', 'artist', 'mood', 'valence', 'tempo', 'mood_index', 'loudness']
            miss = [c for c in req if c not in self.d.columns]
            
            
            for c in ['valence', 'tempo', 'mood_index', 'loudness']:
                self.d[c] = pd.to_numeric(self.d[c], errors='coerce')
            
            print(f"Loaded {len(self.d)} songs")
            
        except Exception:
            pass
    
    # 추천
    def rec(self, mood, n=10):
        if self.d is None or mood not in self.mt:
            return []

        tg = self.mt[mood] 
        cs = []
        
        for idx, row in self.d.iterrows():
            if pd.isna(row['valence']) or pd.isna(row['tempo']) or pd.isna(row['loudness']):
                continue

            dist = ((row['valence'] - tg[0]) ** 2 + (row['tempo'] - tg[1]) ** 2 + (row['mood_index'] - tg[2]) ** 2 + (row['loudness'] - tg[3]) ** 2) ** 0.5
            cs.append((idx, dist))

        cs.sort(key=lambda x: x[1])
        
        top = [idx for idx, _ in cs[:50]]
        random.shuffle(top)
        return top[:n]
    
    # 팝업창
    def show_r(self, c):
        if self.r is None or not self.r.isVisible():
            self.r = R(self)
        
        self.r.set(c, self.d)
        self.r.show()
        self.r.raise_()
        self.r.activateWindow()
    
    def click(self, mood):
        if self.d is None:
            return
        
        c = self.rec(mood, n=10)
        
        self.show_r(c)
    
    # 위치
    def detect(self):
        try:
            res = requests.get('http://ip-api.com/json/', timeout=3)
            if res.status_code == 200:
                data = res.json()
                city = data.get('city', '')
                if city:
                    print(f"Location found: {city}")
                    self.ci.setText(city)
                    self.weather(is_initial_load=True) 
                else:
                    print("IP-API failed")
            else:
                print("IP-API failed")
        except Exception as e:
            print(f"Location detection error: {e}")
    
    # 날씨
    def weather(self, is_initial_load=False): 
        city = self.ci.text().strip()

        if not city:
            return
        
        try:
            url = "http://api.openweathermap.org/data/2.5/weather"
            params = {'q': city, 'appid': API, 'units': 'metric', 'lang': 'kr'}
            
            res = requests.get(url, params=params, timeout=10)
            
            if res.status_code == 200:
                data = res.json()
                wm = data['weather'][0]['main'].lower()
                temp = data['main']['temp']
                cn = data['name']
                
                self.l.setText(f"{cn} | {wm.capitalize()} | {temp:.1f}°C")
                
                wtm = {'rain': 'sad', 'clear': 'happy', 'clouds': 'chill', 'snow': 'calm', 'drizzle': 'chill', 'thunderstorm': 'angry'}
                mood = wtm.get(wm, 'energetic')
                
                if self.d is None:
                    return
                
                c = self.rec(mood, n=10)
                if c:
                    self.show_r(c)
            else:
                print("Weather API Fail")
        
        except Exception:
            pass

def main():
    app = QApplication(sys.argv)
    window = M()
    window.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()