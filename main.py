from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle
from kivy.uix.image import Image
import random


# --- Clase base con fondo celeste ---
class BaseScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Fondo con imagen JPG
        self.bg = Rectangle(source='fondo.jpg', size=self.size, pos=self.pos)
        with self.canvas.before:
            self.canvas.before.add(self.bg)
        self.bind(size=self.update_bg, pos=self.update_bg)

    def update_bg(self, *args):
        self.bg.size = self.size
        self.bg.pos = self.pos


# --- Pantalla del menú principal ---
class MenuScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(orientation='vertical', padding=50, spacing=25)

        title = Label(text="~ JUEGO DE PATRONES ~", font_size=45, color=(0.2, 0.4, 0.8, 1))
        subtitle = Label(text="¡Poné a prueba tu memoria visual!\nHecho por: Dante Valentín Samacoits",
                         font_size=22, color=(0.2, 0.4, 0.7, 1))

        start_btn = Button(text=" Empezar ", font_size=32, size_hint=(1, 0.25),
                           background_color=[0.3, 0.6, 1, 1])
        start_btn.bind(on_press=self.start_game)

        howto_btn = Button(text="¿Cómo jugar?", font_size=26, size_hint=(1, 0.2),
                           background_color=[0.5, 0.75, 1, 1])
        howto_btn.bind(on_press=self.show_instructions)

        layout.add_widget(title)
        layout.add_widget(subtitle)
        layout.add_widget(start_btn)
        layout.add_widget(howto_btn)

        self.add_widget(layout)

    def start_game(self, *args):
        self.manager.current = 'game'
        self.manager.get_screen('game').start_game()

    def show_instructions(self, *args):
        self.manager.current = 'instructions'


# --- Pantalla de instrucciones ---
class InstructionScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(orientation='vertical', padding=40, spacing=20)

        title = Label(text="¿Cómo jugar?", font_size=40, color=(0.2, 0.4, 0.8, 1))
        instructions = Label(
            text=(
                "1 Tocá 'Empezar' para comenzar.\n\n"
                "2 Mirá atentamente los cuadros que se iluminan: ese es el patrón.\n\n"
                "3 Repetí el patrón tocando los cuadros en el mismo orden.\n\n"
                "4 Cada nivel agrega un nuevo cuadro. ¡Intentá llegar lo más lejos posible!\n\n"
                "~ Si te equivocás, podés volver a intentarlo desde el menú."
            ),
            font_size=22,
            color=(0.1, 0.2, 0.5, 1)
        )

        back_btn = Button(text="Volver al menú", font_size=26, size_hint=(1, 0.25),
                          background_color=[0.3, 0.6, 1, 1])
        back_btn.bind(on_press=self.go_back)

        layout.add_widget(title)
        layout.add_widget(instructions)
        layout.add_widget(back_btn)

        self.add_widget(layout)

    def go_back(self, *args):
        self.manager.current = 'menu'


# --- Pantalla del juego ---
class GameScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Layout principal: texto arriba + tablero abajo
        main_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        # Encabezado con nivel y texto guía
        header_layout = BoxLayout(orientation='vertical', size_hint=(1, 0.2), padding=10, spacing=5)
        self.level_label = Label(text="Nivel: 1", font_size=32, color=(0.3, 0.6, 1, 1))
        self.info_label = Label(text="Observá el patrón...", font_size=22, color=(0.3, 0.6, 1, 1))
        header_layout.add_widget(self.level_label)
        header_layout.add_widget(self.info_label)

        # Grilla del tablero (5x5)
        self.grid = GridLayout(cols=5, rows=5, spacing=5, padding=10, size_hint=(1, 0.8))

        main_layout.add_widget(header_layout)
        main_layout.add_widget(self.grid)
        self.add_widget(main_layout)

        # Configuración del juego
        self.buttons = []
        self.pattern = []
        self.user_pattern = []
        self.waiting_input = False
        self.level = 1
        self.max_level = 1  # 🔹 Registro del nivel máximo

        # Crear botones (25 iguales)
        for i in range(25):
            btn = Button(background_color=[0.6, 0.8, 1, 1])
            btn.bind(on_press=self.on_button_press)
            self.grid.add_widget(btn)
            self.buttons.append(btn)

    def start_game(self):
        """Reinicia el juego desde nivel 1 y agrega un pequeño delay antes de comenzar."""
        self.pattern = []
        self.level = 1
        self.level_label.text = f"Nivel: {self.level}"
        self.info_label.text = "Preparate..."
        Clock.schedule_once(lambda dt: self.next_round(), 1.0)  # 🔹 delay de 1 segundo

    def next_round(self):
        """Inicia una nueva ronda mostrando el patrón."""
        self.user_pattern = []
        self.pattern.append(random.randint(0, 24))
        self.level_label.text = f"Nivel: {self.level}"
        self.info_label.text = "Observá el patrón..."
        Clock.schedule_once(lambda dt: self.show_pattern(0), 0.5)

    def show_pattern(self, index):
        """Muestra visualmente la secuencia del patrón."""
        if index < len(self.pattern):
            btn = self.buttons[self.pattern[index]]
            original = btn.background_color
            btn.background_color = [1, 1, 1, 1]  # iluminar
            Clock.schedule_once(lambda dt: self.reset_button(btn, original, index), 0.4)
        else:
            self.waiting_input = True
            self.info_label.text = "¡Tu turno! Repetí la secuencia"

    def reset_button(self, btn, original, index):
        btn.background_color = original
        Clock.schedule_once(lambda dt: self.show_pattern(index + 1), 0.3)

    def on_button_press(self, instance):
        """Controla los toques del jugador y valida el patrón."""
        if not self.waiting_input:
            return

        index = self.buttons.index(instance)
        self.user_pattern.append(index)

        # Pequeño destello visual al presionar
        original = instance.background_color
        instance.background_color = [1, 1, 1, 1]
        Clock.schedule_once(lambda dt: setattr(instance, 'background_color', original), 0.2)

        # Verificar si coincide con el patrón
        if self.user_pattern == self.pattern[:len(self.user_pattern)]:
            # Si completó correctamente el patrón
            if len(self.user_pattern) == len(self.pattern):
                self.waiting_input = False
                self.level += 1
                self.level_label.text = f"Nivel: {self.level}"
                self.info_label.text = "¡Muy bien! Próximo nivel..."
                Clock.schedule_once(lambda dt: self.next_round(), 1.0)
        else:
            # Si se equivoca
            self.waiting_input = False
            self.info_label.text = "¡Oh no! Te equivocaste"
            Clock.schedule_once(lambda dt: self.end_game(), 1.5)

    def end_game(self):
        """Muestra la pantalla final."""
        if self.level > self.max_level:
            self.max_level = self.level

        end_screen = self.manager.get_screen('end')
        end_screen.message.text = (
            f"Perdiste en el nivel {self.level}\n"
            f"Tu mejor nivel: {self.max_level}\n"
            f"¡Intentá otra vez!"
        )
        self.manager.current = 'end'


# --- Pantalla de fin de juego ---
class EndScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=50, spacing=20)

        self.message = Label(text="", font_size=30, color=(0.2, 0.3, 0.6, 1))
        restart_btn = Button(text="Volver al menú principal", font_size=25,
                             background_color=[0.3, 0.6, 1, 1])
        restart_btn.bind(on_press=self.back_to_menu)

        layout.add_widget(self.message)
        layout.add_widget(restart_btn)
        self.add_widget(layout)

    def back_to_menu(self, *args):
        self.manager.current = 'menu'


# --- Controlador de pantallas ---
class PatternApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(MenuScreen(name='menu'))
        sm.add_widget(GameScreen(name='game'))
        sm.add_widget(EndScreen(name='end'))
        sm.add_widget(InstructionScreen(name='instructions'))
        return sm


if __name__ == '__main__':
    PatternApp().run()
