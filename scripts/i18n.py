"""Piezas comunes para los SVG que alternan español / inglés (8 s cada idioma)."""
CYCLE = "16s"
_ANIM = {
    "es": ("1;1;0;0;1", "0;0.47;0.5;0.97;1"),
    "en": ("0;0;1;1;0;0", "0;0.5;0.53;0.94;0.97;1"),
}

def lang(code, body):
    """Grupo visible solo durante el turno de su idioma."""
    values, times = _ANIM[code]
    return (f'<g opacity="{1 if code == "es" else 0}"><animate attributeName="opacity" values="{values}" '
            f'keyTimes="{times}" dur="{CYCLE}" repeatCount="indefinite"/>{body}</g>')

def badge(x, y):
    """Indicador ES / EN (116x28) que resalta el idioma que se está mostrando."""
    f = 'font-family="Verdana, sans-serif" font-size="12" font-weight="bold" text-anchor="middle"'
    def state(code):
        on = 40 if code == "es" else 76
        es, en = ("#3E2723", "#F2E3C6") if code == "es" else ("#F2E3C6", "#3E2723")
        return lang(code, f'<rect x="{on}" y="4" width="34" height="20" rx="10" fill="#E8B04F"/>'
                          f'<text x="57" y="18" {f} fill="{es}">ES</text><text x="93" y="18" {f} fill="{en}">EN</text>')
    return (f'<g transform="translate({x} {y})"><rect width="116" height="28" rx="14" fill="#3E2723" stroke="#E8B04F" stroke-opacity=".6"/>'
            f'<text x="21" y="19" {f} fill="#E8B04F">&#8644;</text>{state("es")}{state("en")}'
            # barra de progreso: se llena en 8 s y al completarse cambia el idioma
            f'<rect x="8" y="33" width="100" height="5" rx="2.5" fill="#7A5646"/>'
            f'<rect x="8" y="33" width="0" height="5" rx="2.5" fill="#E8B04F">'
            f'<animate attributeName="width" values="0;100;0;100" keyTimes="0;0.5;0.5;1" dur="{CYCLE}" repeatCount="indefinite"/></rect></g>')
