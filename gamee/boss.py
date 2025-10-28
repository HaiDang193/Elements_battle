import random
from character import Character

class Boss(Character):
    def choose_action(self, round_num):
        """AI lựa chọn hành động cho Boss"""
        if round_num % 2 == 1:
            choices = [("attack", 0.55), ("defend", 0.2), ("change", 0.25)]
        else:
            choices = [("attack", 0.45), ("defend", 0.25), ("change", 0.30)]

        r = random.random()
        cum = 0
        for act, w in choices:
            cum += w
            if r <= cum:
                return act
        return "attack"

    def attack_target(self, target):
        """Boss tấn công — chỉ trả damage (BattleManager trừ HP)"""
        raw = self.atk
        multiplier = self._element_multiplier(target)
        taken = raw * multiplier
        return int(raw), int(taken)
