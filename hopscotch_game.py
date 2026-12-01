import math
import random
import sys
import time
import tkinter as tk
from tkinter import messagebox, simpledialog

if sys.platform == "darwin":
    FONT = "PingFang TC"
elif sys.platform.startswith("win"):
    FONT = "Microsoft JhengHei"
else:
    FONT = "Noto Sans CJK TC"

EMOJI_FONT = "Segoe UI Emoji" if sys.platform.startswith("win") else "Apple Color Emoji" if sys.platform == "darwin" else "Noto Color Emoji"


def dist_point_segment(px, py, ax, ay, bx, by):
    """點到線段的最短距離。"""
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
    t = max(0, min(1, t))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


# ======================================================================
# 關卡基底類別：負責視窗、規則說明、計時、成功/失敗收尾
# ======================================================================
class Challenge(tk.Toplevel):
    TITLE = ""
    RULES = ""
    LIMIT = None  # 秒數；None 代表不限時（只計算用時）

    def __init__(self, master, on_done):
        super().__init__(master)
        self.on_done = on_done
        self.title(self.TITLE)
        self.resizable(False, False)
        self.transient(master)
        self.running = False
        self.finished = False
        self.jobs = []
        self.t0 = 0.0

        tk.Label(self, text=self.TITLE, font=(FONT, 18, "bold")).pack(pady=(10, 2))
        tk.Label(self, text=self.RULES, font=(FONT, 11), justify="left").pack(padx=15)
        self.status = tk.Label(self, text="按下「開始挑戰」", font=(FONT, 14, "bold"))
        self.status.pack(pady=(8, 0))
        self.hint = tk.Label(self, text="", font=(FONT, 11), fg="#555")
        self.hint.pack()
        self.area = tk.Frame(self)
        self.area.pack(padx=10, pady=6)
        self.start_btn = tk.Button(self, text="開始挑戰", font=(FONT, 13), command=self._start)
        self.start_btn.pack(pady=(0, 10))

        self.protocol("WM_DELETE_WINDOW", lambda: self.finish(False, "放棄挑戰，挑戰失敗！"))
        self.build(self.area)
        self.wait_visibility()
        self.grab_set()

    # ---- 給子類別實作 ----
    def build(self, parent):
        pass

    def begin(self):
        pass

    # ---- 共用功能 ----
    def schedule(self, ms, fn):
        jid = self.after(ms, fn)
        self.jobs.append(jid)
        return jid

    def _start(self):
        self.running = True
        self.start_btn.config(state="disabled")
        self.t0 = time.time()
        self.begin()
        self._tick()

    def elapsed(self):
        return time.time() - self.t0

    def _tick(self):
        if not self.running:
            return
        if self.LIMIT is not None:
            remain = self.LIMIT - self.elapsed()
            if remain <= 0:
                self.finish(False, "時間到！挑戰失敗！")
                return
            self.status.config(text=f"剩餘時間：{remain:4.1f} 秒")
        else:
            self.status.config(text=f"用時：{self.elapsed():4.1f} 秒")
        self.schedule(100, self._tick)

    def finish(self, success, msg):
        if self.finished:
            return
        self.finished = True
        self.running = False
        for j in self.jobs:
            try:
                self.after_cancel(j)
            except Exception:
                pass
        self.status.config(text=msg, fg="#1a8a1a" if success else "#cc2222")
        self.after(1500, lambda: self._close(success))

    def _close(self, success):
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()
        self.on_done(success)


# ======================================================================
# 第一關：電流急急棒（滑鼠沿通道移動，碰到邊緣就失敗）
# ======================================================================
class WireGame(Challenge):
    TITLE = "第一關：電流急急棒"
    RULES = ("1. 先把游標移到綠色起點。\n"
             "2. 沿著淺色通道移動到紅色終點。\n"
             "3. 游標碰到通道外面就失敗，需重新挑戰。")
    LIMIT = None
    PATH = [(50, 60), (170, 60), (170, 210), (320, 210),
            (320, 80), (460, 80), (460, 230), (550, 230)]
    HALF = 15
    R = 18

    def build(self, parent):
        self.cv = tk.Canvas(parent, width=600, height=300, bg="#2b2b3a", highlightthickness=0)
        self.cv.pack()
        flat = [c for p in self.PATH for c in p]
        self.cv.create_line(*flat, width=self.HALF * 2, fill="#dfe6ff",
                            capstyle="round", joinstyle="round")
        sx, sy = self.PATH[0]
        ex, ey = self.PATH[-1]
        self.cv.create_oval(sx - self.R, sy - self.R, sx + self.R, sy + self.R, fill="#3cb44b", outline="")
        self.cv.create_oval(ex - self.R, ey - self.R, ex + self.R, ey + self.R, fill="#e6194b", outline="")
        self.cv.create_text(sx, sy - 30, text="起點", fill="white", font=(FONT, 11))
        self.cv.create_text(ex, ey - 30, text="終點", fill="white", font=(FONT, 11))
        self.armed = False
        self.cv.bind("<Motion>", self.on_move)

    def begin(self):
        self.hint.config(text="把游標移到綠色起點開始")

    def on_move(self, e):
        if not self.running or self.finished:
            return
        sx, sy = self.PATH[0]
        ex, ey = self.PATH[-1]
        if not self.armed:
            if math.hypot(e.x - sx, e.y - sy) <= self.R:
                self.armed = True
                self.hint.config(text="出發！不要碰到邊緣")
            return
        d = min(dist_point_segment(e.x, e.y, *self.PATH[i], *self.PATH[i + 1])
                for i in range(len(self.PATH) - 1))
        if d > self.HALF:
            self.finish(False, "碰到邊緣，挑戰失敗！")
        elif math.hypot(e.x - ex, e.y - ey) <= self.R:
            self.finish(True, f"成功抵達終點！用時 {self.elapsed():.1f} 秒")


# ======================================================================
# 第二關：接金幣（15 秒內接住 5 個）
# ======================================================================
class CoinGame(Challenge):
    TITLE = "第二關：接金幣"
    RULES = ("1. 用鍵盤 ← → 控制下方籃子。\n"
             "2. 15 秒內接住 5 個金幣即過關。\n"
             "3. 時間到還沒接滿就失敗。")
    LIMIT = 15
    W, H = 400, 420

    def build(self, parent):
        self.cv = tk.Canvas(parent, width=self.W, height=self.H, bg="#16213e", highlightthickness=0)
        self.cv.pack()
        self.keys = set()
        self.coins = []
        self.score = 0
        self.last_spawn = 0
        cx = self.W // 2
        self.basket = self.cv.create_rectangle(cx - 40, 385, cx + 40, 405, fill="#c98b4b", outline="#8a5a2b", width=2)
        self.score_text = self.cv.create_text(10, 10, anchor="nw", fill="white",
                                              font=(FONT, 14, "bold"), text="已接住：0 / 5")

    def begin(self):
        self.bind("<KeyPress>", lambda e: self.keys.add(e.keysym))
        self.bind("<KeyRelease>", lambda e: self.keys.discard(e.keysym))
        self.focus_force()
        self.loop()

    def loop(self):
        if not self.running:
            return
        x1, y1, x2, y2 = self.cv.coords(self.basket)
        dx = 0
        if "Left" in self.keys:
            dx -= 9
        if "Right" in self.keys:
            dx += 9
        dx = max(-x1, min(self.W - x2, dx))
        self.cv.move(self.basket, dx, 0)
        x1 += dx
        x2 += dx

        now = time.time()
        if now - self.last_spawn > 0.75:
            cx = random.randint(20, self.W - 20)
            c = self.cv.create_oval(cx - 12, 0, cx + 12, 24, fill="gold", outline="#b8860b", width=2)
            self.coins.append(c)
            self.last_spawn = now

        for c in self.coins[:]:
            self.cv.move(c, 0, 7)
            a, b, cc, d = self.cv.coords(c)
            mid = (a + cc) / 2
            if d >= y1 and b <= y2 and x1 - 6 <= mid <= x2 + 6:
                self.cv.delete(c)
                self.coins.remove(c)
                self.score += 1
                self.cv.itemconfig(self.score_text, text=f"已接住：{self.score} / 5")
                if self.score >= 5:
                    self.finish(True, "成功接住 5 個金幣！")
                    return
            elif b > self.H:
                self.cv.delete(c)
                self.coins.remove(c)
        self.schedule(30, self.loop)


# ======================================================================
# 第三關：找出兩個不同的表情符號（20 秒）
# ======================================================================
class EmojiGame(Challenge):
    TITLE = "第三關：找出不同的表情符號"
    RULES = ("1. 20 秒內找出 2 個和其他不一樣的表情符號。\n"
             "2. 兩個都找對即過關。\n"
             "3. 點錯會扣 2 秒；時間到還沒找到就失敗。")
    LIMIT = 20
    ROWS, COLS = 5, 6
    PAIRS = [("😀", "😃"), ("😊", "🙂"), ("😠", "😡"), ("😢", "😭"),
             ("🤔", "🧐"), ("😴", "😪"), ("😎", "🤓")]

    def build(self, parent):
        self.base, self.odd = random.choice(self.PAIRS)
        total = self.ROWS * self.COLS
        self.odd_idx = set(random.sample(range(total), 2))
        self.found = set()
        self.cells = []
        grid = tk.Frame(parent)
        grid.pack()
        for i in range(total):
            lbl = tk.Label(grid, text="❔", font=(EMOJI_FONT, 24), width=3, relief="raised", bd=2)
            lbl.grid(row=i // self.COLS, column=i % self.COLS, padx=2, pady=2)
            lbl.bind("<Button-1>", lambda e, k=i: self.click(k))
            self.cells.append(lbl)

    def begin(self):
        for i, lbl in enumerate(self.cells):
            lbl.config(text=self.odd if i in self.odd_idx else self.base)
        self.hint.config(text="找出 2 個不同的（點錯扣 2 秒）")

    def click(self, i):
        if not self.running or self.finished or i in self.found:
            return
        if i in self.odd_idx:
            self.found.add(i)
            self.cells[i].config(bg="#9be29b")
            self.hint.config(text=f"已找到 {len(self.found)} / 2")
            if len(self.found) == 2:
                self.finish(True, f"全部找對了！用時 {self.elapsed():.1f} 秒")
        else:
            self.t0 -= 2  # 扣 2 秒
            self.cells[i].config(bg="#f5a3a3")
            self.after(300, lambda: self.cells[i].config(bg=self.cget("bg")) if not self.finished else None)
            self.hint.config(text="點錯了，扣 2 秒！")


# ======================================================================
# 第四關：迷宮（30 秒，上下左右移動，不能穿牆）
# ======================================================================
class MazeGame(Challenge):
    TITLE = "第四關：迷宮"
    RULES = ("1. 用方向鍵（或 W A S D）移動。\n"
             "2. 30 秒內從左上角走到綠色出口。\n"
             "3. 不能穿牆；走到死路要退回去找別條路。")
    LIMIT = 30
    N = 6            # 迷宮大小（格子數）
    CELL = 32

    def build(self, parent):
        self.size = 2 * self.N + 1
        self.grid = self._generate()
        px = self.size * self.CELL
        self.cv = tk.Canvas(parent, width=px, height=px, bg="white", highlightthickness=0)
        self.cv.pack()
        for r in range(self.size):
            for c in range(self.size):
                x, y = c * self.CELL, r * self.CELL
                color = "#333" if self.grid[r][c] == 1 else "#fafafa"
                self.cv.create_rectangle(x, y, x + self.CELL, y + self.CELL, fill=color, outline=color)
        er = ec = self.size - 2
        self.cv.create_rectangle(ec * self.CELL, er * self.CELL, (ec + 1) * self.CELL, (er + 1) * self.CELL,
                                 fill="#3cb44b", outline="")
        self.r, self.c = 1, 1
        m = 5
        self.player = self.cv.create_oval(self.CELL + m, self.CELL + m, 2 * self.CELL - m, 2 * self.CELL - m,
                                          fill="#e6194b", outline="")

    def _generate(self):
        s = self.size
        g = [[1] * s for _ in range(s)]
        g[1][1] = 0
        stack = [(1, 1)]
        while stack:
            r, c = stack[-1]
            nbrs = [(r + dr, c + dc, dr, dc) for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2))
                    if 0 < r + dr < s - 1 and 0 < c + dc < s - 1 and g[r + dr][c + dc] == 1]
            if not nbrs:
                stack.pop()
                continue
            nr, nc, dr, dc = random.choice(nbrs)
            g[r + dr // 2][c + dc // 2] = 0
            g[nr][nc] = 0
            stack.append((nr, nc))
        return g

    def begin(self):
        self.bind("<KeyPress>", self.on_key)
        self.focus_force()

    def on_key(self, e):
        if not self.running:
            return
        moves = {"up": (-1, 0), "w": (-1, 0), "down": (1, 0), "s": (1, 0),
                 "left": (0, -1), "a": (0, -1), "right": (0, 1), "d": (0, 1)}
        mv = moves.get(e.keysym.lower())
        if not mv:
            return
        nr, nc = self.r + mv[0], self.c + mv[1]
        if self.grid[nr][nc] == 1:
            self.hint.config(text="前方是牆壁！")
            return
        self.hint.config(text="")
        self.r, self.c = nr, nc
        self.cv.move(self.player, mv[1] * self.CELL, mv[0] * self.CELL)
        if (self.r, self.c) == (self.size - 2, self.size - 2):
            self.finish(True, f"成功走出迷宮！用時 {self.elapsed():.1f} 秒")


# ======================================================================
# 主遊戲：棋盤、骰子、回合流程
# ======================================================================
STAGES = {
    2: ("電流急急棒", WireGame),
    3: ("接金幣", CoinGame),
    5: ("找不同", EmojiGame),
    7: ("迷宮", MazeGame),
}
COLORS = ["#e74c3c", "#3498db", "#2ecc71", "#f39c12"]
CELL_W, CELL_H = 90, 130


class App:
    def __init__(self, root):
        self.root = root
        self.ok = False
        n = simpledialog.askinteger("玩家人數", "請輸入玩家人數（1~4）：",
                                    parent=root, minvalue=1, maxvalue=4)
        if not n:
            return
        self.ok = True
        self.n = n
        self.cur = 0
        self.pos = [0] * n          # 0 = 第一格旁邊的起點
        self.done = [set() for _ in range(n)]

        root.title("跳房子桌遊")
        root.resizable(False, False)
        self.cv = tk.Canvas(root, width=CELL_W * 10 + 20, height=CELL_H + 40, bg="#fdf6e3", highlightthickness=0)
        self.cv.pack(padx=10, pady=(10, 0))

        self.info = []
        box = tk.Frame(root)
        box.pack(pady=6)
        for i in range(n):
            lb = tk.Label(box, font=(FONT, 12), fg=COLORS[i])
            lb.grid(row=0, column=i, padx=12)
            self.info.append(lb)

        self.turn_lbl = tk.Label(root, font=(FONT, 16, "bold"))
        self.turn_lbl.pack()
        self.msg_lbl = tk.Label(root, font=(FONT, 12), fg="#444", text="")
        self.msg_lbl.pack(pady=4)
        self.btn = tk.Button(root, font=(FONT, 14), width=18, command=self.take_turn)
        self.btn.pack(pady=(0, 12))
        self.refresh()

    # ---- 畫面 ----
    def draw(self):
        self.cv.delete("all")
        for k in range(10):
            x1 = 10 + k * CELL_W
            x2 = x1 + CELL_W - 4
            y1, y2 = 20, 20 + CELL_H
            if k == 0:
                fill, label = "#e8f5e9", "起點"
            elif k == 9:
                fill, label = "#fff3b0", "終點 9"
            elif k in STAGES:
                fill, label = "#ffd6d6", f"{k}\n{STAGES[k][0]}"
            else:
                fill, label = "#ffffff", str(k)
            self.cv.create_rectangle(x1, y1, x2, y2, fill=fill, outline="#555", width=2)
            self.cv.create_text((x1 + x2) / 2, y1 + 25, text=label, font=(FONT, 11, "bold"))
        for i in range(self.n):
            k = self.pos[i]
            x1 = 10 + k * CELL_W
            cx = x1 + 22 + (i % 2) * 38
            cy = 20 + CELL_H - 50 + (i // 2) * 30
            self.cv.create_oval(cx - 13, cy - 13, cx + 13, cy + 13, fill=COLORS[i], outline="black", width=2)
            self.cv.create_text(cx, cy, text=str(i + 1), fill="white", font=(FONT, 11, "bold"))

    def refresh(self):
        self.draw()
        for i in range(self.n):
            self.info[i].config(text=f"玩家{i + 1}：第 {self.pos[i]} 格｜已過 {len(self.done[i])}/4 關")
        i = self.cur
        self.turn_lbl.config(text=f"輪到玩家 {i + 1}", fg=COLORS[i])
        p = self.pos[i]
        if p in STAGES and p not in self.done[i]:
            self.btn.config(text=f"重新挑戰：{STAGES[p][0]}", state="normal")
        else:
            self.btn.config(text="🎲 擲骰子", state="normal")

    def message(self, text):
        self.msg_lbl.config(text=text)

    # ---- 回合流程 ----
    def take_turn(self):
        i = self.cur
        pos = self.pos[i]
        self.btn.config(state="disabled")

        # 停在未完成的關卡：這回合直接重新挑戰
        if pos in STAGES and pos not in self.done[i]:
            self.message(f"玩家 {i + 1} 重新挑戰：{STAGES[pos][0]}")
            self.root.after(300, lambda: self.start_challenge(pos))
            return

        dice = random.randint(1, 6)
        new = min(pos + dice, 9)
        blocked = False
        for s in sorted(STAGES):
            if s not in self.done[i] and pos < s <= new:
                new = s
                blocked = True
                break
        self.pos[i] = new
        text = f"玩家 {i + 1} 擲出 {dice}，移動到第 {new} 格"
        if blocked and new != min(pos + dice, 9):
            text += "（被未完成的關卡擋住）"
        self.message(text)
        self.draw()

        if new in STAGES and new not in self.done[i]:
            self.root.after(700, lambda: self.start_challenge(new))
        else:
            self.after_move()

    def start_challenge(self, pos):
        name, cls = STAGES[pos]
        cls(self.root, lambda ok: self.challenge_done(pos, ok))

    def challenge_done(self, pos, ok):
        i = self.cur
        if ok:
            self.done[i].add(pos)
            self.message(f"玩家 {i + 1} 完成「{STAGES[pos][0]}」！")
        else:
            self.message(f"玩家 {i + 1}「{STAGES[pos][0]}」挑戰失敗，留在原地，下回合重新挑戰。")
        self.after_move()

    def after_move(self):
        i = self.cur
        self.refresh()
        if self.pos[i] == 9 and len(self.done[i]) == len(STAGES):
            self.btn.config(state="disabled")
            messagebox.showinfo("遊戲結束", f"🎉 玩家 {i + 1} 完成四個關卡並抵達終點，獲得勝利！")
            return
        self.cur = (self.cur + 1) % self.n
        self.refresh()


def main():
    root = tk.Tk()
    app = App(root)
    if app.ok:
        root.mainloop()
    else:
        root.destroy()


if __name__ == "__main__":
    main()
