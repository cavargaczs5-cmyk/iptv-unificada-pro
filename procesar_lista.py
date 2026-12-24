import re
import urllib.request
from collections import defaultdict

URLS = [
    "https://raw.githubusercontent.com/JMigue85/IPTV-SV/refs/heads/main/IPTVSV.m3u",
    "https://iptv-org.github.io/iptv/languages/spa.m3u",
    "https://www.tdtchannels.com/lists/tv.m3u8",
    "https://www.m3u.cl/lista/total.m3u",
]

EPG_HEADER = '#EXTM3U x-tvg-url="https://iptv-epg.org"'

MARCAS_REGLAS = [
    ("Pluto TV", [r"\bpluto\b", r"plu-", r"pluto\.tv"]),
    ("Plex", [r"\bplex\b", r"provider-static\.plex\.tv", r"epg\.provider\.plex\.tv"]),
    ("Rakuten TV", [r"\brakuten\b", r"rakuten\.tv", r"rakutenes", r"rakutengb", r"rakuteneu"]),
    ("Samsung TV Plus", [r"samsungtv", r"samsung\.wurl", r"jmp2\.uk/stvp", r"samsungspain", r"samsungmexico"]),
    ("Tubi", [r"\btubi\b", r"tubi\.io", r"tubi1\.apollo"]),
    ("Canela TV", [r"\bcanela\b", r"canelatv"]),
    ("FreeTV", [r"\bfreetv\b", r"mi raza canal", r"mi miedo canal", r"gritos tv"]),
    ("Runtime", [r"\brun:?time\b"]),
    ("ViX", [r"\bvix\b"]),
    ("HBO", [r"\bhbo\b", r"\bcinemax\b"]),
    ("ESPN", [r"\bespn\b"]),
    ("FOX", [r"\bfox\b", r"fox sports", r"fox deportes"]),
    ("Universal", [r"\buniversal\b", r"studio universal", r"calle 13", r"\bsyfy\b", r"usa network"]),
    ("Sony", [r"\bsony\b", r"\baxn\b"]),
    ("TNT", [r"\btnt\b", r"\bspace\b", r"\btcm\b", r"cartoon network", r"cartoonito", r"tooncast", r"adult swim"]),
    ("Discovery", [r"\bdiscovery\b", r"animal planet", r"\btlc\b", r"\bhgtv\b", r"food network", r"investigation discovery", r"discovery id"]),
    ("Disney", [r"\bdisney\b", r"national geographic", r"nat geo", r"star channel", r"\bfx\b", r"cinecanal", r"baby tv"]),
    ("Nickelodeon", [r"\bnickelodeon\b", r"nick jr", r"bob esponja", r"rugrats", r"hey arnold", r"icarly", r"kenan"]),
    ("MTV", [r"\bmtv\b", r"comedy central", r"south park", r"daria"]),
    ("AMC", [r"\bamc\b", r"europa europa", r"film & arts", r"el gourmet", r"mas chic"]),
    ("Warner", [r"\bwarner\b"]),
    ("Telemundo", [r"\btelemundo\b"]),
    ("Univision", [r"\bunivision\b", r"\bunimas\b", r"galavision", r"tlnovelas", r"distrito comedia", r"las estrellas", r"unicable", r"bandamax", r"telehit", r"\btudn\b"]),
    ("Atresmedia", [r"antena 3", r"la sexta", r"\bneox\b", r"\bnova\b", r"\bmega \(spain\)", r"atreseries", r"atrescine", r"a3cine"]),
    ("Mediaset España", [r"telecinco", r"\bcuatro\b", r"\bboing\b", r"divinity", r"energy", r"factoria de ficcion", r"be mad"]),
    ("RTVE", [r"\bla 1\b", r"\bla 2\b", r"\b24h\b", r"24 horas \(spain\)", r"teledeporte", r"\bclan\b", r"tve ", r"\brne\b", r"rtve"]),
    ("Caracol y RCN", [r"\bcaracol\b", r"\brcn\b", r"ntn24", r"win sports", r"win\+"]),
    ("Televisa / Azteca", [r"tv azteca", r"azteca ", r"az cinema", r"az corazon", r"az mundo", r"adn ?40", r"imagen tv"]),
    ("DirecTV / Movistar", [r"dsports", r"direc ?tv", r"movistar", r"sky sports", r"\bdazn\b", r"tyc sports", r"tnt sports"]),
    ("FIFA+", [r"fifa\+", r"fifaplus"]),
]
PAISES_MAP = {
    "ec": "Ecuador", "ecuador": "Ecuador",
    "ar": "Argentina", "argentina": "Argentina",
    "bo": "Bolivia", "bolivia": "Bolivia",
    "cl": "Chile", "chile": "Chile",
    "co": "Colombia", "colombia": "Colombia",
    "cr": "Costa Rica", "costa rica": "Costa Rica",
    "cu": "Cuba", "cuba": "Cuba",
    "sv": "El Salvador", "el salvador": "El Salvador",
    "es": "España", "españa": "España", "espana": "España",
    "us": "Estados Unidos", "usa": "Estados Unidos", "estados unidos": "Estados Unidos", "ee.uu.": "Estados Unidos",
    "gt": "Guatemala", "guatemala": "Guatemala",
    "hn": "Honduras", "honduras": "Honduras",
    "mx": "México", "mexico": "México", "méxico": "México",
    "ni": "Nicaragua", "nicaragua": "Nicaragua",
    "pa": "Panamá", "panama": "Panamá", "panamá": "Panamá",
    "py": "Paraguay", "paraguay": "Paraguay",
    "pe": "Perú", "peru": "Perú", "perú": "Perú",
    "pr": "Puerto Rico", "puerto rico": "Puerto Rico",
    "do": "República Dominicana", "republica dominicana": "República Dominicana", "república dominicana": "República Dominicana", "rd": "República Dominicana",
    "uy": "Uruguay", "uruguay": "Uruguay",
    "ve": "Venezuela", "venezuela": "Venezuela",
}

COMUNIDADES_ES = [
    "andalucia", "andalucía", "canarias", "cantabria", "castilla-la mancha",
    "castilla y leon", "castilla y león", "cataluna", "cataluña", "c. de madrid",
    "madrid", "c. foral de navarra", "navarra", "c. valenciana", "valencia",
    "extremadura", "galicia", "illes balears", "baleares", "la rioja",
    "melilla", "pais vasco", "país vasco", "p. de asturias", "asturias",
    "r. de murcia", "murcia", "ceuta", "aragon", "aragón"
]

CATEGORIAS_REGLAS = [
    ("Anime", [r"\banime\b", r"animacion japonesa", r"locomotion", r"energeek", r"naruto", r"dragon ball", r"one piece", r"yu-gi-oh", r"shin-?chan", r"detective conan", r"beyblade"]),
    ("Deportes", [r"deport", r"sport", r"futbol", r"fútbol", r"liga", r"gol\b", r"racing", r"motor", r"ufc", r"mma", r"boxing", r"poker", r"tennis", r"golf", r"billiards", r"esport", r"turf", r"hipodromo"]),
    ("Música", [r"music", r"música", r"musicales", r"radio\b", r"fm\b", r"hits", r"vevo", r"pop\b", r"rock\b", r"salsa", r"cumbia", r"vallenat", r"k-?pop", r"retro music", r"concert", r"concierto"]),
    ("Infantil", [r"infantil", r"kids", r"niños", r"baby", r"cartoon", r"toon", r"pocoyo", r"pocoyó", r"caillou", r"plim plim", r"semillitas", r"pitufo", r"abeja maya", r"peque", r"xabarin", r"sx3"]),
    ("Noticias", [r"noticia", r"news", r"informativo", r"24/7 canal", r"24 horas", r"cnn", r"euronews", r"france 24", r"dw ", r"rt ", r"telesur", r"ntn24", r"negocios", r"parlamento", r"congreso", r"senado", r"justicia", r"legislative", r"legislativa"]),
    ("Cine y Películas", [r"\bcine\b", r"pelicula", r"película", r"movie", r"film", r"western", r"terror", r"horror", r"suspenso", r"accion", r"acción"]),
    ("Series y Novelas", [r"\bserie", r"novela", r"drama", r"dorama", r"k-drama", r"comedia", r"comedy", r"rebelde", r"chavo", r"chespirito", r"simpson"]),
    ("Cultura y Documentales", [r"documental", r"documentary", r"cultura", r"culture", r"historia", r"history", r"ciencia", r"science", r"naturaleza", r"nature", r"travel", r"turismo", r"educa", r"education", r"platzi", r"agro", r"campo"]),
    ("Religión", [r"religio", r"religió", r"cristo", r"jesus", r"jesús", r"dios", r"iglesia", r"ewtn", r"enlace", r"bethel", r"advent", r"mana", r"maná", r"fe\b", r"bendicion", r"bendición", r"catholic", r"evangel"]),
    ("Entretenimiento", [r"entretenimiento", r"entertainment", r"fashion", r"moda", r"lifestyle", r"cocina", r"cooking", r"gourmet", r"humor", r"reality", r"show"]),
]

def limpiar_nombre(nombre):
    n = nombre.strip()
    n = re.sub(r"\[[^\]]*\]", "", n)
    n = re.sub(r"\((?:1080p|720p|576p|480p|360p|240p|1080i|SD|HD|FHD|UHD|4K|Auto|ES|EN|PT|FR|IT|DE|LAT|SUB|Local|Nacional|Public|Geo-blocked|Not 24/7|No 24/7|Inestable|Dailymotion|YouTube|Twitch|Kick)\)", "", n, flags=re.IGNORECASE)
    n = re.sub(r"\b(?:1080p|720p|576p|480p|360p|240p|1080i|FHD|UHD|4K|HD|SD)\b\s*$", "", n, flags=re.IGNORECASE)
    n = re.sub(r"\s+", " ", n).strip(" -|:")
    return n if n else nombre.strip()
def detectar_marca(texto_busqueda):
    for marca, patrones in MARCAS_REGLAS:
        for pat in patrones:
            if re.search(pat, texto_busqueda, re.IGNORECASE):
                return marca
    return None

def detectar_pais(tvg_id, grupo_orig, nombre_orig, url):
    m = re.search(r"\.([a-z]{2})(?:@|$)", tvg_id.lower())
    if m and m.group(1) in PAISES_MAP:
        return PAISES_MAP[m.group(1)]

    g_low = grupo_orig.lower()
    if any(com in g_low for com in COMUNIDADES_ES) or "tdtchannels" in url.lower():
        return "España"
    if "m3u.cl" in url.lower() and ".cl" in tvg_id.lower():
        return "Chile"

    for clave, pais in PAISES_MAP.items():
        if len(clave) > 2 and re.search(r"\b" + re.escape(clave) + r"\b", g_low):
            return pais

    n_low = nombre_orig.lower()
    m_par = re.search(r"\(([^)]+)\)", n_low)
    if m_par:
        contenido = m_par.group(1).strip()
        if contenido in PAISES_MAP:
            return PAISES_MAP[contenido]

    m_cod = re.search(r"\b(ec|ar|bo|cl|co|cr|cu|sv|es|gt|hn|mx|ni|pa|py|pe|pr|do|uy|ve)\b", n_low)
    if m_cod and m_cod.group(1) in PAISES_MAP:
        return PAISES_MAP[m_cod.group(1)]

    return None

def detectar_categoria(texto_busqueda):
    for cat, patrones in CATEGORIAS_REGLAS:
        for pat in patrones:
            if re.search(pat, texto_busqueda, re.IGNORECASE):
                return cat
    return "General"

def puntaje_calidad(nombre_orig, url):
    pts = 0
    if url.startswith("https://"):
        pts += 10
    if re.search(r"\b(1080p|FHD|HD|720p)\b", nombre_orig, re.IGNORECASE):
        pts += 5
    if re.search(r"\[Opc\.\s*[2-9]\]", nombre_orig, re.IGNORECASE):
        pts -= 3
    if any(dom in url.lower() for dom in ["youtube.com", "dailymotion.com", "twitch.tv", "kick.com"]):
        pts -= 8
    return pts

def descargar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=35) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def procesar():
    urls_vistas = set()
    canales_por_nombre = {}

    for src_url in URLS:
        try:
            contenido = descargar(src_url)
        except Exception as e:
            print(f"Error descargando {src_url}: {e}")
            continue

        lineas = [l.strip() for l in contenido.splitlines() if l.strip()]
        i = 0
        while i < len(lineas):
            linea = lineas[i]
            if linea.startswith("#EXTINF:"):
                extras = []
                j = i + 1
                while j < len(lineas) and lineas[j].startswith("#"):
                    if not lineas[j].startswith("#EXTINF:"):
                        extras.append(lineas[j])
                    j += 1
                if j < len(lineas) and not lineas[j].startswith("#"):
                    stream_url = lineas[j]
                    i = j
                else:
                    i += 1
                    continue

                if stream_url in urls_vistas:
                    i += 1
                    continue
                urls_vistas.add(stream_url)

                partes = linea.split(",", 1)
                meta = partes[0]
                nombre_orig = partes[1].strip() if len(partes) > 1 else "Sin Nombre"

                m_id = re.search(r'tvg-id="([^"]*)"', meta)
                m_logo = re.search(r'tvg-logo="([^"]*)"', meta)
                m_grp = re.search(r'group-title="([^"]*)"', meta)

                tvg_id = m_id.group(1) if m_id else ""
                tvg_logo = m_logo.group(1) if m_logo else ""
                grupo_orig = m_grp.group(1) if m_grp else ""

                nombre_limpio = limpiar_nombre(nombre_orig)
                texto_busqueda = f"{nombre_orig} {grupo_orig} {tvg_id} {stream_url}"

                marca = detectar_marca(texto_busqueda)
                if marca:
                    tipo, grupo_final = "MARCA", marca
                else:
                    pais = detectar_pais(tvg_id, grupo_orig, nombre_orig, src_url)
                    if pais:
                        tipo, grupo_final = ("ECUADOR", "Ecuador") if pais == "Ecuador" else ("PAIS", pais)
                    else:
                        cat = detectar_categoria(texto_busqueda)
                        tipo, grupo_final = ("GENERAL", "General") if cat == "General" else ("CATEGORIA", cat)

                clave_dedup = f"{grupo_final.lower()}::{nombre_limpio.lower()}"
                pts = puntaje_calidad(nombre_orig, stream_url)

                entrada = {
                    "nombre": nombre_limpio,
                    "tvg_id": tvg_id,
                    "tvg_logo": tvg_logo,
                    "grupo": grupo_final,
                    "tipo": tipo,
                    "extras": extras,
                    "url": stream_url,
                    "pts": pts,
                }

                if clave_dedup not in canales_por_nombre or pts > canales_por_nombre[clave_dedup]["pts"]:
                    canales_por_nombre[clave_dedup] = entrada
            i += 1

    grupos = defaultdict(list)
    tipos_grupo = {}
    for item in canales_por_nombre.values():
        grupos[item["grupo"]].append(item)
        tipos_grupo[item["grupo"]] = item["tipo"]

    grupos_validos = defaultdict(list)
    for grp, lista in grupos.items():
        if grp != "General" and len(lista) < 10:
            for item in lista:
                item["grupo"] = "General"
                grupos_validos["General"].append(item)
            tipos_grupo["General"] = "GENERAL"
        else:
            grupos_validos[grp].extend(lista)

    ecuador = ["Ecuador"] if "Ecuador" in grupos_validos else []
    paises = sorted([g for g in grupos_validos if tipos_grupo.get(g) == "PAIS"])
    marcas = sorted([g for g in grupos_validos if tipos_grupo.get(g) == "MARCA"])
    categorias = sorted([g for g in grupos_validos if tipos_grupo.get(g) == "CATEGORIA"])
    general = ["General"] if "General" in grupos_validos else []

    orden_grupos = (ecuador + paises + marcas + categorias + general)[:100]

    salida = [EPG_HEADER, ""]
    for grp in orden_grupos:
        canales = sorted(grupos_validos[grp], key=lambda x: x["nombre"].lower())
        for c in canales:
            attrs = []
            if c["tvg_id"]:
                attrs.append(f'tvg-id="{c["tvg_id"]}"')
            if c["tvg_logo"]:
                attrs.append(f'tvg-logo="{c["tvg_logo"]}"')
            attrs.append(f'group-title="{grp}"')
            attr_str = " " + " ".join(attrs)
            salida.append(f'#EXTINF:-1{attr_str},{c["nombre"]}')
            for ex in c["extras"]:
                salida.append(ex)
            salida.append(c["url"])
            salida.append("")

    with open("lista_unificada.m3u", "w", encoding="utf-8") as f:
        f.write("\n".join(salida))

    print(f"Generado con éxito: {len(orden_grupos)} grupos y {sum(len(grupos_validos[g]) for g in orden_grupos)} canales.")

if __name__ == "__main__":
    procesar()
