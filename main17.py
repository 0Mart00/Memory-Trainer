from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.utils import get_color_from_hex
import json, os, random
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.colorpicker import ColorPicker
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.uix.textinput import TextInput
from kivy.uix.checkbox import CheckBox
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle, Line, Ellipse, RoundedRectangle
from kivy.core.window import Window
from kivy.lang import Builder
import math

# --- Modern, sötét téma színpaletta ---
C_BACKGROUND = get_color_from_hex("#1E1E1E")
C_WIDGET_BG = get_color_from_hex("#2D2D2D")

C_ACCENT = get_color_from_hex("#3d2c4d")
C_ACCENT_DOWN = get_color_from_hex("#2f2836")

C_TEXT = get_color_from_hex("#DDDDDD")
C_HINT_TEXT = get_color_from_hex("#AAAAAA")

# --- A színkonstansok elérhetővé tétele a .kv nyelv számára ---
Builder.load_string(f"""
#:set C_BACKGROUND {C_BACKGROUND}
#:set C_WIDGET_BG {C_WIDGET_BG}
#:set C_ACCENT {C_ACCENT}
#:set C_ACCENT_DOWN {C_ACCENT_DOWN}
#:set C_TEXT {C_TEXT}
#:set C_HINT_TEXT {C_HINT_TEXT}
""")

# --- Modern gomb stílus ---
Builder.load_string("""
<ModernButton@Button>:
    background_color: 0, 0, 0, 0
    background_normal: ''
    background_down: ''
    font_size: '16sp'
    color: C_TEXT
    canvas.before:
        Color:
            rgba: C_ACCENT_DOWN if self.state == 'down' else C_ACCENT
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [10]
""")

# Létrehozzuk a Python osztályt, hogy a Builder szabálya működjön
class ModernButton(Button):
    pass

COLOR_FILE = "sajt"
DATA_FILE = "sajt2"

HELYSZINEK = [
    "bejárati ajtó", "előszoba", "nappali", "kanapé", "TV", "könyvespolc",
    "konyha", "hűtő", "mosogató", "asztal", "szék",
    "gyerekszoba", "ágy", "játékdoboz", "piros takaró", "szekrény",
    "fürdőszoba", "mosdó", "tükör", "kád",
    "lépcső", "emeleti ablak", "ajtó", "szőnyeg", "jobb sarok", "bal sarok",
    "garázs", "műhelyasztal", "szerszámos láda", "autó", "bicikli",
    "padlásfeljáró", "függőágy", "kosár", "festmények", "képkeretek",
    "spejz", "befőttek", "konzervdobozok", "polcok", "fűszerek",
    "erkély", "virágláda", "napernyő", "hintaszék", "kávézóasztal",
    "hálószoba", "éjjeli lámpa", "komód", "gardróbszekrény", "puff",
    "dolgozószoba", "íróasztal", "irodai szék", "számítógép", "nyomtató",
    "vendégszoba", "kanapéágy", "vendégpapucs", "képeslapok", "földgömb",
    "étkező", "vitrin", "tálaló", "csillár", "étkészlet",
    "kamra", "seprű", "felmosóvödör", "porszívó", "takarítószerek",
    "háztartási helyiség", "mosógép", "szárítógép", "vasalódeszka", "vasaló",
    "terasz", "grillsütő", "kerti bútorok", "napozóágy", "medence",
    "udvar", "fűnyíró", "homokozó", "hinta", "fák",
    "kert", "virágágyás", "bokrok", "szökőkút", "tó",
    "melléképület", "szerszámos fészer", "fatároló", "kutyaól", "madáretető",
    "borospince", "hordók", "borospalackok", "pókhálók", "gyertyatartó",
    "játékterem", "biliárdasztal", "csocsóasztal", "darts tábla", "játékkonzol",
    "házi mozi szoba", "vetítővászon", "projektor", "hangfalak", "DVD gyűjtemény",
    "szauna", "dézsa", "szaunakályha", "homokóra", "illóolajok",
    "edzőterem", "futópad", "súlyzók", "bicikli", "kondigép",
    "hobby szoba", "makettek", "modellek", "ecsetek", "festékek",
    "varrószoba", "varrógép", "szövetek", "gombok", "ollók",
    "zenei szoba", "zongora", "gitár", "dobfelszerelés", "kottatartó",
    "kreatív sarok", "rajzlapok", "ceruzák", "kréták", "filctollak",
    "olvasósarok", "fotel", "lámpa", "magazinok", "újságok",
    "meditációs szoba", "jógamatrac", "füstölő", "párna", "zen könyvek",
    "növényház", "virágcserepek", "locsolókanna", "metszőolló", "palánták",
    "télikert", "rattan bútorok", "orchideák", "üvegajtó", "madárkalitka",
    "tetőterasz", "panoráma", "korlát", "napozóágy", "koktélos asztal",
    "folyosó", "képek a falon", "pad", "óraszekrény", "telefonasztal",
    "galéria", "festmények", "szobrok", "kiállítási tárgyak", "világítás",
    "lépcsőforduló", "könyvespolc", "virágállvány", "tükör", "kisasztal",
    "gyerekkönyvtár", "mesekönyvek", "plüssállatok", "színes szőnyeg", "babzsákfotel",
    "játszószoba", "építőkockák", "babaház", "rajztábla", "gyurma",
    "óvoda szoba", "színes játékok", "kis asztal", "kis székek", "gyerekrajzok",
    "iskola szoba", "tábla", "földgömb", "atlasz", "iskolatáska",
    "sport szoba", "focilabda", "kosárlabda", "teniszütő", "sportfelszerelés",
    "barkács szoba", "fűrészek", "csavarhúzók", "kalapácsok", "fúrógép",
    "fényképész stúdió", "fényképezőgép", "állvány", "reflektor", "háttérfüggöny",
    "festőműhely", "festőállvány", "paletta", "olajfesték", "vászon",
    "szobrászműhely", "agyag", "vésők", "szobrok", "minták",
    "grafikus stúdió", "grafikai tábla", "ceruzák", "monitorok", "design programok",
    "zenekari próbaterem", "erősítők", "mikrofonok", "hangszerek", "kábelek",
    "videójáték szoba", "nagy TV", "játékkonzolok", "kontrollerek", "gamer szék",
    "társasjáték szoba", "társasjátékok", "kártyajátékok", "zsetonok", "dobókockák",
    "búvárfelszerelés tároló", "palackok", "maszkok", "uszonyok", "mellények",
    "síléctároló", "sílécek", "síbakancsok", "síszemüvegek", "sísapkák",
    "kempingfelszerelés tároló", "sátor", "hálózsákok", "kulacsok", "hátizsákok",
    "horgászfelszerelés tároló", "horgászbotok", "orsók", "csalik", "etetőanyagok",
    "vadászfelszerelés tároló", "puskák", "távcső", "vadászkés", "vadászruházat",
    "irodai raktár", "dobozok", "iratok", "mappák", "számológép",
    "archívum", "régi újságok", "fotók", "filmek", "dokumentumok",
    "kincses szoba", "láda", "érmék", "ékszerek", "térképek",
    "titkos átjáró", "falitakaró", "rejtett gomb", "függöny", "polc"
]


# --- Utility Functions (outside classes) ---
def load_colors():
    if os.path.exists(COLOR_FILE):
        try:
            with open(COLOR_FILE, "r", encoding="utf-8") as f: return json.load(f)
        except json.JSONDecodeError: pass
    return {'0': "#FF0000", '1': "#FF7F00", '2': "#FFFF00", '3': "#00FF00", '4': "#00FFFF", '5': "#0000FF", '6': "#8B00FF", '7': "#FF00FF", '8': "#FFC0CB", '9': "#FFFFFF"}

def save_colors(colors_dict):
    with open(COLOR_FILE, "w", encoding="utf-8") as f: json.dump(colors_dict, f, ensure_ascii=False, indent=2)

class SzinezteziaScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.digit_colors = load_colors()
        layout = BoxLayout(orientation='vertical', padding=20, spacing=10)
        self.add_widget(layout)
        self.label = Label(text="", font_size='60sp', markup=True, color=C_TEXT)
        layout.add_widget(self.label)
        btns = BoxLayout(size_hint_y=None, height=60, spacing=10)
        gen_btn = ModernButton(text="Szám generálása", on_press=self.generate_number)
        color_btn = ModernButton(text="Színek beállítása", on_press=self.open_color_settings)
        back_btn = ModernButton(text="Vissza", on_press=self.go_back)
        btns.add_widget(gen_btn); btns.add_widget(color_btn); btns.add_widget(back_btn)
        layout.add_widget(btns)

    def go_back(self, instance): self.manager.current = "menu"
    def generate_number(self, instance):
        num = str(random.randint(0, 9999)).zfill(4)
        self.label.text = "".join([f"[color={self.digit_colors.get(d, '#FFFFFF')}]{d}[/color]" for d in num])

    def open_color_settings(self, instance):
        grid = GridLayout(cols=2, padding=10, spacing=10)
        for digit in range(10):
            digit_str = str(digit)
            btn = Button(text=f"Szín {digit_str}", background_normal='', background_color=get_color_from_hex(self.digit_colors[digit_str]), on_press=lambda inst, d=digit_str: self.open_color_picker(d))
            grid.add_widget(btn)
        popup_content = BoxLayout(orientation='vertical', padding=5, spacing=5)
        popup_content.add_widget(grid)
        close_button = ModernButton(text="Bezárás", size_hint_y=None, height=50)
        popup_content.add_widget(close_button)
        popup = Popup(title="Színek személyre szabása", content=popup_content, size_hint=(0.7, 0.8), title_color=C_TEXT, separator_color=C_ACCENT)
        close_button.bind(on_press=popup.dismiss)
        popup.open()

    def open_color_picker(self, digit):
        picker = ColorPicker(color=get_color_from_hex(self.digit_colors[digit]))
        popup_content = BoxLayout(orientation='vertical', padding=5, spacing=5)
        popup_content.add_widget(picker)
        done_button = ModernButton(text="Kész", size_hint_y=None, height=50)
        popup_content.add_widget(done_button)
        popup = Popup(title=f"{digit} színének kiválasztása", content=popup_content, size_hint=(0.8, 0.8), title_color=C_TEXT, separator_color=C_ACCENT)
        done_button.bind(on_press=popup.dismiss)
        def on_color(instance, value):
            r, g, b, a = value
            hex_color = '#{:02X}{:02X}{:02X}'.format(int(r*255), int(g*255), int(b*255))
            self.digit_colors[digit] = hex_color
            save_colors(self.digit_colors)
        picker.bind(color=on_color)
        popup.open()

# --- Mental Math képernyő ---
class MentalMathScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.digit_colors = load_colors()
        self.layout = BoxLayout(orientation='vertical', padding=20, spacing=10)
        self.layout.add_widget(Label(text="Mental Math fejben számolás", font_size='26sp', color=C_TEXT, size_hint_y=None, height=50))
        self.num_input = TextInput(hint_text="Hány számjegyű számok?", text="2", input_filter="int", size_hint_y=None, height=50, background_color=C_WIDGET_BG, foreground_color=C_TEXT, hint_text_color=C_HINT_TEXT, multiline=False)
        self.layout.add_widget(self.num_input)
        self.count_input = TextInput(hint_text="Hány feladat?", text="5", input_filter="int", size_hint_y=None, height=50, background_color=C_WIDGET_BG, foreground_color=C_TEXT, hint_text_color=C_HINT_TEXT, multiline=False)
        self.layout.add_widget(self.count_input)
        ops_layout = GridLayout(cols=3, size_hint_y=None, height=80, spacing=10)
        self.ops = {}
        for op, label in [("+","Összeadás"),("-","Kivonás"),("*","Szorzás"),("/","Osztás"),("sqrt","Gyökvonás")]:
            box = BoxLayout(orientation='horizontal')
            cb = CheckBox(active=True if op in ["+", "-"] else False, size_hint_x=0.3)
            self.ops[op] = cb
            box.add_widget(cb); box.add_widget(Label(text=label, color=C_TEXT))
            ops_layout.add_widget(box)
        self.layout.add_widget(ops_layout)
        gen_btn = ModernButton(text="Feladat generálása", size_hint_y=None, height=60)
        gen_btn.bind(on_press=self.generate_tasks)
        self.layout.add_widget(gen_btn)
        self.label = Label(text="", font_size='28sp', markup=True, color=C_TEXT)
        self.layout.add_widget(self.label)
        back_btn = ModernButton(text="⬅ Vissza", size_hint_y=None, height=60)
        back_btn.bind(on_press=self.go_back)
        self.layout.add_widget(back_btn)
        self.add_widget(self.layout)

    def go_back(self, instance): self.manager.current = "menu"
    def generate_tasks(self, instance):
        try: digits = max(1, int(self.num_input.text)); count = max(1, int(self.count_input.text))
        except ValueError: self.label.text = "[color=#FF5555]Kérlek számokat adj meg![/color]"; return
        chosen_ops = [op for op, cb in self.ops.items() if cb.active]
        if not chosen_ops: self.label.text = "[color=#FF5555]Legalább egy műveletet válassz![/color]"; return
        tasks = []
        for _ in range(count):
            op = random.choice(chosen_ops)
            num1 = random.randint(10**(digits-1), 10**digits - 1)
            num2 = random.randint(1, 10**digits - 1) if op != "sqrt" else None
            task_str = ""
            if op == "+": task_str = f"{num1} + {num2} = ?"
            elif op == "-":
                if num1 < num2: num1, num2 = num2, num1
                task_str = f"{num1} - {num2} = ?"
            elif op == "*": task_str = f"{num1} × {num2} = ?"
            elif op == "/": divisor = random.randint(1, 10**(digits-1)); num1 *= divisor; task_str = f"{num1} ÷ {divisor} = ?"
            elif op == "sqrt": base = random.randint(2, 30); num1 = base**2; task_str = f"√{num1} = ?"
            colored_task = "".join([f"[color={self.digit_colors.get(ch, '#FFFFFF')}]{ch}[/color]" if ch.isdigit() else ch for ch in task_str])
            tasks.append(colored_task)
        self.label.text = "\n".join(tasks)

class DrawArea(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.shapes = []
        self.current_color = C_TEXT
        self.mode = 'point'
        self.start_point = None
        self.temp_shape = None
        self.save_callback = None

        with self.canvas.before:
            Color(rgba=C_WIDGET_BG)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[10])
        self.bind(pos=self.update_rect, size=self.update_rect)

    def set_save_callback(self, callback):
        self.save_callback = callback

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def set_mode(self, mode):
        self.mode = mode
        self.start_point = None

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return False

        # --- ÚJ: Törlés mód logikája ---
        if self.mode == 'delete':
            # Visszafelé iterálunk, hogy a legfelső elemet töröljük
            for shape in reversed(self.shapes):
                if self.is_point_in_shape(touch.pos, shape):
                    self.shapes.remove(shape)
                    self.load_drawing(self.shapes) # Vászon frissítése
                    if self.save_callback: self.save_callback()
                    return True # Töröltünk, ne csináljunk mást
            return True

        self.start_point = touch.pos
        with self.canvas:
            Color(rgba=self.current_color)
            if self.mode == 'point':
                size = 20
                Rectangle(pos=(touch.x - size / 2, touch.y - size / 2), size=(size, size))
                self.shapes.append({
                    'type': 'point', 'color': self.current_color,
                    'pos': (touch.x, touch.y), 'size': size
                })
                self.start_point = None # Pontnál nincs húzás
                if self.save_callback: self.save_callback()
            elif self.mode == 'line':
                self.temp_shape = Line(points=[*touch.pos, *touch.pos], width=2)
            elif self.mode == 'rectangle':
                self.temp_shape = Rectangle(pos=touch.pos, size=(0, 0))
            elif self.mode == 'circle':
                self.temp_shape = Ellipse(pos=touch.pos, size=(0, 0))
            elif self.mode == 'ellipse':
                self.temp_shape = Ellipse(pos=touch.pos, size=(0, 0))
        return True

    def on_touch_move(self, touch):
        if not self.collide_point(*touch.pos) or self.start_point is None or self.temp_shape is None:
            return False

        sx, sy = self.start_point
        cx, cy = touch.pos

        if self.mode == 'line':
            self.temp_shape.points = [sx, sy, cx, cy]
        elif self.mode == 'rectangle':
            self.temp_shape.pos = (min(sx, cx), min(sy, cy))
            self.temp_shape.size = (abs(cx - sx), abs(cy - sy))
        elif self.mode == 'circle':
            radius = math.sqrt((cx - sx)**2 + (cy - sy)**2)
            self.temp_shape.pos = (sx - radius, sy - radius)
            self.temp_shape.size = (radius * 2, radius * 2)
        elif self.mode == 'ellipse':
            width, height = abs(cx - sx) * 2, abs(cy - sy) * 2
            self.temp_shape.pos = (sx - width / 2, sy - height / 2)
            self.temp_shape.size = (width, height)
        return True

    def on_touch_up(self, touch):
        if not self.collide_point(*touch.pos) or self.start_point is None:
            return False

        if self.temp_shape:
            self.canvas.remove(self.temp_shape)
            shape_data = {'type': self.mode, 'color': self.current_color}
            sx, sy = self.start_point
            ex, ey = touch.pos

            if self.mode == 'line' and (sx, sy) != (ex, ey):
                shape_data.update({'points': [sx, sy, ex, ey], 'width': 2})
                self.shapes.append(shape_data)
            elif self.mode == 'rectangle':
                size = (abs(ex - sx), abs(ey - sy))
                if size[0] > 1 and size[1] > 1:
                    shape_data.update({'pos': (min(sx, ex), min(sy, ey)), 'size': size})
                    self.shapes.append(shape_data)
            elif self.mode == 'circle':
                radius = math.sqrt((ex - sx)**2 + (ey - sy)**2)
                if radius > 1:
                    shape_data.update({'pos': (sx, sy), 'radius': radius})
                    self.shapes.append(shape_data)
            elif self.mode == 'ellipse':
                size = (abs(ex - sx) * 2, abs(ey - sy) * 2)
                if size[0] > 1 and size[1] > 1:
                    shape_data.update({'pos': (sx, sy), 'size': size})
                    self.shapes.append(shape_data)

            self.load_drawing(self.shapes)
            if self.save_callback: self.save_callback()

        self.start_point = None
        self.temp_shape = None
        return True

    # --- ÚJ: Találat-érzékelő segédfüggvény ---
    def is_point_in_shape(self, point, shape, tolerance=10):
        px, py = point
        stype = shape['type']

        if stype == 'point':
            sx, sy = shape['pos']
            size = shape['size']
            return (sx - size/2 <= px <= sx + size/2) and \
                   (sy - size/2 <= py <= sy + size/2)
        elif stype == 'rectangle':
            sx, sy = shape['pos']
            sw, sh = shape['size']
            return (sx <= px <= sx + sw) and (sy <= py <= sy + sh)
        elif stype == 'circle':
            cx, cy = shape['pos']
            radius = shape['radius']
            return math.sqrt((px - cx)**2 + (py - cy)**2) <= radius
        elif stype == 'ellipse':
            cx, cy = shape['pos']
            w, h = shape['size']
            if w == 0 or h == 0: return False
            # ((x-h)^2 / a^2) + ((y-k)^2 / b^2) <= 1
            return (((px - cx)**2) / ((w/2)**2)) + (((py - cy)**2) / ((h/2)**2)) <= 1
        elif stype == 'line':
            p1x, p1y, p2x, p2y = shape['points']
            # Bounding box check + tolerance
            in_bbox = (min(p1x, p2x) - tolerance <= px <= max(p1x, p2x) + tolerance) and \
                      (min(p1y, p2y) - tolerance <= py <= max(p1y, p2y) + tolerance)
            if not in_bbox: return False
            # Distance from point to line segment
            num = abs((p2x - p1x) * (p1y - py) - (p1x - px) * (p2y - p1y))
            den = math.sqrt((p2x - p1x)**2 + (p2y - p1y)**2)
            if den == 0: return False
            return (num / den) < tolerance
        return False


    def load_drawing(self, shapes_data):
        self.clear_canvas()
        self.shapes = list(shapes_data)
        with self.canvas:
            for shape in self.shapes:
                Color(rgba=shape['color'])
                if shape['type'] == 'point':
                    x, y = shape['pos']
                    Rectangle(pos=(x - shape['size']/2, y - shape['size']/2), size=(shape['size'], shape['size']))
                elif shape['type'] == 'line':
                    Line(points=shape.get('points', []), width=shape.get('width', 2))
                elif shape['type'] == 'rectangle':
                    Rectangle(pos=shape.get('pos', (0,0)), size=shape.get('size', (0,0)))
                elif shape['type'] == 'circle':
                    cx, cy = shape['pos']
                    radius = shape.get('radius', 0)
                    Ellipse(pos=(cx - radius, cy - radius), size=(radius*2, radius*2))
                elif shape['type'] == 'ellipse':
                    cx, cy = shape['pos']
                    width, height = shape.get('size', (0, 0))
                    Ellipse(pos=(cx - width/2, cy - height/2), size=(width, height))

    def clear_canvas(self):
        self.canvas.clear()
        #self.shapes = [] # A load_drawing már kezeli
        with self.canvas.before:
            Color(rgba=C_WIDGET_BG)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[10])
        self.update_rect()

    def open_color_picker(self):
        picker = ColorPicker(color=self.current_color)
        popup = Popup(title="Válassz rajzolási színt", content=picker, size_hint=(0.8, 0.8))
        def on_color(instance, value): self.current_color = value
        picker.bind(color=on_color)
        popup.open()

class SuggestionPopup(Popup):
    def __init__(self, callback, **kwargs):
        super().__init__(**kwargs)
        self.title = "Válassz egy helyszínt"
        self.size_hint = (0.8, 0.8)

        layout = BoxLayout(orientation='vertical', spacing=5, padding=10)
        scroll = ScrollView()
        grid = GridLayout(cols=1, size_hint_y=None, spacing=5)
        grid.bind(minimum_height=grid.setter('height'))

        for item in HELYSZINEK:
            btn = Button(text=item, size_hint_y=None, height=40)
            btn.bind(on_release=lambda btn: self.select_item(callback, btn.text))
            grid.add_widget(btn)

        scroll.add_widget(grid)
        layout.add_widget(scroll)
        self.content = layout

    def select_item(self, callback, text):
        self.dismiss()
        callback(text)

class MemoryPalaceScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.selected_places = []

        self.routes = self.load_routes()
        self.digit_colors = load_colors()
        self.main_layout = BoxLayout(orientation='horizontal', padding=10, spacing=10)
        self.add_widget(self.main_layout)

        # --- Bal oszlop (útvonalak kezelése) ---
        self.route_panel = BoxLayout(orientation='vertical', size_hint_x=0.3, padding=10, spacing=10)
        self.main_layout.add_widget(self.route_panel)
        self.route_panel.add_widget(Label(text="Útvonalak", font_size='22sp', color=C_TEXT, size_hint_y=None, height=40))
        self.route_input = TextInput(hint_text="Új útvonal neve...", size_hint_y=None, height=50, background_color=C_WIDGET_BG, foreground_color=C_TEXT, hint_text_color=C_HINT_TEXT, multiline=False)
        self.route_panel.add_widget(self.route_input)
        add_route_btn = ModernButton(text="+ Útvonal hozzáadása", size_hint_y=None, height=60, on_press=self.add_route)
        self.route_panel.add_widget(add_route_btn)
        route_scroll_view = ScrollView(bar_width=10, bar_color=C_ACCENT, scroll_type=['bars', 'content'])
        self.route_list = BoxLayout(orientation='vertical', spacing=10, size_hint_y=None)
        self.route_list.bind(minimum_height=self.route_list.setter('height'))
        route_scroll_view.add_widget(self.route_list)
        self.route_panel.add_widget(route_scroll_view)
        self.num_words_input = TextInput(hint_text="Hány szót mutasson?", text="2", input_filter="int", size_hint_y=None, height=50, background_color=C_WIDGET_BG, foreground_color=C_TEXT, hint_text_color=C_HINT_TEXT, multiline=False)
        self.route_panel.add_widget(self.num_words_input)
        train_btn = ModernButton(text="Training", size_hint_y=None, height=60, on_press=self.training)
        self.route_panel.add_widget(train_btn)
        self.words_label = Label(text="", font_size='18sp', markup=True, halign='center', valign='middle', size_hint_y=None, height=100, color=C_TEXT)
        self.route_panel.add_widget(self.words_label)

        back_btn = ModernButton(text="⬅ Vissza", size_hint_y=None, height=60, on_press=lambda x: setattr(self.manager, "current", "menu"))
        self.route_panel.add_widget(back_btn)

        btn_suggestion = Button(text="Helyszín ajánló", size_hint=(1, None), height=50)
        btn_suggestion.bind(on_release=self.open_suggestion_popup)
        self.route_panel.add_widget(btn_suggestion)
        self.place_label = Label(text="Kiválasztott helyek:\n", size_hint=(1, None), height=100)
        self.route_panel.add_widget(self.place_label)

        # --- Középső oszlop (helyek kezelése) ---
        self.places_panel = BoxLayout(orientation='vertical', size_hint_x=0.3, padding=10, spacing=10)
        self.main_layout.add_widget(self.places_panel)
        self.places_panel.add_widget(Label(text="Helyek", font_size='22sp', color=C_TEXT, size_hint_y=None, height=40))
        self.current_route_name_label = Label(text="Nincs útvonal", font_size='18sp', color=C_TEXT, size_hint_y=None, height=30)
        self.places_panel.add_widget(self.current_route_name_label)
        self.place_input = TextInput(hint_text="Új hely...", size_hint_y=None, height=50, background_color=C_WIDGET_BG, foreground_color=C_TEXT, hint_text_color=C_HINT_TEXT, multiline=False)
        self.place_input.bind(on_text_validate=self.add_place_from_input)
        self.places_panel.add_widget(self.place_input)
        add_place_btn = ModernButton(text="+ Hely hozzáadása", size_hint_y=None, height=60, on_press=self.add_place_from_input)
        self.places_panel.add_widget(add_place_btn)
        self.places_list_scroll = ScrollView(bar_width=10, bar_color=C_ACCENT, scroll_type=['bars', 'content'])
        self.places_list_layout = BoxLayout(orientation='vertical', spacing=5, size_hint_y=None)
        self.places_list_layout.bind(minimum_height=self.places_list_layout.setter('height'))
        self.places_list_scroll.add_widget(self.places_list_layout)
        self.places_panel.add_widget(self.places_list_scroll)
        self.places_panel.opacity = 0
        self.places_panel.disabled = True

        # --- Jobb oldali oszlop (rajzfelület) ---
        self.draw_panel = BoxLayout(orientation='vertical', size_hint_x=0.4, padding=10, spacing=10)
        self.main_layout.add_widget(self.draw_panel)
        self.draw_panel.add_widget(Label(text="Vizuális térkép", font_size='22sp', color=C_TEXT, size_hint_y=None, height=40))

        # Rajzolási mód gombok
        draw_mode_layout = GridLayout(cols=3, size_hint_y=None, height=80, spacing=5) # Magasság növelve
        modes = [('Pont', 'point'), ('Vonal', 'line'), ('Kör', 'circle'),
                ('Ellipszis', 'ellipse'), ('Négyzet', 'rectangle'),
                ('Törlés', 'delete')] # --- ÚJ: Törlés gomb ---
        for text, mode in modes:
            btn = ModernButton(text=text, size_hint_y=None, height=30) # Gombok magassága
            btn.bind(on_press=lambda inst, m=mode: self.set_draw_mode(m))
            draw_mode_layout.add_widget(btn)
        self.draw_panel.add_widget(draw_mode_layout)

        self.draw_area = DrawArea()
        self.draw_area.set_save_callback(self.save_current_drawing)
        self.draw_panel.add_widget(self.draw_area)

        # Rajzolási eszközök
        tools_layout = BoxLayout(size_hint_y=None, height=50, spacing=10)
        color_btn = ModernButton(text="Szín választás", size_hint_x=0.5, on_press=lambda x: self.draw_area.open_color_picker())
        clear_btn = ModernButton(text="Rajz törlése", size_hint_x=0.5, on_press=self.clear_and_save_drawing)
        tools_layout.add_widget(color_btn)
        tools_layout.add_widget(clear_btn)
        self.draw_panel.add_widget(tools_layout)

        export_layout = BoxLayout(size_hint_y=None, height=50, spacing=10)
        self.drawing_filename_input = TextInput(hint_text="Fájlnév...", background_color=C_WIDGET_BG, foreground_color=C_TEXT, hint_text_color=C_HINT_TEXT, multiline=False)
        export_layout.add_widget(self.drawing_filename_input)
        export_btn = ModernButton(text="Mentés képként", size_hint_x=0.6, on_press=self.export_drawing_as_png)
        export_layout.add_widget(export_btn)
        self.draw_panel.add_widget(export_layout)

        self.selected_route_index = None
        self.update_route_list()


    def set_draw_mode(self, mode):
        """Beállítja a rajzolási módot"""
        self.draw_area.set_mode(mode)

    def open_suggestion_popup(self, *args):
        def on_item_selected(item):
            if self.selected_route_index is None:
                return
            current_route = self.routes[self.selected_route_index]
            if item not in current_route["places"]:
                current_route["places"].append(item)
                self.save_routes()
                self.update_places_list_panel()
                self.update_route_list()
            else:
                self.show_popup("Hiba", "Ez a hely már létezik az útvonalon!")

        popup = SuggestionPopup(callback=on_item_selected)
        popup.open()

    def update_place_label(self):
        text = "Kiválasztott helyek:\n" + "\n".join(f"• {place}" for place in self.selected_places)
        self.place_label.text = text

    def add_route(self, instance):
        name = self.route_input.text.strip()
        if not name:
            return
        if any(r["name"] == name for r in self.routes):
            self.show_popup("Hiba", "Ilyen nevű útvonal már létezik!")
            return
        new_route = {"name": name, "words": [], "places": [], "drawing_shapes": []}
        self.routes.append(new_route)
        self.route_input.text = ""
        self.save_routes()
        self.update_route_list()
        self.select_route(len(self.routes) - 1)

    def confirm_delete_route(self, route_index):
        route_name = self.routes[route_index]['name']
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        message = Label(text=f"Biztosan törlöd a '{route_name}' útvonalat?\nMinden hely és a rajz is elvész.", color=C_TEXT)
        content.add_widget(message)
        buttons = BoxLayout(size_hint_y=None, height=50, spacing=10)
        yes_btn = ModernButton(text="Igen, törlés")
        no_btn = ModernButton(text="Mégse")
        buttons.add_widget(yes_btn)
        buttons.add_widget(no_btn)
        content.add_widget(buttons)
        popup = Popup(title="Törlés megerősítése", content=content, size_hint=(0.7, 0.4), title_color=C_TEXT, separator_color=C_ACCENT)

        def delete_action(instance):
            self.delete_route(route_index)
            popup.dismiss()

        yes_btn.bind(on_press=delete_action)
        no_btn.bind(on_press=popup.dismiss)
        popup.open()

    def delete_route(self, route_index):
        if 0 <= route_index < len(self.routes):
            self.routes.pop(route_index)
            self.save_routes()
            self.selected_route_index = None
            self.update_route_list()
            self.update_places_list_panel()
            self.draw_area.clear_canvas()
            self.drawing_filename_input.text = ""
            self.places_panel.opacity = 0
            self.places_panel.disabled = True

    def add_place_from_input(self, instance):
        if self.selected_route_index is None:
            return
        place_name = self.place_input.text.strip()
        if not place_name:
            return
        current_route = self.routes[self.selected_route_index]
        if place_name in current_route["places"]:
            self.show_popup("Hiba", "Ez a hely már létezik!")
            return
        current_route["places"].append(place_name)
        self.place_input.text = ""
        self.save_routes()
        self.update_places_list_panel()
        self.update_route_list()

    def remove_place(self, place_name):
        if self.selected_route_index is None:
            return
        current_route = self.routes[self.selected_route_index]
        if place_name in current_route["places"]:
            current_route["places"].remove(place_name)
            self.save_routes()
            self.update_places_list_panel()
            self.update_route_list()

    def update_places_list_panel(self):
        self.places_list_layout.clear_widgets()
        if self.selected_route_index is not None:
            route = self.routes[self.selected_route_index]
            self.current_route_name_label.text = f"Útvonal: {route['name']}"
            for place in route["places"]:
                item_layout = BoxLayout(size_hint_y=None, height=40, spacing=5)
                item_layout.add_widget(Label(text=place, halign='left', valign='middle', color=C_TEXT, text_size=(self.places_list_layout.width * 0.7, None)))
                remove_btn = ModernButton(text="X", size_hint_x=0.2, on_press=lambda x, p=place: self.remove_place(p))
                item_layout.add_widget(remove_btn)
                self.places_list_layout.add_widget(item_layout)
        else:
            self.current_route_name_label.text = "Nincs útvonal"

    def update_route_list(self):
        self.route_list.clear_widgets()
        self.route_buttons = []
        for i, route in enumerate(self.routes):
            list_item = BoxLayout(orientation='vertical', spacing=2, size_hint_y=None, height=120)
            route_name_layout = BoxLayout(size_hint_y=None, height=50)
            btn = ModernButton(text=route["name"], size_hint_x=0.85, halign='left', padding_x=10)
            btn.bind(on_press=lambda inst, idx=i: self.select_route(idx))
            delete_btn = ModernButton(text="X", size_hint_x=0.15, on_press=lambda inst, idx=i: self.confirm_delete_route(idx))
            route_name_layout.add_widget(btn)
            route_name_layout.add_widget(delete_btn)
            list_item.add_widget(route_name_layout)

            if route.get("places"):
                places_label = Label(text="Helyek: " + ", ".join(route["places"]), size_hint_y=None, height=30, color=C_HINT_TEXT, font_size='14sp', valign='top', halign='left', text_size=(self.route_list.width * 0.9, None))
                list_item.add_widget(places_label)

            if route.get("words"):
                words_label = Label(text="Szavak: " + ", ".join(route["words"]), size_hint_y=None, height=30, color=C_HINT_TEXT, font_size='14sp', valign='top', halign='left', text_size=(self.route_list.width * 0.9, None))
                list_item.add_widget(words_label)

            self.route_list.add_widget(list_item)
            self.route_buttons.append(btn)

    def select_route(self, idx):
        if not (0 <= idx < len(self.routes)):
            return
        self.selected_route_index = idx
        route_data = self.routes[idx]
        drawing_shapes = route_data.get("drawing_shapes", [])
        self.draw_area.load_drawing(drawing_shapes)
        self.drawing_filename_input.text = route_data.get("name", "").replace(" ", "_")
        self.update_places_list_panel()
        self.places_panel.opacity = 1
        self.places_panel.disabled = False

    def save_current_drawing(self):
        if self.selected_route_index is not None:
            shapes_to_save = []
            for shape in self.draw_area.shapes:
                shape_copy = shape.copy()
                if 'color' in shape_copy:
                    shape_copy['color'] = list(shape_copy['color'])
                shapes_to_save.append(shape_copy)

            self.routes[self.selected_route_index]["drawing_shapes"] = shapes_to_save
            self.save_routes()

    def clear_and_save_drawing(self, instance):
        self.draw_area.clear_canvas()
        self.draw_area.shapes = [] # Biztos, ami biztos
        self.save_current_drawing()

    def export_drawing_as_png(self, instance):
        filename = self.drawing_filename_input.text.strip()
        if not filename:
            self.show_popup("Hiba", "Kérlek, adj meg egy fájlnevet!")
            return
        if not filename.lower().endswith(".png"):
            filename += ".png"
        try:
            self.draw_area.export_to_png(filename)
            self.show_popup("Siker", f"Rajz elmentve:\n{filename}")
        except Exception as e:
            self.show_popup("Hiba a mentés során", str(e))

    def save_routes(self):
        routes_to_save = []
        for route in self.routes:
            route_copy = route.copy()
            if 'drawing_shapes' in route_copy:
                shapes_converted = []
                for shape in route_copy['drawing_shapes']:
                    shape_copy = shape.copy()
                    if 'color' in shape_copy:
                        shape_copy['color'] = list(shape_copy['color'])
                    shapes_converted.append(shape_copy)
                route_copy['drawing_shapes'] = shapes_converted
            routes_to_save.append(route_copy)

        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(routes_to_save, f, ensure_ascii=False, indent=2)

    def load_routes(self):
        if not os.path.exists(DATA_FILE):
            return []
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
            if not content:
                return []
            routes = json.loads(content)
            for i in range(len(routes)):
                if isinstance(routes[i], str):
                    routes[i] = {"name": routes[i], "words": [], "places": [], "drawing_shapes": []}
                if "drawing_shapes" not in routes[i]:
                    routes[i]["drawing_shapes"] = []
                else:
                    for shape in routes[i]["drawing_shapes"]:
                        if 'color' in shape:
                            shape['color'] = tuple(shape['color'])
            return routes
        except (json.JSONDecodeError, IOError):
            return []

    def training(self, instance):
        if self.selected_route_index is None:
            self.show_popup("Hiba", "Előbb válassz ki egy útvonalat!")
            return
        words_list_path = "words_alpha.txt"
        default_words = ["asztal", "fa", "ház", "kulcs", "tenger", "autó", "madár", "óra", "csillag", "hegy"]
        words = default_words
        if os.path.exists(words_list_path):
            try:
                with open(words_list_path, "r", encoding="utf-8") as f:
                    words = [line.strip() for line in f if line.strip()]
            except Exception as e:
                print(f"Hiba a szavak beolvasásakor: {e}")
        try:
            num_words = max(1, int(self.num_words_input.text))
        except ValueError:
            num_words = 2
        chosen = random.sample(words, min(num_words, len(words)))
        self.routes[self.selected_route_index]["words"] = chosen
        self.save_routes()
        self.update_route_list()
        self.select_route(self.selected_route_index)
        colored_words = ["".join([f"[color={self.digit_colors.get(ch, '#FFFFFF')}]{ch}[/color]" if ch.isdigit() else ch for ch in word]) for word in chosen]
        self.words_label.text = "Gyakorló szavak:\n" + ", ".join(colored_words)

    def show_popup(self, title, text):
        content = BoxLayout(orientation='vertical', padding=10)
        content.add_widget(Label(text=text, color=C_TEXT))
        close_btn = ModernButton(text="OK", size_hint_y=None, height=50)
        content.add_widget(BoxLayout(size_hint_y=None, height=10))
        content.add_widget(close_btn)
        popup = Popup(title=title, content=content, size_hint=(0.6, 0.4), title_color=C_TEXT, separator_color=C_ACCENT)
        close_btn.bind(on_press=popup.dismiss)
        popup.open()
# --- Ezt a két új osztályt másold be a kódodba ---

# --- EZT A KÉT OSZTÁLYT CSERÉLD LE A KÓDODBAN ---
# --- EZT AZ EGY OSZTÁLYT CSERÉLD LE TELJESEN ---

# --- KIZÁRÓLAG EZT AZ EGY OSZTÁLYT CSERÉLD LE ERRE A VERZIÓRA ---

# --- EZT AZ EGY OSZTÁLYT CSERÉLD LE TELJESEN A KÓDODBAN ---

# --- KÉRLEK, CSERÉLD LE EZT AZ OSZTÁLYT, ÉS FŐKÉNT ELLENŐRIZD AZ init METÓDUSODAT MÁSHOL! ---

# ... (a többi kódod) ...

# ... (a RouteDisplayWidget osztály definíciója változatlan) ...

class RouteDisplayWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.route_colors = [
            get_color_from_hex("#1abc9c"), get_color_from_hex("#3498db"),
            get_color_from_hex("#9b59b6"), get_color_from_hex("#e91e63"),
            get_color_from_hex("#f1c40f"), get_color_from_hex("#e67e22"),
            get_color_from_hex("#e74c3c"), get_color_from_hex("#ecf0f1"),
        ]

        with self.canvas.before:
            Color(rgba=C_WIDGET_BG)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[10])
        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def draw_route(self, nodes, edges):
        # EZ A KÉT SOR GARANTÁLJA A RAJZTERÜLET TISZTÍTÁSÁT:
        # A képernyő reset miatt technikailag ez már nem annyira kritikus,
        # de jó gyakorlat, és biztosítja a tisztaságot, ha mégis módosítunk később.
        self.canvas.after.clear()  
        self.clear_widgets()      

        if not nodes or not self.width or not self.height:
            return

        padding = 100
        node_positions = {}
        for node_text in nodes:
            x = random.uniform(self.x + padding, self.x + self.width - padding)
            y = random.uniform(self.y + padding, self.y + self.height - padding)
            node_positions[node_text] = (x, y)

        with self.canvas.after:
            for start_node, end_node in edges:
                if start_node in node_positions and end_node in node_positions:
                    Color(rgba=random.choice(self.route_colors))
                    p1 = node_positions[start_node]
                    p2 = node_positions[end_node]
                    Line(points=[p1[0], p1[1], p2[0], p2[1]], width=1.8)

            for node_text, pos in node_positions.items():
                Color(rgba=C_TEXT)
                d = 12
                Ellipse(pos=(pos[0] - d/2, pos[1] - d/2), size=(d, d))
                
                label = Label(
                    text=node_text,
                    font_size='15sp',
                    color=C_TEXT,
                    size_hint=(None, None),
                    pos=(pos[0] + 10, pos[1] - 15)
                )
                label.texture_update()
                label.size = label.texture_size
                self.add_widget(label)
# ... (a RandomRouteScreen utáni többi kódod) ...

class RandomRouteScreen(Screen):
    # Az __init__ metódus most fogadja az initial_edge_count-ot
    def __init__(self, initial_edge_count="15", **kwargs): 
        super().__init__(**kwargs)
        self.main_layout = BoxLayout(orientation='horizontal', padding=10, spacing=10)
        
        # --- Bal oldali vezérlőpanel ---
        control_panel = BoxLayout(orientation='vertical', size_hint_x=0.3, padding=10, spacing=10)
        control_panel.add_widget(Label(text="Véletlen Útvonal", font_size='22sp', color=C_TEXT, size_hint_y=None, height=40))
        
        self.num_input = TextInput(
            hint_text="Kapcsolatok száma (pl. 15)",
            text=initial_edge_count, # Az átadott értéket használja
            input_filter="int",
            size_hint_y=None, height=50, background_color=C_WIDGET_BG,
            foreground_color=C_TEXT, hint_text_color=C_HINT_TEXT, multiline=False
        )
        control_panel.add_widget(self.num_input)
        
        generate_btn = ModernButton(text="Generálás", size_hint_y=None, height=60)
        # EZ A KULCSFONTOSSÁGÚ SOR: A gomb most a reset_self_screen metódust hívja!
        generate_btn.bind(on_press=self.reset_self_screen)
        control_panel.add_widget(generate_btn)

        # --- Mentés funkció ---
        control_panel.add_widget(Label(text="Mentés képként", font_size='18sp', color=C_HINT_TEXT, size_hint_y=None, height=30))
        self.filename_input = TextInput(hint_text="fajlnev.png", text="utvonal.png", size_hint_y=None, height=50, background_color=C_WIDGET_BG, foreground_color=C_TEXT, hint_text_color=C_HINT_TEXT, multiline=False)
        control_panel.add_widget(self.filename_input)
        
        save_btn = ModernButton(text="Mentés", size_hint_y=None, height=60)
        save_btn.bind(on_press=self.export_as_png)
        control_panel.add_widget(save_btn)

        control_panel.add_widget(Widget()) # Térkitöltő

        back_btn = ModernButton(text="⬅ Vissza a menübe", size_hint_y=None, height=60)
        back_btn.bind(on_press=lambda x: setattr(self.manager, "current", "menu"))
        control_panel.add_widget(back_btn)
        
        # --- Jobb oldali megjelenítő ---
        self.route_display = RouteDisplayWidget()
        
        self.main_layout.add_widget(control_panel)
        self.main_layout.add_widget(self.route_display)
        self.add_widget(self.main_layout)

        # Az első generálás a képernyő betöltésekor
        # Fontos: meghívjuk az "igazi" generáló logikát, nem a reset_self_screen-t
        Clock.schedule_once(lambda dt: self.generate_and_draw_route_logic(), 0) 

    def reset_self_screen(self, instance):
        """
        Ez a metódus meghívja a MainApp reset funkcióját, ami újraépíti ezt a képernyőt.
        Átadja az aktuális beviteli mező értékét, hogy az új képernyő azt használhassa.
        """
        current_edge_count = self.num_input.text
        App.get_running_app().reset_random_route_screen(initial_edge_count=current_edge_count)

    def generate_and_draw_route_logic(self): # Az "igazi" generáló logika, amit a képernyő inicializálásakor hívunk
        """Generál egy gráfot (csomópontok és élek) és kirajzoltatja."""
        try:
            edge_count = int(self.num_input.text)
            if edge_count < 1: 
                self.show_popup("Hiba", "Legalább 1 kapcsolatot adj meg!")
                return
        except ValueError:
            self.show_popup("Hiba", "Érvénytelen szám a kapcsolatokhoz.")
            return

        nodes = set()
        edges = []
        active_nodes = []

        if not HELYSZINEK: 
            self.show_popup("Hiba", "Nincsenek helyszínek definiálva!")
            return

        start_node = random.choice(HELYSZINEK)
        nodes.add(start_node)
        active_nodes.append(start_node)

        while len(edges) < edge_count:
            if not active_nodes: break 
            
            weights = [i + 1 for i in range(len(active_nodes))]
            source_node = random.choices(active_nodes, weights=weights, k=1)[0]
            
            target_node = random.choice(HELYSZINEK)

            if source_node != target_node and (source_node, target_node) not in edges and (target_node, source_node) not in edges:
                edges.append((source_node, target_node))
                
                if target_node not in nodes:
                    nodes.add(target_node)
                    active_nodes.append(target_node)

        self.route_display.draw_route(nodes, edges)

    def export_as_png(self, instance):
        """Elmenti a rajzterület tartalmát egy PNG képfájlba."""
        filename = self.filename_input.text.strip()
        if not filename:
            self.show_popup("Hiba", "Kérlek, adj meg egy fájlnevet!")
            return
        if not filename.lower().endswith(".png"):
            filename += ".png"
        
        try:
            original_color = self.route_display.canvas.before.get_group('default')[0].rgba
            self.route_display.canvas.before.get_group('default')[0].rgba = (0, 0, 0, 0)
            
            self.route_display.export_to_png(filename)
            
            self.route_display.canvas.before.get_group('default')[0].rgba = original_color
            self.show_popup("Siker", f"Az útvonal elmentve:\n{filename}")
        except Exception as e:
            self.show_popup("Hiba a mentés során", str(e))

    def show_popup(self, title, text):
        content = BoxLayout(orientation='vertical', padding=10)
        content.add_widget(Label(text=text, color=C_TEXT))
        close_btn = ModernButton(text="OK", size_hint_y=None, height=50)
        content.add_widget(BoxLayout(size_hint_y=None, height=10))
        content.add_widget(close_btn)
        popup = Popup(title=title, content=content, size_hint=(0.6, 0.4), title_color=C_TEXT, separator_color=C_ACCENT)
        close_btn.bind(on_press=popup.dismiss)
        popup.open()

        
class MenuScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=40, spacing=20)
        title = Label(text="Mentális Fejlesztő", font_size='40sp', color=C_TEXT)
        btn_math = ModernButton(text="Mental Math", on_press=lambda x: setattr(self.manager, "current", "mental"))
        btn_szin = ModernButton(text="Színeztézia", on_press=lambda x: setattr(self.manager, "current", "szineztezia"))
        btn_memory = ModernButton(text="Memory Palace", on_press=lambda x: setattr(self.manager, "current", "memory"))
        btn_random_route = ModernButton(text="Véletlen Útvonal", on_press=lambda x: setattr(self.manager, "current", "random_route"))


        layout.add_widget(title); layout.add_widget(btn_math); layout.add_widget(btn_szin); layout.add_widget(btn_memory); layout.add_widget(btn_random_route)
        

        self.add_widget(layout)

# --- App ---
# ... (a többi kódod, beleértve a HELYSZINEK listát, ModernButton definíciót stb., változatlan) ...

# --- App ---
class MainApp(App):
    def build(self):
        Window.clearcolor = C_BACKGROUND
        sm = ScreenManager(transition=FadeTransition())
        sm.add_widget(MenuScreen(name="menu"))
        sm.add_widget(MentalMathScreen(name="mental"))
        sm.add_widget(SzinezteziaScreen(name="szineztezia"))
        sm.add_widget(MemoryPalaceScreen(name="memory"))
        
        # Az első alkalommal is átadjuk az initial_edge_count-ot
        sm.add_widget(RandomRouteScreen(name="random_route", initial_edge_count="15")) 
        
        return sm

    def reset_random_route_screen(self, initial_edge_count="15"):
        """
        Eltávolítja a 'random_route' képernyőt, és hozzáad egy teljesen újat.
        Ezzel minden tartalma (widgetek és rajzok) garantáltan törlődik.
        """
        app_sm = self.root # A ScreenManager példánya
        
        # Ha létezik a képernyő, eltávolítjuk
        if app_sm.has_screen("random_route"):
            old_screen = app_sm.get_screen("random_route")
            app_sm.remove_widget(old_screen)
        
        # Létrehozunk egy teljesen új RandomRouteScreen példányt
        new_random_route_screen = RandomRouteScreen(name="random_route", initial_edge_count=initial_edge_count)
        app_sm.add_widget(new_random_route_screen)
        
        # Átváltunk az újra létrehozott képernyőre
        app_sm.current = "random_route"

# ... (a RouteDisplayWidget osztály definíciója változatlan marad, alább találod) ...

if __name__ == "__main__":
    MainApp().run()