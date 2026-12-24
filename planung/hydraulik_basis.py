import math
def lam_col(w, d, k, nu):
    """Rohrreibungszahl: laminar 64/Re, sonst Colebrook-White"""
    Re = w*d/nu
    if Re < 2320: return 64/Re, Re
    l = .03
    for _ in range(40): l = (-2*math.log10(2.51/(Re*math.sqrt(l))+k/(3.71*d)))**-2
    return l, Re
