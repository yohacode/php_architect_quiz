def xp(xp_value: float):
    """Return a safe XP value as a non-negative float."""
    try:
        xp_value = float(xp_value)
    except (TypeError, ValueError):
        xp_value = 0.0
    return xp_value if xp_value >= 0 else 0.0


def ensure_progress(progress=None):
    """Ensure progress contains an XP entry."""
    if progress is None:
        progress = {}
    progress.setdefault('xp', 0.0)
    return progress
 
