import json
import os
from kivy.app import App
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.slider import Slider
from kivy.clock import Clock
from kivy.core.audio import SoundLoader

# ---------------- CAMINHO ----------------
BASE = os.path.dirname(__file__)
def caminho(p):
    return os.path.join(BASE, p)

# ---------------- SAVE ----------------
save_path = caminho("save.json")

def carregar_save():
    padrao = {"volume": 0.5, "dialogo": False}

    if os.path.exists(save_path):
        try:
            with open(save_path, "r") as f:
                data = json.load(f)

            for k in padrao:
                if k not in data:
                    data[k] = padrao[k]

            return data
        except:
            return padrao

    return padrao

def salvar_save(data):
    with open(save_path, "w") as f:
        json.dump(data, f)

save = carregar_save()

# ---------------- APP ----------------
class Game(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.estado = "menu"
        self.volume = save.get("volume", 0.5)

        # 🎵 Música
        self.musica = SoundLoader.load(caminho("Music/Music1.mp3"))
        if self.musica:
            self.musica.loop = True
            self.musica.volume = self.volume
            self.musica.play()

        # 🔊 Click
        self.click = SoundLoader.load(caminho("freesoundeffects-button-click-289742.mp3"))

        self.criar_menu()

        # diálogo
        self.dialogos = [
            "Olá treinador!",
            "Eu sou o Pikachu ⚡",
            "Você é novo por aqui né?",
            "Eu vou te ajudar!",
            "Boa sorte!"
        ]

        self.indice = 0
        self.texto = ""
        self.char = 0

        self.label = Label(font_size=26,
                           size_hint=(1,0.2),
                           pos_hint={"x":0,"y":0})

        Clock.schedule_interval(self.update, 1/60)

    # ---------------- MENU ----------------
    def criar_menu(self):
        self.clear_widgets()

        bg = Image(source=caminho("imagens/fundoMenu.png"),
                   allow_stretch=True)
        bg.disabled = True
        self.add_widget(bg)

        titulo = Image(source=caminho("imagens/NomeDoJogo.png"),
                       size_hint=(0.6,0.2),
                       pos_hint={"center_x":0.5,"top":1})
        self.add_widget(titulo)

        play = Button(text="PLAY",
                      size_hint=(0.3,0.12),
                      pos_hint={"center_x":0.5,"center_y":0.35})
        play.bind(on_press=self.start)
        self.add_widget(play)

        conf = Button(text="CONFIG",
                      size_hint=(0.3,0.12),
                      pos_hint={"center_x":0.5,"center_y":0.2})
        conf.bind(on_press=self.configurar)
        self.add_widget(conf)

    # ---------------- CONFIG ----------------
    def configurar(self, *a):
        if self.click: self.click.play()

        self.clear_widgets()

        bg = Image(source=caminho("imagens/FundoConf.png"),
                   allow_stretch=True)
        self.add_widget(bg)

        slider = Slider(min=0, max=1, value=self.volume,
                        size_hint=(0.6,0.1),
                        pos_hint={"center_x":0.5,"center_y":0.5})

        slider.bind(value=self.mudar_volume)
        self.add_widget(slider)

    def mudar_volume(self, instance, value):
        self.volume = value
        if self.musica:
            self.musica.volume = value

        save["volume"] = value
        salvar_save(save)

    # ---------------- START ----------------
    def start(self, *a):
        if self.click: self.click.play()

        self.clear_widgets()

        bg = Image(source=caminho("imagens/fundoMenu.png"),
                   allow_stretch=True)
        self.add_widget(bg)

        self.loading = Label(text="Carregando...",
                             font_size=30,
                             pos_hint={"center_x":0.5,"center_y":0.5})
        self.add_widget(self.loading)

        Clock.schedule_once(self.ir_dialogo, 2)

    # ---------------- DIALOGO ----------------
    def ir_dialogo(self, dt):
        if save.get("dialogo"):
            self.pos_dialogo()
            return

        self.clear_widgets()

        bg = Image(source=caminho("imagens/Fundo0.png"),
                   allow_stretch=True)
        self.add_widget(bg)

        self.add_widget(self.label)

        self.texto = ""
        self.char = 0
        self.indice = 0

        self.estado = "dialogo"

    def pos_dialogo(self):
        self.clear_widgets()

        bg = Image(source=caminho("imagens/Fundo0.png"),
                   allow_stretch=True)
        self.add_widget(bg)

        bola = Image(source=caminho("imagens/Pikachubola.png"),
                     size_hint=(0.2,0.2),
                     pos_hint={"x":0,"y":0})
        self.add_widget(bola)

    # ---------------- UPDATE ----------------
    def update(self, dt):
        if self.estado == "dialogo":
            if self.char < len(self.dialogos[self.indice]):
                self.texto += self.dialogos[self.indice][self.char]
                self.char += 1
                self.label.text = self.texto + "|"
            else:
                self.label.text = self.texto

    def on_touch_down(self, touch):
        if self.estado == "dialogo":
            if self.char >= len(self.dialogos[self.indice]):
                self.indice += 1
                if self.indice >= len(self.dialogos):
                    save["dialogo"] = True
                    salvar_save(save)
                    self.pos_dialogo()
                else:
                    self.texto = ""
                    self.char = 0
        return super().on_touch_down(touch)

# ---------------- APP ----------------
class MeuApp(App):
    def build(self):
        return Game()

MeuApp().run()