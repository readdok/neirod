import random
import tkinter as tk
from dataclasses import dataclass, field


WIDTH, HEIGHT = 620, 340
DELAY_MS = 350

BLACK = "#111111"
WHITE = "#ffffff"
RED = "#e01818"
BLUE = "#195fb4"
GRAY = "#7a7a7a"
LIGHT_GRAY = "#eeeeee"


@dataclass
class NeuronState:
    dendrites: list[int] = field(default_factory=lambda: [1, 1, 0])
    dendrite_lengths: list[int] = field(default_factory=lambda: [106, 106, 106])
    memory: int = 0
    counter: int = 0
    axon: int = 0
    feedback_m: int = 0
    feedback_c: int = 0
    tick: int = 0


class NeuronApp:
    def __init__(self, root):
        self.root = root
        self.root.title("РњРѕРґРµР»СЊ РЅРµР№СЂРѕРЅР° Р·Р° СЃС…РµРјРѕСЋ")
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=WHITE, highlightthickness=0)
        self.canvas.pack()

        self.state = NeuronState()
        self.paused = False
        self.sum_m = 0
        self.sum_c = 0

        self.root.bind("<space>", self.toggle_pause)
        self.root.bind("<r>", self.reset)
        self.root.bind("<R>", self.reset)

        self.animate()

    def signal_color(self, value):
        return RED if value else BLACK

    def step_model(self):
        s = self.state
        s.tick += 1

        if s.tick % 4 == 0:
            s.dendrites = [random.randint(0, 1) for _ in range(3)]

        self.sum_m = s.dendrites[0] + s.dendrites[1] + s.feedback_c
        self.sum_c = s.dendrites[2] + s.feedback_m

        s.memory = 1 if self.sum_m >= 2 else 0
        s.counter = 1 if self.sum_c >= 1 else 0
        s.axon = s.memory

        self.update_dendrite_lengths()

        s.feedback_m = s.memory
        s.feedback_c = s.counter

    def update_dendrite_lengths(self):
        s = self.state
        for i, length in enumerate(s.dendrite_lengths):
            if s.counter:
                delta = random.randint(1, 6) + i
            else:
                delta = -random.randint(1, 5) - (2 - i)
            s.dendrite_lengths[i] = max(65, min(125, length + delta))

    def line(self, x1, y1, x2, y2, color=BLACK, width=2, dash=None, arrow=None):
        self.canvas.create_line(x1, y1, x2, y2, fill=color, width=width, dash=dash, arrow=arrow)

    def text(self, x, y, value, size=12, color=BLACK, anchor="nw"):
        self.canvas.create_text(x, y, text=value, fill=color, font=("Arial", size), anchor=anchor)

    def rect(self, x1, y1, x2, y2, fill=WHITE, outline=BLACK, width=2):
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline=outline, width=width)

    def draw_digit_block(self, x, y, left, right, active):
        self.rect(x, y, x + 62, y + 48, width=2)
        self.line(x + 31, y, x + 31, y + 48, width=1)
        self.text(x + 16, y + 24, str(left), 20, self.signal_color(active), anchor="center")
        self.text(x + 47, y + 24, str(right), 20, BLUE if right else BLACK, anchor="center")

    def draw_dendrites(self):
        s = self.state
        ys = [73, 140, 206]
        pairs = [(1, 0), (0, 1), (1, 1)]

        for i, y in enumerate(ys):
            color = self.signal_color(s.dendrites[i])
            tip_x = 132 - s.dendrite_lengths[i]
            self.canvas.create_oval(tip_x - 4, y - 4, tip_x + 4, y + 4, fill=color, outline=color)
            self.line(tip_x + 4, y, 132, y, color=color, width=2)
            self.draw_digit_block(158, y - 24, pairs[i][0], pairs[i][1], s.dendrites[i])

        self.text(28, 120, "РґРµРЅРґСЂРёС‚Рё", 12)

    def draw_blocks(self):
        s = self.state
        self.rect(248, 87, 311, 136, fill=LIGHT_GRAY, width=2)
        self.rect(248, 170, 311, 211, fill=LIGHT_GRAY, width=2)
        self.text(279, 111, "ОЈ=M", 17, self.signal_color(s.memory), anchor="center")
        self.text(279, 190, "ОЈ=C", 17, self.signal_color(s.counter), anchor="center")

    def draw_links(self):
        s = self.state
        top = self.signal_color(s.dendrites[0])
        middle = self.signal_color(s.dendrites[1])
        bottom = self.signal_color(s.dendrites[2])
        m_color = self.signal_color(s.memory)
        c_color = self.signal_color(s.counter)

        # Р—РІ'СЏР·РєРё Р—РџРњ РґРѕ ОЈ=M.
        self.line(220, 49, 273, 49, top, width=2)
        self.line(273, 49, 273, 87, top, width=2, arrow=tk.LAST)
        self.line(220, 140, 248, 140, middle, width=2)
        self.line(248, 140, 248, 111, middle, width=2, arrow=tk.LAST)

        # Р—РІ'СЏР·РѕРє Р РќРњ РґРѕ ОЈ=C.
        self.line(220, 206, 248, 206, bottom, width=2)
        self.line(248, 206, 248, 190, bottom, width=2, arrow=tk.LAST)

        # Р’РёС…С–Рґ M РЅР° Р°РєСЃРѕРЅ, СЏРє Сѓ РїСЂРёРєР»Р°РґС–.
        self.line(311, 111, 335, 111, m_color, width=2)
        self.line(335, 111, 335, 147, m_color, width=2)
        self.line(335, 147, 520, 147, m_color, width=3, arrow=tk.LAST)

        for x in (402, 456, 511):
            self.canvas.create_oval(x - 4, 143, x + 4, 151, fill=m_color, outline=m_color)

        self.text(346, 130, "Р°РєСЃРѕРЅ", 12)

        # C РјР°С” РєРѕСЂРѕС‚РєРёР№ РІРёС…С–Рґ РґРѕ РїСЂР°РІРѕС— СЃС‚С–РЅРєРё, Р°Р»Рµ РЅРµ РІРµРґРµ Р°РєСЃРѕРЅ РЅР°РїСЂСЏРјСѓ.
        self.line(311, 190, 335, 190, c_color, width=2)

    def draw_feedback(self):
        s = self.state
        m_color = self.signal_color(s.feedback_m)
        c_color = self.signal_color(s.feedback_c)

        # РџСѓРЅРєС‚РёСЂРЅС– Р·РІРѕСЂРѕС‚РЅС– Р·РІ'СЏР·РєРё Р·С– СЃС‚СЂС–Р»РєР°РјРё РЅР°Р·Р°Рґ РґРѕ Р±Р»РѕРєС–РІ С†РёС„СЂ.
        self.line(263, 190, 220, 84, c_color, width=2, dash=(4, 4), arrow=tk.LAST)
        self.line(279, 170, 220, 140, c_color, width=2, dash=(4, 4), arrow=tk.LAST)
        self.line(248, 190, 220, 206, c_color, width=2, dash=(4, 4), arrow=tk.LAST)

    def draw_legend(self):
        x = 380
        self.line(x, 26, x + 48, 26, BLACK, width=2)
        self.text(x + 60, 17, "Р—РџРњ", 12)
        self.line(x, 53, x + 48, 53, GRAY, width=2)
        self.text(x + 60, 44, "Р РќРњ", 12)
        self.canvas.create_oval(x + 4, 77, x + 11, 84, fill=BLACK, outline=BLACK)
        self.text(x + 60, 70, "СЃРёРЅР°РїСЃРё", 12)

        self.line(x + 120, 26, x + 168, 26, BLACK, width=2, arrow=tk.LAST)
        self.text(x + 178, 17, "Р—РІ'СЏР·РєРё Р—РџРњ", 12)
        self.line(x + 120, 53, x + 168, 53, BLACK, width=2, arrow=tk.LAST)
        self.text(x + 178, 44, "Р—РІ'СЏР·РєРё Р РќРњ", 12)
        self.line(x + 120, 80, x + 168, 80, BLACK, width=2, dash=(4, 4), arrow=tk.LAST)
        self.text(x + 178, 70, "Р—РІРѕСЂРѕС‚РЅС–", 12)
        self.text(x + 178, 88, "Р·РІ'СЏР·РєРё", 12)

    def draw_info(self):
        s = self.state
        info = (
            f"С‚Р°РєС‚={s.tick}  РІС…РѕРґРё={s.dendrites}  "
            f"ОЈM={self.sum_m}->{s.memory}  ОЈC={self.sum_c}->{s.counter}  "
            f"РґРѕРІР¶РёРЅРё={s.dendrite_lengths}"
        )
        self.text(18, 292, info, 11)
        self.text(18, 315, "Space - РїР°СѓР·Р°, R - СЃРєРёРґР°РЅРЅСЏ", 10, GRAY)

    def draw(self):
        self.canvas.delete("all")
        self.rect(132, 26, 335, 257, width=2)
        self.draw_dendrites()
        self.draw_blocks()
        self.draw_links()
        self.draw_feedback()
        self.draw_legend()
        self.draw_info()

    def animate(self):
        if not self.paused:
            self.step_model()
        self.draw()
        self.root.after(DELAY_MS, self.animate)

    def toggle_pause(self, _event=None):
        self.paused = not self.paused

    def reset(self, _event=None):
        self.state = NeuronState()
        self.sum_m = 0
        self.sum_c = 0


def main():
    root = tk.Tk()
    NeuronApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
