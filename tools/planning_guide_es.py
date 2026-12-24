"""Spanish edition of the planning guide: 'Guía para planificar su cacería en Pakistán 2027–28'.

Run: python3 tools/planning_guide_es.py [fontdir]
Reuses the styles and helpers of planning_guide.py; only the text differs.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import planning_guide as G
from planning_guide import P, bullets, table, callout, IMG, W, H, M, A4, mm, st
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Spacer, NextPageTemplate, PageBreak, Image

OUT = os.path.join(G.ROOT, "assets", "downloads", "hvs-guia-caza-pakistan-2027-28.pdf")
TITLE = "Guía para planificar su cacería en Pakistán 2027–28"
COVER_IMG = "gallery-06-1200.jpg"   # cover photo (cropped to fill the top of the page)
HUNTS_IMG = "gallery-10-800.jpg"    # photo on page 3


def cover_crop(name, ratio):
    """Centre-crop a photo to the cover box's width/height ratio, so it fills the box with no bands."""
    from PIL import Image as PI
    im = PI.open(IMG(name)).convert("RGB")
    w, h = im.size
    if w / h > ratio:
        nw = int(h * ratio); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w / ratio); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    # smooth fade of the bottom quarter into the page colour (baked into the photo: no banding)
    w, h = im.size; fade = int(h * 0.28)
    grad = PI.linear_gradient("L").resize((w, fade))          # 0 at top → 255 at bottom
    solid = PI.new("RGB", (w, fade), (0x1B, 0x21, 0x1E))
    im.paste(solid, (0, h - fade), grad)
    out = "/tmp/hvs-cover-es.jpg"; im.save(out, quality=92)
    return out


def cover(c, doc):
    c.saveState()
    c.setFillColor(G.FIELD); c.rect(0, 0, W, H, fill=1, stroke=0)
    ih = H * 0.56
    c.drawImage(cover_crop(COVER_IMG, W / ih), 0, H - ih, width=W, height=ih, mask=None)
    c.setFillColor(G.FIELD); c.rect(0, 0, W, H - ih, fill=1, stroke=0)
    y = H - ih - 20 * mm
    c.setFillColor(G.BRASS); c.setFont("Sans-Bold", 9); c.drawString(M, y, "GUÍA GRATUITA  ·  TEMPORADA 2027–28")
    c.setFillColor(G.INK); c.setFont("Display", 38)
    c.drawString(M, y - 17 * mm, "Cazar en Pakistán:")
    c.drawString(M, y - 32 * mm, "guía de planificación")
    c.setFont("Sans", 12.5); c.setFillColor(G.MUTED)
    for i, l in enumerate(["Especies, temporadas, precios, permisos, rifle, viaje y reserva:",
                           "todo lo necesario para planificar una cacería de montaña en Pakistán."]):
        c.drawString(M, y - 45 * mm - i * 6 * mm, l)
    c.setStrokeColor(G.BRASS); c.setLineWidth(0.8); c.line(M, 30 * mm, W - M, 30 * mm)
    c.setFillColor(G.INK); c.setFont("Sans-Bold", 11); c.drawString(M, 22 * mm, "HUNT VENTURE SAFARIS")
    c.setFont("Sans", 9); c.setFillColor(G.MUTED)
    c.drawString(M, 16.5 * mm, "Expertos en caza en Pakistán desde 1996  ·  Gilgit, Gilgit-Baltistán  ·  Licencia ID-2087")
    c.drawRightString(W - M, 22 * mm, "huntventuresafaris.com/es/")
    c.restoreState()


def inner(c, doc):
    c.saveState()
    c.setFillColor(G.PAPER); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(G.FIELD); c.rect(0, H - 11 * mm, W, 11 * mm, fill=1, stroke=0)
    c.setFillColor(G.INK); c.setFont("Sans-Bold", 7.5); c.drawString(M, H - 7 * mm, "HUNT VENTURE SAFARIS")
    c.setFillColor(G.MUTED); c.setFont("Sans", 7.5); c.drawRightString(W - M, H - 7 * mm, TITLE)
    c.setStrokeColor(G.RULE); c.setLineWidth(0.5); c.line(M, 14 * mm, W - M, 14 * mm)
    c.setFillColor(G.SOFT); c.setFont("Sans", 7.5)
    c.drawString(M, 9.5 * mm, "huntventuresafaris.com/es/  ·  WhatsApp +92 311 166 7829  ·  huntventuresafaris@gmail.com")
    c.drawRightString(W - M, 9.5 * mm, str(doc.page))
    c.restoreState()


def build():
    doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=M, rightMargin=M, topMargin=20 * mm, bottomMargin=20 * mm,
                          title=TITLE, author="Hunt Venture Safaris (Pvt) Limited", lang="es-ES",
                          subject="Caza de trofeo en Pakistán: especies, temporadas, precios, permisos, rifle, viaje y reserva",
                          keywords="caza en Pakistán, markhor, íbice, carnero azul, urial, planificar cacería")
    fr = Frame(M, 20 * mm, W - 2 * M, H - 40 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate("cover", frames=[Frame(0, 0, W, H)], onPage=cover),
                          PageTemplate("inner", frames=[fr], onPage=inner)])
    CW = W - 2 * M
    s = [NextPageTemplate("inner"), PageBreak()]

    # 1. Bienvenida
    s += [P("BIENVENIDA", "eyebrow"), P("Planificar una cacería en Pakistán", "h1"),
          P("Pakistán ofrece algunas de las cacerías de montaña más buscadas del mundo: tres markhor, íbice del Himalaya, carnero azul, "
            "íbice de Sind y urial, todas en zonas de caza gestionadas por las comunidades y con permisos de trofeo del gobierno. Esta guía "
            "explica cómo funciona una cacería, desde elegir la especie hasta llevar el trofeo a casa.", "lede"),
          P("Hunt Venture Safaris (Pvt) Limited es una empresa familiar con sede en Gilgit, Gilgit-Baltistán. Organizamos cacerías en "
            "el Karakórum, el Himalaya y el Hindu Kush desde 1996, con la licencia de operador turístico del gobierno ID-2087, registrada "
            "en la SECP y en el Departamento de Servicios Turísticos en 2019. Nuestro director general, Naeem Ud Din, es cazador "
            "profesional y dirige nuestras cacerías en el campo."),
          P("En esta guía", "h2")]
    s += bullets(["<b>1.</b> Las cacerías: siete especies y dónde viven", "<b>2.</b> Temporadas y mejor época",
                  "<b>3.</b> Precios: cuánto cuesta una cacería", "<b>4.</b> Subastas de permisos de markhor",
                  "<b>5.</b> Permisos, CITES y exportación del trofeo", "<b>6.</b> Viajar con su rifle",
                  "<b>7.</b> Viaje, forma física y equipo", "<b>8.</b> Condiciones de reserva y calendario de planificación"])
    s += [Spacer(1, 4 * mm),
          callout("<b>¿Es legal cazar en Pakistán?</b> Sí. Los cazadores extranjeros pueden cazar legalmente en Pakistán con un permiso "
                  "de trofeo del gobierno, comprado en una subasta o asignación oficial, y un outfitter pakistaní con licencia. Los permisos "
                  "se limitan a un cupo fijo de machos maduros por temporada, y cerca del 80 % del precio de cada permiso de markhor va a la "
                  "comunidad local.")]

    # 2. Cacerías
    s += [PageBreak(), P("1. LAS CACERÍAS", "eyebrow"), P("Siete cacerías en cuatro regiones", "h1"),
          table([["Cacería", "Región y zona", "Mejor época", "Duración"],
                 ["Markhor de Astore", "Gilgit-Baltistán: Nagar, Skardu, Astore, Gilgit, Bunji, Kargah", "Med. nov. – med. feb.", "20 días (15 de caza)"],
                 ["Markhor de Cachemira", "Khyber Pakhtunkhwa: Toshi Shasha y Gehrait, Bajo Chitral", "Dic. – feb.", "Unos 12 días"],
                 ["Íbice del Himalaya", "Gilgit-Baltistán: Alto Hunza", "Med. nov. – med. feb.", "10–12 días"],
                 ["Carnero azul", "Gilgit-Baltistán: valle de Shimshal, Hunza", "Nov., mar. y abr.", "15–16 días"],
                 ["Íbice de Sind + urial de Blanford", "Sind – Baluchistán: Dureji", "Dic. – ene.", "9 días"],
                 ["Markhor de Suleiman", "Baluchistán: Torghar y la cordillera de Suleiman", "Dic. – feb.", "Unos 10 días"],
                 ["Urial del Punjab", "Punjab: Kala Bagh, Jhelum, Padri", "Dic. – mar.", "Hasta 5 días de caza"]],
                [38 * mm, 74 * mm, 30 * mm, CW - 142 * mm]),
          Spacer(1, 3 * mm),
          P("Las cacerías del norte", "h2"),
          P("El <b>markhor</b> es el animal nacional de Pakistán y el gran premio de cualquier cacería aquí. El <b>markhor de Astore</b>, "
            "de cuernos abiertos, se caza en Gilgit-Baltistán y el <b>markhor de Cachemira</b> en Chitral; ambos viven en cortados "
            "empinados y bajan en invierno. El <b>íbice del Himalaya</b> es la cacería clásica de alta montaña, con largos cuernos en arco, "
            "entre 2.500 y 4.700 m en Hunza. El <b>carnero azul</b> se caza en el remoto valle de Shimshal, tras dos días de caminata."),
          P("Las cacerías del sur", "h2"),
          P("Los montes secos del sur son más bajos y suaves. El <b>markhor de Suleiman</b> de Baluchistán lleva cuernos rectos en "
            "sacacorchos. Dureji, en la frontera entre Sind y Baluchistán, ofrece el <b>íbice de Sind</b> y el <b>urial de Blanford</b> en "
            "un solo viaje, y el <b>urial del Punjab</b> se caza en la Salt Range."),
          Spacer(1, 2 * mm),
          Image(IMG(HUNTS_IMG), width=CW, height=CW * 0.42, kind="proportional")]

    # 3. Temporadas
    s += [PageBreak(), P("2. TEMPORADAS", "eyebrow"), P("Cuándo ir", "h1"),
          P("En Pakistán se caza en invierno. La nieve hace bajar a la caza de montaña, los machos están en celo y los días son "
            "despejados. Las fechas de cada temporada se fijan por notificación oficial cada año y pueden cambiar.", "lede"),
          table([["Cacería", "Periodo legal 2027–28", "Recomendado", "Altitud"],
                 ["Markhor de Astore", "15 oct. – 30 abr.", "Med. nov. – med. feb.", "2.500–4.700 m"],
                 ["Markhor de Cachemira", "Según notificación de KP", "Dic. – feb.", "1.500–3.500 m"],
                 ["Íbice del Himalaya", "1 nov. – 26 abr.", "Med. nov. – med. feb.", "2.500–4.700 m"],
                 ["Carnero azul", "1 nov. – 30 abr.", "Nov., mar. y abr.", "3.200–4.500 m"],
                 ["Íbice de Sind + urial de Blanford", "1 nov. – 30 abr.", "Dic. – ene.", "Montes bajos"],
                 ["Markhor de Suleiman", "Según notificación de Baluchistán", "Dic. – feb.", "Montes bajos y medios"],
                 ["Urial del Punjab", "A consultar", "Dic. – mar.", "Montes bajos"]],
                [46 * mm, 46 * mm, 38 * mm, CW - 130 * mm]),
          P("El tiempo", "h2"),
          P("En Gilgit-Baltistán, los días de invierno pueden ser soleados y secos, pero las noches en el campamento bajan muy por debajo "
            "de cero y la nieve puede cerrar carreteras y cancelar el vuelo de montaña. En el sur, diciembre y enero traen días templados "
            "y noches frescas. Cuente con uno o dos días de margen antes y después de la cacería."),
          P("Con cuánta antelación reservar", "h2"),
          P("Los permisos de markhor y carnero azul son pocos y se comprometen pronto, a menudo con un año de antelación. El íbice y las "
            "cacerías del sur son más flexibles, pero las mejores fechas de diciembre y enero se llenan primero. Díganos la especie y el "
            "mes que prefiere cuanto antes.")]

    # 4. Precios
    s += [PageBreak(), P("3. PRECIOS", "eyebrow"), P("Cuánto cuesta una cacería", "h1"),
          P("Nuestras tarifas 2027–28 por cazador. Cada precio incluye el permiso de trofeo de un animal.", "lede"),
          table([["Cacería", "Precio por cazador"],
                 ["Íbice del Himalaya", "desde 26.800 USD"],
                 ["Carnero azul", "desde 57.400 USD"],
                 ["Íbice de Sind + urial de Blanford (combinada)", "desde 61.000 USD"],
                 ["Solo íbice de Sind / solo urial de Blanford", "desde 42.000 USD / 49.000 USD"],
                 ["Markhor de Astore, de Cachemira y de Suleiman", "A consultar, tras la subasta oficial de permisos"],
                 ["Urial del Punjab", "A consultar"],
                 ["Acompañante que no caza", "5.000 USD"]],
                [95 * mm, CW - 95 * mm]),
          P("Incluido", "h2")]
    s += bullets(["Permiso de trofeo de un animal y licencia de caza provincial",
                  "Guía de montaña con licencia y cazador profesional, guía de caza local, cocinero y personal de apoyo",
                  "Hoteles y campamentos de caza en pensión completa, con tiendas y equipo de acampada",
                  "Traslados del aeropuerto y todo el transporte en Pakistán; vuelos de ida y vuelta Islamabad–Gilgit (todoterreno si se cancelan)",
                  "Documentos de importación y exportación del rifle, carta de apoyo para el visado",
                  "Desollado, salado y embalaje del trofeo"])
    s += [P("No incluido", "h2")]
    s += bullets(["Vuelos internacionales y exceso de equipaje", "Envío del trofeo, aduana y la importación en su país",
                  "Seguro de viaje, médico y de rescate", "Propinas y gastos personales"])
    s += [Spacer(1, 2 * mm),
          P("Por qué los precios varían tanto: el permiso de trofeo es la mayor parte del coste. Un permiso de íbice del Himalaya se vende "
            "por unos 11.500–13.200 USD en la subasta, mientras que uno de markhor se vende por 260.000 USD o más. Los precios más bajos que "
            "vea en otros sitios suelen dejar fuera el permiso, la licencia o los vuelos; pida a cualquier outfitter la lista completa de "
            "lo que incluye.", "note")]

    # 5. Subastas
    s += [PageBreak(), P("4. SUBASTAS DE PERMISOS DE MARKHOR", "eyebrow"), P("Cómo se venden los permisos de markhor", "h1"),
          P("Cada provincia vende unos pocos permisos de markhor en subasta pública a principios de otoño. Pujan los outfitters con "
            "licencia, y la puja ganadora marca la mayor parte del precio de la cacería. Por eso cotizamos las cacerías de markhor una vez "
            "asegurado el permiso de la temporada.", "lede"),
          P("Markhor de Astore, Gilgit-Baltistán", "h2"),
          table([["Temporada", "Permisos", "Precio de salida", "Pujas ganadoras"],
                 ["2026–27", "3", "200.000 USD", "356.000 · 301.000 · 294.000 USD"],
                 ["2025–26", "4", "200.000 USD", "370.000 · 286.000 · 270.000 · 240.000 USD"],
                 ["2024–25", "4", "150.000 USD", "161.000 USD (puja más alta)"]],
                [26 * mm, 22 * mm, 32 * mm, CW - 80 * mm]),
          P("Markhor de Cachemira, Khyber Pakhtunkhwa, 2026–27", "h2"),
          table([["Reserva", "Puja ganadora"],
                 ["Toshi-II, Chitral", "335.600 USD"], ["Toshi-I, Chitral", "320.600 USD"],
                 ["Kigah Khwar, Kohistán", "295.600 USD"], ["Gahirat Gol, Chitral", "260.000 USD"]],
                [70 * mm, CW - 70 * mm]),
          P("Markhor de Suleiman, Baluchistán", "h2"),
          P("Baluchistán emite unas cuatro licencias al año. Un permiso de 2023–24 se vendió por un récord de 245.000 USD."),
          P("Fuentes: información publicada en Dawn, 2023–2026. Los enlaces completos están en nuestra web.", "note"),
          Spacer(1, 2 * mm),
          callout("<b>Nuestra previsión para 2027–28:</b> esperamos que la mayoría de los permisos de markhor de Astore y de Cachemira se "
                  "vendan entre 250.000 y 350.000 USD. Si nos dice antes de la subasta de otoño qué markhor quiere, podemos pujar por la "
                  "reserva adecuada en su nombre.")]

    # 6. Permisos, CITES, exportación, rifle
    s += [PageBreak(), P("5. PERMISOS Y EXPORTACIÓN", "eyebrow"), P("Permisos, CITES y su trofeo", "h1"),
          P("Nosotros compramos el permiso de trofeo, pagamos la licencia de caza provincial y completamos los trámites del permiso en "
            "Pakistán. Solo compramos permisos exportables para cazadores extranjeros, de modo que su trofeo pueda salir de Pakistán legalmente."),
          P("La mayoría de nuestras especies están incluidas en CITES. Pakistán emite el documento de exportación; su país puede exigir "
            "un permiso de importación antes de que llegue el trofeo, y las normas cambian de un país a otro. Solicite pronto su permiso "
            "de importación: puede tardar meses."),
          P("El trofeo, paso a paso", "h2")]
    s += bullets(["En el campo: el desollado, el salado y el embalaje están incluidos.",
                  "Después de la cacería: los papeles de exportación, la inspección y el envío se organizan con un agente autorizado; "
                  "el envío y la aduana se pagan aparte.",
                  "En su país: despacho por sus autoridades de fauna y aduanas, con su permiso de importación cuando se exija."])
    s += [Spacer(1, 5 * mm), P("6. SU RIFLE", "eyebrow"), P("Viajar a Pakistán con su rifle", "h2"),
          P("Puede traer su propio rifle de caza. Los documentos de importación y exportación del arma están incluidos en todos los "
            "paquetes, y los tramitamos con las autoridades antes de su viaje. Necesitamos, con antelación:")]
    s += bullets(["una copia de su pasaporte", "marca, modelo, calibre y número de serie de cada rifle",
                  "el tipo y la cantidad de munición", "sus vuelos de llegada y salida"])
    s += [P("Usted se encarga de las normas de exportación de su país, de la política de armas de su aerolínea y de las normas de "
            "cualquier país de tránsito. ¿Prefiere no viajar con rifle? Pregúntenos por usar uno en Pakistán.")]

    # 7. Viaje, forma física, equipo
    s += [PageBreak(), P("7. VIAJE Y EQUIPO", "eyebrow"), P("Cómo llegar y cómo prepararse", "h1"),
          table([["Cacería", "Inicio y fin", "Cómo se llega a la zona de caza"],
                 ["Markhor de Astore, íbice, carnero azul", "Islamabad", "Vuelo a Gilgit (una hora aprox.) o por la autopista del Karakórum en todoterreno"],
                 ["Markhor de Cachemira", "Islamabad", "Vuelo a Chitral, o por carretera por el túnel de Lowari; helicóptero privado bajo petición"],
                 ["Markhor de Suleiman", "Islamabad", "Vuelo a Quetta y después por carretera con los guardas de la comunidad"],
                 ["Íbice de Sind + urial de Blanford", "Karachi", "Por carretera hasta el campamento de Dureji"]],
                [50 * mm, 28 * mm, CW - 78 * mm]),
          P("Consejos prácticos de viaje", "h2")]
    s += bullets(["Reserve billetes internacionales con cambios y deje un día de margen antes del vuelo de vuelta.",
                  "Le ayudamos con el visado de Pakistán; la mayoría de los viajeros lo solicita en línea en visa.nadra.gov.pk.",
                  "Equipaje de hasta 50 kg o dos bolsas de viaje; las bolsas blandas viajan mejor en los pequeños vuelos de montaña.",
                  "Contrate un seguro que cubra la caza en altitud hasta 4.700 m, la evacuación y la cancelación."])
    s += [P("Forma física", "h2"),
          P("Las cacerías de montaña son a pie, por pedreras y roca empinadas. No hace falta ser escalador, pero debe poder caminar cuesta "
            "arriba varias horas al día. Entrene con caminatas por el monte con una mochila ligera durante dos o tres meses antes de venir. "
            "Nuestros guías marcan el ritmo y planifican cada rececho según usted."),
          P("Lista de equipo", "h2")]
    kit = [["Ropa", "Capas base e intermedias, chaqueta de abrigo, cortavientos impermeable, gorro y guantes de abrigo, polainas"],
           ["Botas", "Botas de montaña hechas, con sujeción del tobillo y suela rígida"],
           ["Óptica", "Prismáticos, telémetro y telescopio terrestre si lo tiene"],
           ["Rifle", "Su rifle de caza, tarado, con una correa firme y funda blanda para la montaña"],
           ["Personal", "Gafas de sol, crema solar, frontal, su medicación, cantimplora, mochila pequeña"]]
    s += [table([["Qué", "Qué traer"]] + kit, [30 * mm, CW - 30 * mm])]

    # 8. Reserva
    s += [PageBreak(), P("8. RESERVA", "eyebrow"), P("Condiciones de reserva", "h1")]
    terms = [["Depósito", "Un depósito del 50 % confirma su cacería y asegura sus fechas."],
             ["Resto", "El 50 % restante se paga 20 días antes del inicio de la cacería."],
             ["Si usted cancela", "El depósito no es reembolsable."],
             ["Si no se emite el permiso", "Si el gobierno no emite el permiso o cancela la cacería, su pago pasa a la temporada siguiente."],
             ["Si no cobra un trofeo", "Si el mal tiempo o la falta de un trofeo de buen tamaño se lo impiden, puede quedarse o volver en el plazo de un mes para intentarlo de nuevo. Si aun así no cobra un trofeo, usted elige: un reembolso o su cacería reservada para la temporada siguiente."]]
    s += [table([["Condición", ""]] + terms, [45 * mm, CW - 45 * mm]), P("Su calendario de planificación", "h2")]
    s += [table([["Cuándo", "Qué ocurre"],
                 ["12–9 meses antes", "Elija especie y mes y pida presupuesto. Para el markhor, avísenos antes de la subasta de otoño."],
                 ["Tras la subasta", "Confirmamos el permiso y el precio completo; usted paga el depósito del 50 %."],
                 ["6–3 meses antes", "Envíe los datos del rifle y del pasaporte; solicite el permiso de importación CITES de su país si hace falta; reserve los vuelos."],
                 ["2 meses antes", "Solicite el visado de Pakistán con nuestra carta de apoyo; contrate el seguro."],
                 ["20 días antes", "Pague el resto."],
                 ["Llegada", "Le recibimos en el aeropuerto y nos ocupamos de todo a partir de ahí."]],
                [38 * mm, CW - 38 * mm]),
          Spacer(1, 6 * mm),
          callout("<b>¿Listo para planificar su cacería?</b><br/>WhatsApp, 24 horas: +92 311 166 7829 &nbsp;·&nbsp; Teléfono: +92 300 989 3205<br/>"
                  "Correo: huntventuresafaris@gmail.com &nbsp;·&nbsp; Web: huntventuresafaris.com/es/planificar-caceria/<br/>"
                  "Oficina: Hotel Riveria, River View Road, Chinar Bagh, Gilgit 15100, Gilgit-Baltistán, Pakistán (abierta 24 horas)"),
          Spacer(1, 4 * mm),
          P("Los precios, temporadas y cifras de permisos eran correctos en la fecha de redacción (diciembre de 2026) y pueden cambiar. "
            "Las fechas de temporada siguen las notificaciones oficiales del gobierno. Esta guía es información general, no asesoramiento "
            "legal sobre las normas de importación de armas o fauna de su país.", "note")]
    doc.build(s)
    print("Wrote", OUT, os.path.getsize(OUT) // 1024, "KB")


if __name__ == "__main__":
    build()
