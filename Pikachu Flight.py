import os
import tkinter as tk
import random
import ctypes
WIDTH, HEIGHT = 480, 640
GROUND = 590
root = tk.Tk()
root.title("Pikachu Flight")
root.resizable(False, False)
canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#84d8ee", highlightthickness=0)
canvas.pack()
sprite = tk.PhotoImage(file=os.path.join(os.path.dirname(__file__), "pikachu.png")).subsample(6, 6)
opponents = [tk.PhotoImage(file=os.path.join(os.path.dirname(__file__), n + ".png")).subsample(6, 6) for n in ("bulbasaur", "charmander", "squirtle")]
themes = (("#36ae70", "#20794c", "#58cd89", "#78dba4"), ("#ef784b", "#a83b35", "#ffa45c", "#ffda82"), ("#389bd0", "#225e9d", "#71c8e9", "#b0edff"))
names = ("BULBASAUR", "CHARMANDER", "SQUIRTLE")
audio_dir = os.path.dirname(__file__)
mci = ctypes.windll.winmm.mciSendStringW
def sound(name):
    path = os.path.join(audio_dir, name + ".mp3")
    if not os.path.isfile(path): return
    mci("close cry", None, 0, None)
    mci(f'open "{path}" type mpegvideo alias cry', None, 0, None)
    mci("play cry from 0", None, 0, None)
def loop_music():
    status = ctypes.create_unicode_buffer(32)
    mci("status music mode", status, 32, None)
    if status.value == "stopped": mci("play music from 0", None, 0, None)
    root.after(1000, loop_music)
def start_music():
    path = os.path.join(audio_dir, "battle.mp3")
    if not os.path.isfile(path): return
    mci(f'open "{path}" type mpegvideo alias music', None, 0, None)
    mci("setaudio music volume to 300", None, 0, None)
    mci("play music from 0", None, 0, None)
    root.after(1000, loop_music)
def close_game():
    mci("close cry", None, 0, None)
    mci("close music", None, 0, None)
    root.destroy()

def reset():
    global y, velocity, pipes, score, state, frame, bolt, cooldown
    y, velocity, pipes, score, state, frame, bolt, cooldown = 300.0, 0.0, [], 0, "intro", 0, 0, 0

def flap(event=None):
    global velocity, state
    if state == "intro": return
    if state == "over": reset(); return
    state = "playing"
    velocity = -8.5
def attack(event=None):
    global bolt, cooldown, score, pipes
    if state != "playing" or cooldown: return
    bolt, cooldown = 12, 75
    targets = [p for p in pipes if 122 < p[0] < 330]
    if targets:
        pipes.remove(min(targets, key=lambda p: p[0]))
        score += 1
def element_column(x, top, bottom, kind):
    if kind == 1:
        canvas.create_rectangle(x, top, x+65, bottom, fill="#d84722", outline="")
        for q in range(int(top), int(bottom), 32):
            h = min(32, bottom-q)
            canvas.create_polygon(x, q+h, x+8, q+h*.25, x+18, q+h*.65, x+30, q, x+42, q+h*.6, x+56, q+h*.15, x+65, q+h, fill="#ff8e25", outline="")
            canvas.create_polygon(x+10, q+h, x+22, q+h*.5, x+32, q+h*.75, x+45, q+h*.32, x+57, q+h, fill="#ffd64a", outline="")
    elif kind == 2:
        canvas.create_rectangle(x, top, x+65, bottom, fill="#1379b4", outline="")
        for q in range(int(top), int(bottom), 32):
            h = min(32, bottom-q)
            canvas.create_line(x+2, q+h*.55, x+15, q+h*.2, x+29, q+h*.64, x+44, q+h*.2, x+63, q+h*.55, fill="#a5f1ff", width=4, smooth=True)
            canvas.create_oval(x+24, q+h*.72, x+29, q+h*.9, outline="#d6fbff", width=2)
    else:
        canvas.create_rectangle(x, top, x+65, bottom, fill="#247443", outline="")
        canvas.create_line(x+14, top, x+50, bottom, fill="#9ce36b", width=5)
        canvas.create_line(x+51, top, x+15, bottom, fill="#5ab95e", width=5)
        for q in range(int(top), int(bottom), 32):
            h = min(32, bottom-q)
            canvas.create_oval(x+3, q+h*.05, x+30, q+h*.6, fill="#78cf5b", outline="")
            canvas.create_oval(x+35, q+h*.4, x+62, q+h*.95, fill="#a0e675", outline="")
def draw():
    canvas.delete("all")
    for i in range(20): canvas.create_rectangle(0, i*30, WIDTH, (i+1)*30, fill="#%02x%02x%02x" % (77+i*5, 171+i*4, 226+i), outline="")
    canvas.create_oval(330, 45, 405, 120, fill="#fff4b6", outline="")
    for cloud_x, cloud_y in ((90, 110), (330, 85), (220, 310)):
        cx = (cloud_x - frame * 0.4) % 620 - 70
        canvas.create_oval(cx, cloud_y, cx+100, cloud_y+32, fill="#e9fbff", outline="")
        canvas.create_oval(cx+20, cloud_y-20, cx+67, cloud_y+27, fill="#e9fbff", outline="")
    canvas.create_oval(-80, 450, 260, 700, fill="#8acd86", outline="")
    canvas.create_oval(210, 460, 580, 710, fill="#70bb78", outline="")
    for tx in range(-40, 620, 110):
        px = (tx - frame * 0.7) % 660 - 80
        canvas.create_rectangle(px+20, 520, px+28, GROUND, fill="#785841", outline="")
        canvas.create_oval(px-4, 495, px+52, 551, fill="#299a75", outline="")
        canvas.create_oval(px+4, 484, px+39, 530, fill="#46bd8a", outline="")
    for x, gap, passed in pipes:
        kind = gap % 3
        element_column(x, 0, gap-90, kind)
        element_column(x, gap+90, GROUND, kind)
        canvas.create_image(x+32, gap-155, image=opponents[kind])
        canvas.create_image(x+32, gap+155, image=opponents[kind])
        canvas.create_text(x+32, gap-101, text=names[kind], font=("Arial", 7, "bold"), fill="white")
        canvas.create_text(x+32, gap+101, text=names[kind], font=("Arial", 7, "bold"), fill="white")
    canvas.create_rectangle(0, GROUND, WIDTH, HEIGHT, fill="#e1be79", outline="")
    canvas.create_rectangle(0, GROUND, WIDTH, GROUND + 10, fill="#5cae63", outline="")
    if state == "intro":
        lift = min(36, max(0, (frame - 12) * 2))
        rise = min(100, max(0, (frame - 25) * 3))
        ix = 240 - min(118, max(0, (frame - 48) * 4))
        if 20 < frame < 65: canvas.create_polygon(220, 400, 260, 400, 285, 285, 195, 285, fill="#fff6bb", outline="")
        canvas.create_arc(190-lift*2, 350-lift, 290-lift*2, 450-lift, start=0, extent=180, fill="#f35359", outline="#223653", width=4)
        if frame >= 25: canvas.create_image(ix, 400-rise, image=sprite)
        canvas.create_arc(190, 350, 290, 450, start=180, extent=180, fill="white", outline="#223653", width=4)
        canvas.create_line(190, 400, 290, 400, fill="#223653", width=4)
        canvas.create_oval(232, 392, 248, 408, fill="white", outline="#223653", width=3)
    else:
        canvas.create_image(122, y, image=sprite)
    if bolt: canvas.create_line(155, y, 188, y-12, 208, y+10, 238, y-12, 280, y, fill="#ffeb54", width=7)
    canvas.create_text(240, 45, text=str(score), font=("Arial", 32, "bold"), fill="white")
    if state in ("ready", "over"):
        canvas.create_rectangle(70, 155, 430, 245, fill="#12345a", outline="")
        canvas.create_rectangle(60, 145, 420, 235, fill="#2155a0", outline="#ffd83d", width=5)
        canvas.create_text(240, 177, text="PIKACHU FLIGHT" if state == "ready" else "GAME OVER", font=("Arial", 20, "bold"), fill="#ffe660")
        canvas.create_text(240, 202, text="Space or click to flap" if state == "ready" else "Space or click to retry", font=("Arial", 13, "bold"), fill="white")
        if state == "ready": canvas.create_text(240, 222, text="A or right-click: Thunderbolt", font=("Arial", 11, "bold"), fill="white")

def tick():
    global y, velocity, score, state, frame, pipes, bolt, cooldown
    if state == "intro":
        frame += 1
        if frame == 28: sound("pikachu")
        if frame >= 85: state, frame = "ready", 0
    if state == "playing":
        frame += 1
        if cooldown > 0: cooldown -= 1
        if bolt > 0: bolt -= 1
        velocity += 0.45
        y += velocity
        if frame % 85 == 1:
            pipes.append([WIDTH, random.randint(175, 415), False])
            sound(names[pipes[-1][1] % 3].lower())
        for pipe in pipes:
            pipe[0] -= 3.0
            if pipe[0] + 65 < 98 and not pipe[2]:
                score += 1
                pipe[2] = True
            if pipe[0] < 146 and pipe[0] + 65 > 98 and (y - 20 < pipe[1] - 90 or y + 20 > pipe[1] + 90):
                state = "over"
        pipes = [p for p in pipes if p[0] + 65 > 0]
        if y - 20 < 0 or y + 22 >= GROUND:
            state = "over"
    draw()
    root.after(30, tick)

reset()
root.bind("<space>", flap)
root.bind("<Button-1>", flap)
root.bind("<a>", attack)
root.bind("<Button-3>", attack)
root.protocol("WM_DELETE_WINDOW", close_game)
start_music()
tick()
root.mainloop()
