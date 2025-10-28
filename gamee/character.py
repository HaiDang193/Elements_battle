class Character:
    def __init__(self, name, element, hp=100, atk=20):
        self.name = name
        self.element = element
        self.max_hp = hp
        self.hp = hp
        self.atk = atk
        self.defending = False
        self.extra_turn = 0

    def is_alive(self):
        return self.hp > 0

    def defend(self):
        self.defending = True

    def add_turn(self):
        self.extra_turn += 1

    def _element_multiplier(self, target):
        """Tính khắc hệ giữa hai hệ"""
        a, b = self.element, target.element
        if a == "Fire" and b == "Grass":
            return 1.1
        elif a == "Grass" and b == "Water":
            return 1.1
        elif a == "Water" and b == "Fire":
            return 1.1
        elif b == "Fire" and a == "Grass":
            return 0.9
        elif b == "Grass" and a == "Water":
            return 0.9
        elif b == "Water" and a == "Fire":
            return 0.9
        return 1.0

    def attack_target(self, target):
        """Chỉ tính damage, KHÔNG trừ HP ở đây"""
        raw = self.atk
        multiplier = self._element_multiplier(target)
        taken = raw * multiplier
        return int(raw), int(taken)

    def __repr__(self):
        return f"{self.name}({self.element}, HP={self.hp}, ATK={self.atk})"
