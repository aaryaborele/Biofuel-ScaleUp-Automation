import numpy as np

class Reactor:
    """Simple well-stirred batch reactor with jacketed heating model.
    State x = [T_reactor (C), conversion (0-1)]
    """
    def __init__(self, volume_l=100.0, cp_kJ_per_kgK=4.18, rho_kg_per_l=0.9,
                 uA_kW_per_K=0.25, k0=1.4e6, Ea_R=9000.0, base_rate=1e-4):
        self.volume_l = volume_l
        self.cp = cp_kJ_per_kgK
        self.rho = rho_kg_per_l
        self.uA = uA_kW_per_K
        self.k0 = k0
        self.Ea_R = Ea_R
        self.base_rate = base_rate
        self.reset()

    def reset(self, T0=25.0):
        self.t = 0.0
        self.T = T0
        self.conv = 0.0

    def step(self, dt_s, T_jacket, catalyst_wt=0.6):
        # Heat balance (kW): m*cp*dT/dt = uA*(Tj - T)
        m_kg = self.volume_l * self.rho
        cp_kJ = self.cp
        q = self.uA * (T_jacket - self.T)  # kW
        dTdt = (q) / (m_kg * cp_kJ / 1000.0)  # K/s

        # Arrhenius-like rate (per s) scaled by catalyst
        k = (self.k0 * np.exp(-self.Ea_R / max(1.0, (self.T+273.15)))) * (0.2 + catalyst_wt/0.6)
        k = max(k, self.base_rate)
        dXdt = k * (1.0 - self.conv)  # simple first-order to max conversion

        # integrate
        self.T += dTdt * dt_s
        self.conv = min(1.0, self.conv + dXdt * dt_s)
        self.t += dt_s
        return self.T, self.conv
