import random
from character import Character
from boss import Boss

ELEMENTS = ["Fire", "Water", "Grass"]

class BattleManager:
    def __init__(self, player_team, boss_team):
        self.player_team = player_team
        self.boss_team = boss_team
        self.p_index = 0
        self.b_index = 0
        self.round = 1
        self.logs = []
        self.stats = {
            "rounds": 0,
            "player_damage": 0,
            "player_crit": 0,
            "player_defend": 0,
            "player_change": 0,
            "player_add": 0,
            "boss_damage": 0,
            "boss_crit": 0,
            "boss_defend": 0,
            "boss_change": 0,
        }

    @property
    def player(self):
        return self.player_team[self.p_index]

    @property
    def boss(self):
        return self.boss_team[self.b_index]

    def alive_indices(self, team):
        return [i for i, ch in enumerate(team) if ch.is_alive()]

    def switch_player_to(self, idx):
        if idx == self.p_index:
            self.logs.append("❌ Bạn đang ở hệ này rồi.")
            return False
        if 0 <= idx < 3 and self.player_team[idx].is_alive():
            self.p_index = idx
            self.logs.append(f"🔁 Bạn chuyển sang hệ {self.player.element}.")
            self.stats["player_change"] += 1
            return True
        self.logs.append("❌ Không thể chuyển: hệ đã gục hoặc không hợp lệ.")
        return False

    def auto_switch_if_dead(self):
        if not self.player.is_alive():
            alive = self.alive_indices(self.player_team)
            if alive:
                self.p_index = alive[0]
                self.logs.append(f"🧭 {self.player.name} vào trận (hệ {self.player.element}).")
        if not self.boss.is_alive():
            alive = self.alive_indices(self.boss_team)
            if alive:
                self.b_index = alive[0]
                self.logs.append(f"⚔️ {self.boss.name} xuất trận (hệ {self.boss.element}).")

    def is_game_over(self):
        player_alive = any(ch.is_alive() for ch in self.player_team)
        boss_alive = any(ch.is_alive() for ch in self.boss_team)
        if not player_alive:
            return True, "boss"
        if not boss_alive:
            return True, "player"
        return False, ""

    def _element_multiplier(self, attacker, defender):
        if attacker.element == defender.element:
            return 1.0
        if (attacker.element, defender.element) in [("Fire","Grass"),("Water","Fire"),("Grass","Water")]:
            return 1.1
        if (attacker.element, defender.element) in [("Fire","Water"),("Water","Grass"),("Grass","Fire")]:
            return 0.9
        return 1.0

    def _crit_check(self, rate):
        return random.random() < rate

    def perform_player_action(self, action, change_to=None):
        self.logs.clear()
        p, b = self.player, self.boss
        p.defending = False  # chỉ reset người chơi, boss giữ nguyên

        # ----- ATTACK -----
        if action == "attack":
            mult = self._element_multiplier(p, b)
            dmg = int(p.atk * mult)
            if self._crit_check(0.2):
                dmg = int(dmg * 1.5)
                self.logs.append("💥 Gây thêm chí mạng!")
                self.stats["player_crit"] += 1

            # boss phòng thủ -> giảm 50% damage
            if b.defending:
                dmg = int(dmg * 0)
                self.logs.append(f"🛡️ Boss phòng thủ! Sát thương giảm 50%. Bạn gây {dmg} dmg.")
            else:
                self.logs.append(f"⚔️ {p.name} tấn công (ATK {p.atk}) → Boss nhận {dmg} dmg")

            b.hp = max(0, b.hp - dmg)
            self.stats["player_damage"] += dmg

            if mult > 1:
                eff = "🔥 Khắc hệ +10%"
            elif mult < 1:
                eff = "💧 Bị khắc -10%"
            else:
                eff = "Không có khắc hệ."
            self.logs.append(f"💥 Hiệu ứng hệ: {eff}")

        # ----- DEFEND -----
        elif action == "defend":
            p.defending = True
            self.stats["player_defend"] += 1
            self.logs.append("🛡️ Bạn phòng thủ (giảm 50% sát thương lượt này).")

        # ----- ADD TURN -----
        elif action == "add":
            p.extra_turn += 1
            self.stats["player_add"] += 1
            self.logs.append("🔄 Bạn tích thêm 1 lượt cho round kế tiếp!")
            self.logs.append("➡️ Boss phản công ngay lập tức.")
            self._boss_turn()
            self.round += 1
            return self.logs

        # ----- CHANGE -----
        elif action == "change":
            if change_to is None:
                self.logs.append("❌ Chưa chọn hệ để chuyển.")
            else:
                idx = {"Fire":0,"Water":1,"Grass":2}.get(change_to, -1)
                if self.switch_player_to(idx):
                    self.logs.append("➡️ Bạn mất 1 lượt sau khi đổi hệ.")
                    self._boss_turn()
                    self.auto_switch_if_dead()
                    self.round += 1
                    return self.logs
        else:
            self.logs.append("❌ Hành động không hợp lệ.")

        # ----- Check Game Over -----
        self.auto_switch_if_dead()
        over, _ = self.is_game_over()
        if over:
            return "GAME_OVER", *self._final_summary()

        # ----- BONUS TURN -----
        if p.extra_turn > 0:
            p.extra_turn -= 1
            self.logs.append("💫 Bạn vẫn còn 1 lượt hành động bonus!")
            return self.logs

        # ----- BOSS HÀNH ĐỘNG -----
        self._boss_turn()
        self.boss.defending = False
        self.auto_switch_if_dead()
        self.round += 1
        return self.logs

    # ================= BOSS TURN =================
    def _boss_turn(self):
        act = self.boss.choose_action(self.round)
        if act == "attack":
            self._boss_attack()
        elif act == "defend":
            self.boss.defending = True
            self.logs.append("🛡️ Boss phòng thủ (giảm 50% sát thương).")
            self.stats["boss_defend"] += 1
        elif act == "change":
            for i in self.alive_indices(self.boss_team):
                if i != self.b_index:
                    self.b_index = i
                    self.logs.append(f"🔁 Boss chuyển sang hệ {self.boss.element}.")
                    self.stats["boss_change"] += 1
                    break

    # ================= BOSS ATTACK =================
    def _boss_attack(self):
        p = self.player
        b = self.boss
        mult = self._element_multiplier(b, p)
        dmg = int(b.atk * mult)
        if self._crit_check(0.15):
            dmg = int(dmg * 1.5)
            self.logs.append("💫 Boss gây chí mạng!")
            self.stats["boss_crit"] += 1
        if p.defending:
            b.hp = b.hp - 0.2*dmg
            dmg = int(dmg * 0)
            self.logs.append(f"🛡️ Bạn phòng thủ! Boss gây {dmg} dmg (đã giảm 50%).")
        else:
            self.logs.append(f"💥 Boss tấn công (ATK {b.atk}) → Bạn nhận {dmg} dmg")

        p.hp = max(0, p.hp - dmg)
        self.stats["boss_damage"] += dmg

        if mult > 1:
            eff = "🔥 Khắc hệ +10%"
        elif mult < 1:
            eff = "💧 Bị khắc -10%"
        else:
            eff = "Không có khắc hệ."
        self.logs.append(f"💥 Hiệu ứng hệ: {eff}")

    # ================= SUMMARY =================
    def _final_summary(self):
        self.stats["rounds"] = self.round
        over, winner = self.is_game_over()
        return winner, self.stats
