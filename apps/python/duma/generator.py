import numpy as np
from typing import Dict, Any

# Contador global de lecturas
_series_counter = 0

def _next_series() -> int:
    global _series_counter
    _series_counter += 1
    return _series_counter

def _pos_round(x: float, ndigits: int = 2) -> float:
    """No negativos, redondeo fijo."""
    return max(0.0, round(float(x), ndigits))

def _count(x: float) -> int:
    """Conteo entero no negativo para histogramas."""
    return max(0, int(round(float(x))))

def generate_duma() -> Dict[str, Any]:
    te  = np.random.normal(20, 2, 1)[0]
    hr  = np.random.normal(70, 2, 1)[0]
    pa  = np.random.normal(900, 10, 1)[0]
    p01 = np.random.normal(20, 2, 1)[0]
    p25 = np.random.normal(30, 2, 1)[0]
    p10 = np.random.normal(30, 2, 1)[0]

    h03 = np.random.normal(1000, 10, 1)[0]
    h05 = np.random.normal(1000, 10, 1)[0]
    h01 = np.random.normal(1000, 10, 1)[0]
    h25 = np.random.normal(1000, 10, 1)[0]
    h50 = np.random.normal(1000, 10, 1)[0]
    h10 = np.random.normal(1000, 10, 1)[0]

    return {
        "series": _next_series(),                     # índice de instancia
        "te":  _pos_round(te, 2),                     # °C
        "hr":  int(min(100, max(0, round(hr)))),      # % (clamp 0–100)
        "pa":  _pos_round(pa, 1),                     # hPa
        "p01": _pos_round(p01, 2),                    # µg/m³
        "p25": _pos_round(p25, 2),                    # µg/m³
        "p10": _pos_round(p10, 2),                    # µg/m³
        "h03": _count(h03),
        "h05": _count(h05),
        "h01": _count(h01),
        "h25": _count(h25),
        "h50": _count(h50),
        "h10": _count(h10),
    }

if __name__ == "__main__":
    print(generate_duma())
