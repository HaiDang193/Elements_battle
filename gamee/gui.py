import tkinter as tk
from tkinter import ttk
from character import Character
from boss import Boss
from battle import BattleManager, ELEMENTS

ELEMENT_ICONS = {"Fire": "🔥", "Water": "💧", "Grass": "🌿"}

class GameApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🔥 Elemental Battle (GUI FIX)")
        self.root.geometry("940x680")
        self.root.resizable(False, False)
        self.name_var = tk.StringVar()
        self._build_name_screen()

    # ========================== MÀN HÌNH NHẬP TÊN ==========================
    def _build_name_screen(self):
        for w in self.root.winfo_children():
            w.destroy()
        wrap = tk.Frame(self.root)
        wrap.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(wrap, text="🎮 Nhập tên người chơi", font=("Arial", 18, "bold")).pack(pady=10)
        tk.Entry(wrap, textvariable=self.name_var, font=("Arial", 14), width=24, justify="center").pack(pady=6)
        tk.Button(wrap, text="Bắt đầu", font=("Arial", 13, "bold"), bg="#2ecc71", fg="white",
                  command=self._start_game).pack(pady=14)

    # ========================== KHỞI TẠO GAME ==========================
    def _start_game(self):
        name = self.name_var.get().strip() or "Player"
        self.current_name = name  # lưu để chơi lại
        player_team = [
            Character(f"{name}-Fire", "Fire", hp=110, atk=20),
            Character(f"{name}-Water", "Water", hp=110, atk=20),
            Character(f"{name}-Grass", "Grass", hp=110, atk=20),
        ]
        boss_team = [
            Boss("Boss-Fire", "Fire", hp=120, atk=20),
            Boss("Boss-Water", "Water", hp=125, atk=20),
            Boss("Boss-Grass", "Grass", hp=130, atk=20),
        ]
        self.btl = BattleManager(player_team, boss_team)
        self._build_battle_ui()

    # ========================== GIAO DIỆN CHIẾN ĐẤU ==========================
    def _build_battle_ui(self):
        for w in self.root.winfo_children():
            w.destroy()

        top = tk.Frame(self.root)
        top.pack(fill="x", pady=6)
        tk.Label(top, text="⚡ ELEMENTAL BATTLE ⚡", font=("Arial", 20, "bold")).pack(side="left", padx=16)
        tk.Button(top, text="❌ Thoát", bg="#e74c3c", fg="white", command=self.root.quit).pack(side="right", padx=10)

        self.round_lbl = tk.Label(self.root, text=f"ROUND: {self.btl.round}", font=("Arial", 14, "bold"))
        self.round_lbl.pack(pady=4)

        self.hp_area = tk.Frame(self.root)
        self.hp_area.pack(pady=8, fill="x")

        self.player_bars, self.boss_bars = [], []
        self._draw_hp_bars()

        # Console
        cons_wrap = tk.Frame(self.root, highlightbackground="#95a5a6", highlightthickness=2)
        cons_wrap.pack(pady=10)
        self.console = tk.Text(cons_wrap, height=12, width=110, font=("Consolas", 10))
        self.console.pack(padx=6, pady=6)
        self._print_log([f"⚔️ {self.btl.player.name} vs {self.btl.boss.name} bắt đầu!"])

        # Buttons
        btns = tk.Frame(self.root)
        btns.pack(pady=8)
        self.buttons = {
            "attack": tk.Button(btns, text="⚔️ Attack", width=14, font=("Arial", 12), bg="#ff7675",
                                command=lambda: self._do_action("attack")),
            "defend": tk.Button(btns, text="🛡️ Defend", width=14, font=("Arial", 12), bg="#74b9ff",
                                command=lambda: self._do_action("defend")),
            "add": tk.Button(btns, text="🔄 Add Turn", width=14, font=("Arial", 12), bg="#55efc4",
                             command=lambda: self._do_action("add")),
            "change": tk.Button(btns, text="🔁 Change", width=14, font=("Arial", 12), bg="#ffeaa7",
                                command=self._choose_and_change)
        }
        for i, b in enumerate(self.buttons.values()):
            b.grid(row=0, column=i, padx=6)

        self._set_add_enabled(True)

    # ========================== THANH MÁU (CHỈ SẮP XẾP HIỂN THỊ) ==========================
    def _draw_hp_bars(self):
        for w in self.hp_area.winfo_children():
            w.destroy()

        # Player side (KHÔNG gán lại self.btl.player_team)
        left = tk.Frame(self.hp_area)
        left.pack(side="left", padx=40)
        self.player_bars.clear()
        alive_p = [c for c in self.btl.player_team if c.is_alive()]
        dead_p = [c for c in self.btl.player_team if not c.is_alive()]
        ordered_p = [self.btl.player] + [c for c in alive_p if c != self.btl.player] + dead_p  # chỉ để VẼ

        for i, ch in enumerate(ordered_p):
            color = "#000" if ch.is_alive() else "#7f8c8d"
            tk.Label(left, text=f"{ch.name} ({ch.hp}/{ch.max_hp})", font=("Arial", 12, "bold"), fg=color).pack(anchor="w", pady=(8, 0))
            row = tk.Frame(left)
            row.pack(anchor="w", pady=2)
            tk.Label(row, text=ELEMENT_ICONS[ch.element], font=("Arial", 16)).pack(side="left", padx=3)
            bar = ttk.Progressbar(row, length=260 if i == 0 else 180, maximum=ch.max_hp)
            bar["value"] = ch.hp
            bar.pack(side="left", padx=4)
            tk.Label(row, text=ch.element, font=("Arial", 10, "bold")).pack(side="left", padx=4)
            self.player_bars.append(bar)      

        # Boss side (KHÔNG gán lại self.btl.boss_team)
        right = tk.Frame(self.hp_area)
        right.pack(side="right", padx=40)
        self.boss_bars.clear()
        alive_b = [c for c in self.btl.boss_team if c.is_alive()]
        dead_b = [c for c in self.btl.boss_team if not c.is_alive()]
        ordered_b = [self.btl.boss] + [c for c in alive_b if c != self.btl.boss] + dead_b  # chỉ để VẼ

        for i, ch in enumerate(ordered_b):
            color = "#000" if ch.is_alive() else "#7f8c8d"
            tk.Label(right, text=f"{ch.name} ({ch.hp}/{ch.max_hp})", font=("Arial", 12, "bold"), fg=color).pack(anchor="e", pady=(8, 0))
            row = tk.Frame(right)
            row.pack(anchor="e", pady=2)
            tk.Label(row, text=ch.element, font=("Arial", 10, "bold")).pack(side="right", padx=4)
            bar = ttk.Progressbar(row, length=260 if i == 0 else 180, maximum=ch.max_hp)
            bar["value"] = ch.hp
            bar.pack(side="right", padx=4)
            tk.Label(row, text=ELEMENT_ICONS[ch.element], font=("Arial", 16)).pack(side="right", padx=3)
            self.boss_bars.append(bar)

    # ========================== HÀM PHỤ ==========================
    def _set_add_enabled(self, enabled):
        self.buttons["add"].config(state="normal" if enabled else "disabled")

    # ========================== HÀNH ĐỘNG ==========================
    def _do_action(self, action, change_to=None):
        if action == "add":
            self._set_add_enabled(False)  # khóa ngay khi add

        self.console.delete("1.0", "end")
        result = self.btl.perform_player_action(action, change_to)

        # Nếu game kết thúc
        if isinstance(result, tuple) and result[0] == "GAME_OVER":
            _, winner, stats = result
            self._show_summary_ui(winner, stats)
            return

        logs = result
        self._print_log(logs)
        self.round_lbl.config(text=f"ROUND: {self.btl.round}")
        self._draw_hp_bars()

        # Điều khiển Add Turn: còn bonus thì vẫn khóa
        if action == "add":
            self._set_add_enabled(False)
        elif any("bonus" in line for line in logs):
            self._set_add_enabled(False)
        else:
            self._set_add_enabled(True)

        self.root.update_idletasks()

    def _choose_and_change(self):
        win = tk.Toplevel(self.root)
        win.title("Chọn hệ để chuyển sang")
        win.geometry("300x220")
        tk.Label(win, text="Chọn hệ (tốn 1 lượt):", font=("Arial", 12, "bold")).pack(pady=6)
        for idx, ele in enumerate(ELEMENTS):
            ch = self.btl.player_team[idx]
            txt = f"{ELEMENT_ICONS[ele]} {ele}"
            state = "disabled" if not ch.is_alive() or idx == self.btl.p_index else "normal"
            tk.Button(win, text=txt, width=18, state=state,
                      command=lambda e=ele: [win.destroy(), self._do_action("change", e)]).pack(pady=6)

    def _print_log(self, lines):
        for line in lines:
            self.console.insert("end", line + "\n")
        self.console.see("end")

    # ========================== KẾT THÚC TRẬN ==========================
    def _show_summary_ui(self, winner, stats):
        for w in self.root.winfo_children():
            w.destroy()

        wrap = tk.Frame(self.root, bg="#1e1e1e", padx=40, pady=40)
        wrap.place(relx=0.5, rely=0.5, anchor="center")

        title = "🏆 BẠN ĐÃ CHIẾN THẮNG!" if winner == "player" else "💀 BẠN ĐÃ THUA CUỘC!"
        color = "#f1c40f" if winner == "player" else "#e74c3c"
        tk.Label(wrap, text=title, font=("Arial", 26, "bold"), fg=color, bg="#1e1e1e").pack(pady=(0, 25))

        frame_stats = tk.Frame(wrap, bg="#1e1e1e")
        frame_stats.pack()

        left = tk.Frame(frame_stats, bg="#1e1e1e")
        left.pack(side="left", padx=40)
        tk.Label(left, text="👤 NGƯỜI CHƠI", font=("Arial", 18, "bold"), fg="#2ecc71", bg="#1e1e1e").pack(pady=(0, 10))
        for label, key in [
            ("Damage Gây Ra:", "player_damage"),
            ("Chí Mạng:", "player_crit"),
            ("Phòng Thủ:", "player_defend"),
            ("Đổi Hệ:", "player_change"),
        ]:
            tk.Label(left, text=f"{label} {stats[key]}", font=("Arial", 14), fg="white", bg="#1e1e1e").pack(anchor="w", pady=3)

        right = tk.Frame(frame_stats, bg="#1e1e1e")
        right.pack(side="right", padx=40)
        tk.Label(right, text="👹 BOSS", font=("Arial", 18, "bold"), fg="#e74c3c", bg="#1e1e1e").pack(pady=(0, 10))
        for label, key in [
            ("Damage Gây Ra:", "boss_damage"),
            ("Chí Mạng:", "boss_crit"),
            ("Phòng Thủ:", "boss_defend"),
            ("Đổi Hệ:", "boss_change"),
        ]:
            tk.Label(right, text=f"{label} {stats[key]}", font=("Arial", 14), fg="white", bg="#1e1e1e").pack(anchor="w", pady=3)

        tk.Label(wrap, text=f"🕓 Số Round: {stats['rounds']}", font=("Arial", 14, "bold"), fg="#f39c12", bg="#1e1e1e").pack(pady=(20, 10))

        btn_frame = tk.Frame(wrap, bg="#1e1e1e")
        btn_frame.pack(pady=(25, 0))

        tk.Button(btn_frame, text="🔁 Chơi lại", font=("Arial", 14, "bold"), bg="#2ecc71", fg="white", width=12,
                  command=self._restart_same_name).pack(side="left", padx=10)
        tk.Button(btn_frame, text="❌ Kết thúc", font=("Arial", 14, "bold"), bg="#e74c3c", fg="white", width=12,
                  command=self.root.quit).pack(side="left", padx=10)

    def _restart_same_name(self):
        old_name = getattr(self, "current_name", "Player")
        player_team = [
            Character(f"{old_name}-Fire", "Fire", hp=110, atk=20),
            Character(f"{old_name}-Water", "Water", hp=110, atk=20),
            Character(f"{old_name}-Grass", "Grass", hp=110, atk=20),
        ]
        boss_team = [
            Boss("Boss-Fire", "Fire", hp=120, atk=20),
            Boss("Boss-Water", "Water", hp=125, atk=20),
            Boss("Boss-Grass", "Grass", hp=130, atk=20),
        ]
        self.btl = BattleManager(player_team, boss_team)
        self._build_battle_ui()


# ========================== CHẠY APP ==========================
if __name__ == "__main__":
    root = tk.Tk()
    app = GameApp(root)
    root.mainloop()
