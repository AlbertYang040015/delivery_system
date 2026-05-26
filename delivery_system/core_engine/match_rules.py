import math
from config.sys_constants import SystemConstants


class AdaptiveMatchEngine:
    def __init__(self, alpha=0.4, beta=0.35, gamma=0.25):
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        self.normalize_weights()

    def normalize_weights(self):
        total = self.alpha + self.beta + self.gamma
        if total == 0:
            self.alpha, self.beta, self.gamma = 0.34, 0.33, 0.33
            return
        self.alpha /= total
        self.beta /= total
        self.gamma /= total

    def update_weights(self, a, b):
        self.alpha = a
        self.beta = b
        self.gamma = 1.0 - (a + b)
        self.normalize_weights()

    def calculate_impedance_score(self, distance: float, load: int, time_left: int) -> float:
        load_penalty = 0.0
        if load > 0:
            load_penalty = math.pow(SystemConstants.EXPONENTIAL_LOAD_BASE, load) * 2.5

        urgency_factor = 150.0 / max(time_left, 1.0)
        score = (distance * self.alpha) + (load_penalty * self.beta) + (urgency_factor * self.gamma)
        return round(score, 2)