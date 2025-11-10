def dosing_policy(ffa_percent: float):
    """Return (catalyst_wt%, methanol_ratio) based on FFA.
    Very simple rule-based dosing with safety bounds.
    """
    if ffa_percent >= 8.0:
        cat = 0.9
        meoh = 0.25
    elif ffa_percent >= 5.0:
        cat = 0.6
        meoh = 0.22
    else:
        cat = 0.45
        meoh = 0.20
    # safety clamps
    cat = max(0.3, min(cat, 1.2))
    meoh = max(0.18, min(meoh, 0.3))
    return cat, meoh
