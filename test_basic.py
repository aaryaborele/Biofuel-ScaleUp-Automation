from src.reactor import Reactor
from src.pid import PID

def test_reactor_warms_up():
    r = Reactor()
    pid = PID(3.0, 0.1, 0.0, 25.0, 95.0)
    dt = 2.0
    for _ in range(600):  # 20 minutes
        u = pid.step(60.0, r.T, dt)
        T,_ = r.step(dt, T_jacket=u, catalyst_wt=0.6)
    assert T > 45.0
