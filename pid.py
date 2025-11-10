class PID:
    def __init__(self, kp, ki, kd, umin=0.0, umax=120.0):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.umin, self.umax = umin, umax
        self.int = 0.0
        self.prev = None

    def reset(self):
        self.int = 0.0
        self.prev = None

    def step(self, setpoint, current, dt):
        err = setpoint - current
        self.int += err * dt
        der = 0.0 if self.prev is None else (err - self.prev) / dt
        self.prev = err
        u = self.kp*err + self.ki*self.int + self.kd*der
        # anti-windup clamp
        if u > self.umax:
            u = self.umax
            self.int -= err * dt * 0.5
        elif u < self.umin:
            u = self.umin
            self.int -= err * dt * 0.5
        return u
