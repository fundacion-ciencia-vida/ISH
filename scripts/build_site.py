from __future__ import annotations

import hashlib
import json
import os
import re
from html import escape
from pathlib import Path
from urllib.parse import urlparse

try:
    from .content_store import collection_item_complete, load_content_bundle, sanitize_rich_html
except ImportError:
    from content_store import collection_item_complete, load_content_bundle, sanitize_rich_html


ROOT = Path(os.environ.get("ISH_SOURCE_ROOT", Path(__file__).resolve().parents[1])).resolve()
OUTPUT_ROOT = Path(os.environ.get("ISH_OUTPUT_ROOT", ROOT)).resolve()

SITE_URL = os.environ.get("SITE_URL", "https://fundacion-ciencia-vida.github.io/ISH").rstrip("/")
STYLESHEET = "styles.min.css"
FONTSHEET = "fonts.min.css"
SCRIPT = "script.min.js"

OG_IMAGES: dict[str, str] = {
    "home": "ui/social-preview.jpg",
    "about": "ui/social-preview.jpg",
    "former": "ui/social-preview.jpg",
    "communications": "ui/social-preview.jpg",
    "ich2026": "ich2026/ich2026-logo-landscape.png",
    "keynote": "ich2026/conference-volcano.jpg",
    "programme": "ich2026/ich2026-hero-emblem.jpg",
    "registration": "venue/puerto-varas-waterfront.jpg",
    "venue": "venue/hotel-bellavista-window.jpg",
    "sponsors": "ich2026/pto-varas2.png",
    "committees": "ich2026/ich2026-logo-landscape.png",
    "contact": "ui/social-preview.jpg",
}

HERO_IMAGES: dict[str, str] = {
    "home": "ui/home-science-hero.webp?v=virus-fill-20260521",
    "about": "ui/home-science-hero.webp?v=virus-fill-20260521",
    "former": "former-meetings/2023-seoul-2.jpg",
    "communications": "ich2026/hantavirus-em.jpg",
    "ich2026": "ich2026/ich2026-logo-landscape.png",
    "keynote": "ich2026/conference-volcano.jpg",
    "programme": "ich2026/ich2026-hero-emblem.jpg",
    "registration": "venue/puerto-varas-waterfront.jpg",
    "venue": "venue/hotel-bellavista-window.jpg",
    "sponsors": "ich2026/pto-varas2.png",
    "committees": "ich2026/ich2026-logo-landscape.png",
}

HOME_HERO_VARIANTS = [
    (
        "current",
        "Current",
        "ui/home-science-hero.webp?v=virus-fill-20260521",
        "Large International Society for Hantaviruses logo emblem on a clean scientific background",
    ),
    (
        "emblem",
        "Emblem",
        "ui/home-hero-emblem-science.webp?v=small-emblems-20260521",
        "Premium virology background with several small logo-inspired viral forms",
    ),
    (
        "global",
        "Global",
        "ui/home-hero-global-medallion.webp?v=small-emblems-20260521",
        "Institutional research background with hundreds of small logo-inspired viral forms",
    ),
    (
        "microscopy",
        "Microscopy",
        "ui/home-hero-microscopy-aesthetic.webp?v=small-emblems-20260521",
        "Editorial microscopy background with small logo-inspired viral particles in depth",
    ),
    (
        "logo",
        "Logo base",
        "ui/home-hero-logo-background.webp",
        "Premium scientific background derived from the society logo identity",
    ),
]

VISIBLE_HOME_HERO_VARIANTS = HOME_HERO_VARIANTS[:4]

CONFERENCE_JSON_LD_TEMPLATE = """{
    "@context": "https://schema.org",
    "@type": "Event",
    "name": "International Conference on Hantaviruses 2026",
    "alternateName": "ICH2026",
    "startDate": "2026-11-02",
    "endDate": "2026-11-05",
    "eventStatus": "https://schema.org/EventScheduled",
    "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
    "location": {
      "@type": "Place",
      "name": "Hotel Bellavista",
      "address": {
        "@type": "PostalAddress",
        "addressLocality": "Puerto Varas",
        "addressRegion": "Los Lagos",
        "addressCountry": "CL"
      }
    },
    "organizer": {
      "@type": "Organization",
      "name": "International Society for Hantaviruses",
      "url": "__SITE_URL__"
    },
    "url": "__SITE_URL__/ich2026",
    "image": "__SITE_URL__/assets/images/ich2026/ich2026-logo-landscape.png",
    "description": "International Conference on Hantaviruses 2026 in Puerto Varas, Chile. Covering viral epidemiology, ecology, virus-host interactions, pathogenesis, vaccines and therapeutics."
  }"""


THEME_BOOTSTRAP = """    <script>
      (() => {
        const root = document.documentElement;
        let storedTheme = null;
        try {
          storedTheme = localStorage.getItem("ish-theme");
        } catch {}
        const theme = storedTheme === "dark" || storedTheme === "light" ? storedTheme : "light";
        root.dataset.theme = theme;
        root.style.colorScheme = theme;
      })();
    </script>"""


NAV = [
    ("about", "About ISH", "about-ish/"),
    ("former", "Former Meetings", "former-meetings/"),
    ("communications", "Communications", "communications/"),
    ("ich2026", "ICH2026", "ich2026/"),
    ("keynote", "Keynotes", "ich2026/keynote-speakers/"),
    ("programme", "Programme", "ich2026/programme/"),
    ("registration", "Registration", "ich2026/abstracts-registration/"),
    ("venue", "Venue", "ich2026/venue/"),
    ("sponsors", "Partners & Sponsors", "ich2026/partners-sponsors/"),
]

NAV_GROUPS = [
    (
        "Society",
        [
            ("about", "About ISH", "about-ish/"),
            ("former", "Former Meetings", "former-meetings/"),
            ("communications", "Communications", "communications/"),
        ],
    ),
    (
        "Conference",
        [
            ("ich2026", "ICH2026", "ich2026/"),
            ("keynote", "Keynotes", "ich2026/keynote-speakers/"),
            ("programme", "Programme", "ich2026/programme/"),
            ("registration", "Registration", "ich2026/abstracts-registration/"),
            ("venue", "Venue", "ich2026/venue/"),
            ("sponsors", "Partners & Sponsors", "ich2026/partners-sponsors/"),
        ],
    ),
]

ICH_NAV_KEYS = {"ich2026", "keynote", "programme", "registration", "venue", "sponsors"}

MEMBERSHIP_FORM = "https://docs.google.com/forms/d/e/1FAIpQLSc0IHUnT80-qDJn2wU4pLXKQ1F_VEdcziqVL-47iGGAwsLBEA/viewform?pli=1"
CONFERENCE_FORM = "https://4id.network/ich2026/login"
PRACTICAL_TIPS_CHILE = "assets/documents/ich2026/practical-tips-visit-chile.pdf"

BOARD = [
    ("Nicole Tischler", "President ISH | Chile", "board/nicole-tischler.jpg", "https://orcid.org/0000-0002-4578-4780"),
    ("Piet Maes", "President Elect | Belgium", "board/piet-maes.jpg?v=piet-unified-css-frame-20260603", "https://orcid.org/0000-0002-4571-5232"),
    ("Colleen B. Jonsson", "Secretary ISH | USA", "board/colleen-jonsson.jpg", "https://orcid.org/0000-0002-2640-7672"),
    ("Jin Won Song", "Past-President | Korea", "board/jin-won-song.jpg", "https://orcid.org/0000-0003-0796-8332"),
    ("Satoru Arai", "Japan", "board/satoru-arai.jpg", "https://orcid.org/0000-0001-5865-0717"),
    ("Tatjana Avsic-Zupanc", "Slovenia", "board/tatjana-avsic-zupanc.jpg", "https://orcid.org/0000-0001-6243-0688"),
    ("Roger Hewson", "United Kingdom", "board/roger-hewson.jpg", "https://orcid.org/0000-0003-2273-3152"),
    ("Boris Klempa", "Slovakia", "board/boris-klempa.jpg", "https://orcid.org/0000-0002-6931-1224"),
    ("Jonas Klingstrom", "Sweden", "board/jonas-klingstrom.jpg", "https://orcid.org/0000-0001-9076-1441"),
    ("Dexin Li", "China", "board/dexin-li.jpg", ""),
    ("Mifang Liang", "China", "board/mifang-liang.jpg", ""),
    ("Alemka Markotic", "Croatia", "board/almeka-markotic.jpg", "https://orcid.org/0000-0003-4104-7940"),
    ("Valeria Martinez", "Argentina", "board/valeria-martinez.jpg", "https://orcid.org/0000-0002-4356-8136"),
    ("Gustavo Palacios", "USA", "board/gustavo-palacios.jpg", "https://orcid.org/0000-0001-5062-1938"),
    ("Anna Papa", "Greece", "board/anna-papa.jpg", "https://orcid.org/0000-0002-6643-3322"),
    ("Liudmila Yashina", "Russia", "board/liudmila-yashina.jpg", "https://orcid.org/0000-0003-2844-7835"),
    ("Connie Schmaljohn", "Honorary Member | USA", "board/connie-schmaljohn.jpg", "https://orcid.org/0000-0001-8852-5482"),
]

SCIENTIFIC_COMMITTEE = [
    ("Nicole Tischler", "President ISH", "Fundacion Ciencia & Vida / Universidad San Sebastian", "Chile", "ich2026/scientific-nicole-tischler.jpg", "https://orcid.org/0000-0002-4578-4780"),
    ("Piet Maes", "President Elect ISH", "Universite libre de Bruxelles", "Belgium", "board/piet-maes.jpg?v=piet-unified-css-frame-20260603", "https://orcid.org/0000-0002-4571-5232"),
    ("Colleen B. Jonsson", "Secretary ISH", "University of Tennessee Health Science Center", "USA", "ich2026/scientific-colleen-jonsson.jpg", "https://orcid.org/0000-0002-2640-7672"),
    ("Jin Won Song", "Past-President ISH", "Korea University College of Medicine", "Korea", "ich2026/scientific-jin-won-song.jpg", "https://orcid.org/0000-0003-0796-8332"),
    ("Satoru Arai", "Scientific Committee", "National Institute of Infectious Diseases / Japan Institute for Health Security", "Japan", "ich2026/scientific-satoru-arai.jpg", "https://orcid.org/0000-0001-5865-0717"),
    ("Steven Bradfute", "Scientific Committee", "Center for Global Health, University of New Mexico", "USA", "ich2026/scientific-steven-bradfute.jpg", "https://orcid.org/0000-0002-1985-751X"),
    ("Roger Hewson", "Scientific Committee", "UK Health Security Agency / London School of Hygiene & Tropical Medicine", "UK", "ich2026/scientific-roger-hewson.jpg", "https://orcid.org/0000-0003-2273-3152"),
    ("Boris Klempa", "Scientific Committee", "Biomedical Research Center, Slovak Academy of Sciences", "Slovakia", "ich2026/scientific-boris-klempa.jpg", "https://orcid.org/0000-0002-6931-1224"),
    ("Jonas Klingstrom", "Scientific Committee", "Linkoping University", "Sweden", "ich2026/scientific-jonas-klingstrom.jpg", "https://orcid.org/0000-0001-9076-1441"),
    ("Valeria Martinez", "Scientific Committee", "INEI / ANLIS Dr. C. G. Malbran", "Argentina", "ich2026/scientific-valeria-martinez.jpg", "https://orcid.org/0000-0002-4356-8136"),
    ("Gustavo Palacios", "Scientific Committee", "Icahn School of Medicine at Mount Sinai", "USA", "ich2026/scientific-gustavo-palacios.jpg", "https://orcid.org/0000-0001-5062-1938"),
]

LOCAL_COMMITTEE = [
    ("Jenniffer Angulo", "Local Organizing Committee", "Pontificia Universidad Catolica de Chile", "", "ich2026/local-jenniffer-angulo.jpg", "https://orcid.org/0000-0002-0471-4751"),
    ("Maria Ines Barria", "Local Organizing Committee", "Universidad San Sebastian", "Puerto Montt", "ich2026/local-maria-ines-barria.jpg", "https://orcid.org/0000-0001-6225-5971"),
    ("Mario Calvo", "Local Organizing Committee", "Universidad Austral de Chile", "Valdivia", "ich2026/local-mario-calvo.jpg", "https://orcid.org/0000-0002-1796-2236"),
    ("Marcela Ferres", "Local Organizing Committee", "Pontificia Universidad Catolica de Chile", "", "ich2026/local-marcela-ferres.jpg", "https://orcid.org/0000-0001-9415-4657"),
    ("Juan Hormazabal", "Local Organizing Committee", "Universidad del Desarrollo", "", "ich2026/local-juan-hormazabal.jpg", "https://orcid.org/0000-0003-0726-2778"),
    ("Nicole Le Corre", "Local Organizing Committee", "Pontificia Universidad Catolica de Chile", "", "ich2026/local-nicole-le-corre.jpg", "https://orcid.org/0000-0002-9361-4049"),
    ("Constanza Martinez-Valdebenito", "Local Organizing Committee", "Pontificia Universidad Catolica de Chile", "", "ich2026/local-constanza-martinez-valdevenito.jpg", "https://orcid.org/0000-0002-2836-9817"),
    ("Nicole Tischler", "Local Organizing Committee", "Fundacion Ciencia & Vida / Universidad San Sebastian", "", "ich2026/scientific-nicole-tischler.jpg", "https://orcid.org/0000-0002-4578-4780"),
    ("Fernando Torres-Perez", "Local Organizing Committee", "Pontificia Universidad Catolica de Valparaiso", "", "ich2026/local-fernando-torres-perez.jpg", "https://orcid.org/0000-0001-8655-7288"),
    ("Cecilia Vial", "Local Organizing Committee", "Universidad del Desarrollo", "", "ich2026/local-cecilia-vial.jpg", "https://orcid.org/0000-0002-0399-6144"),
    ("Pablo Vial", "Local Organizing Committee", "Universidad del Desarrollo", "", "ich2026/local-pablo-vial.jpg", "https://orcid.org/0000-0002-4135-0416"),
]

SPONSORS = [
    ("Sponsors", "Waters", "https://www.waters.com/", "sponsors/waters.jpg"),
    ("Sponsors", "Thermo Fisher Scientific", "https://www.thermofisher.com/us/en/home.html", "sponsors/poster/thermofisher-scientific.png"),
    ("Sponsors", "IMERLAB", "https://www.imerlab.cl/", "sponsors/poster/imerlab.png"),
    ("Sponsors", "Anasac", "https://anasac.cl/", "sponsors/poster/anasac.png"),
    ("Scientific societies", "Sociedad Chilena de Microbiologia", "https://somich.cl/", "sponsors/poster/somich.png"),
    ("Scientific societies", "Sociedad Chilena de Infectologia", "https://sochinf.cl/", "sponsors/poster/sociedad-chilena-infectologia.png"),
    ("Scientific societies", "Sociedad de Bioquimica y Biologia Molecular de Chile", "https://www.sbbmch.cl/", "sponsors/poster/sociedad-bioquimica.png"),
    ("Scientific societies", "International Society for Hantaviruses", SITE_URL + "/", "sponsors/poster/ish.png"),
    ("Universities & research partners", "Universidad San Sebastian", "https://www.uss.cl/", "sponsors/poster/universidad-san-sebastian.png"),
    ("Universities & research partners", "Fundacion Ciencia & Vida", "https://www.cienciavida.org/", "sponsors/poster/fundacion-ciencia-vida.png"),
    ("Universities & research partners", "Pontificia Universidad Catolica de Chile", "https://www.uc.cl/", "sponsors/poster/pontificia-universidad-catolica.png"),
    ("Universities & research partners", "Universidad del Desarrollo", "https://www.udd.cl/", "sponsors/poster/universidad-del-desarrollo.png"),
    ("Universities & research partners", "Centro Ciencia & Vida", "https://www.cienciavida.org/", "sponsors/poster/centro-ciencia-vida.png"),
    ("Universities & research partners", "ANID", "https://anid.cl/", "sponsors/poster/anid.png"),
]

SPONSOR_GROUP_LABELS = [
    ("Scientific societies", "Scientific societies"),
    ("Universities & research partners", "Universities & research partners"),
    ("Sponsors", "Sponsors"),
]

FORMER_MEETINGS = [
    ("XII", "2023", "Seoul, Republic of Korea", "International Conference on Hantaviruses", "assets/documents/former-meetings/2023-seoul-abstract-book.pdf", "former-meetings/2023-seoul-1.jpg", ""),
    ("XI", "2019", "Leuven, Belgium", "International Conference on HFRS, HPS & Hantaviruses", "assets/documents/former-meetings/2019-leuven-abstract-book.pdf", "former-meetings/2019-leuven-1.jpg", "assets/documents/former-meetings/meeting-reports/2019-leuven-meeting-report.pdf"),
    ("X", "2016", "Colorado, USA", "Abstract Book", "assets/documents/former-meetings/2016-colorado-abstract-book.pdf", "former-meetings/2016-colorado-1.jpg", "assets/documents/former-meetings/meeting-reports/2016-colorado-meeting-report-draft.pdf"),
    ("IX", "2013", "Beijing, China", "Abstract Book", "assets/documents/former-meetings/2013-beijing-abstract-book.pdf", "former-meetings/2013-china-1.jpg", "Meeting report pending"),
    ("VIII", "2010", "Athens, Greece", "", "", "", ""),
    ("VII", "2007", "Buenos Aires, Argentina", "", "", "", ""),
    ("VI", "2004", "Seoul, Republic of Korea", "", "", "", ""),
    ("V", "2001", "Annecy, France", "", "", "", "assets/documents/former-meetings/meeting-reports/2001-annecy-meeting-report.pdf"),
    ("IV", "1998", "Atlanta, USA", "International Conference on HFRS", "", "", "Summary pending"),
    ("III", "1995", "Helsinki, Finland", "", "", "", "assets/documents/former-meetings/meeting-reports/1995-helsinki-meeting-report.pdf"),
    ("II", "1992", "Beijing, China", "", "", "", "Meeting report pending"),
    ("I", "1989", "Seoul, Korea", "", "", "", "assets/documents/former-meetings/meeting-reports/1989-seoul-meeting-report.pdf"),
]

FORMER_GALLERIES = [
    (
        "XII",
        "2023",
        "Seoul, Republic of Korea",
        [
            "former-meetings/2023-seoul-1.jpg",
            "former-meetings/2023-seoul-2.jpg",
            "former-meetings/2023-seoul-3.jpg",
        ],
    ),
    (
        "XI",
        "2019",
        "Leuven, Belgium",
        [
            "former-meetings/2019-leuven-1.jpg",
            "former-meetings/2019-leuven-2.jpg",
        ],
    ),
    (
        "X",
        "2016",
        "Colorado, USA",
        [
            "former-meetings/2016-colorado-1.jpg",
            "former-meetings/2016-colorado-2.jpg",
            "former-meetings/2016-colorado-3.jpg",
        ],
    ),
    (
        "IX",
        "2013",
        "Beijing, China",
        [
            "former-meetings/2013-china-1.jpg",
            "former-meetings/2013-china-2.jpg",
            "former-meetings/2013-china-3.jpg",
        ],
    ),
]

TRAVEL_LINKS = [
    ("document", "Practical tips for visiting Chile", "PDF guide with practical advice for ICH2026 visitors.", PRACTICAL_TIPS_CHILE),
    ("hotel", "Hotel Bellavista", "Conference venue and event facilities.", "https://hotelbellavista.cl/"),
    ("map-pin", "Venue map", "Av. Vicente Perez Rosales #060, Puerto Varas.", "https://goo.gl/maps/dv2jUC4hSGLvr2Ld9"),
    ("plane", "Santiago airport", "International arrival at Arturo Merino Benítez Airport.", "https://thesantiagoairport.com/"),
    ("route", "Santiago day trips", "Optional stop-over ideas near Santiago.", "https://www.tripadvisor.com/Attractions-g294305-Activities-Santiago_Santiago_Metropolitan_Region.html"),
    ("route", "Santiago tours", "Additional tours and day activities in Santiago.", "https://www.viator.com/Santiago/d713?pid=P00095352&mcid=42383&medium=link&campaign=scltours"),
    ("car", "Santiago airport transfer", "SCL transfer service for travelers staying overnight in Santiago.", "https://ww2.trasladoaeropuerto.cl/"),
    ("message", "Santiago transfer WhatsApp", "Direct WhatsApp contact for SCL transfer reservations.", "https://api.whatsapp.com/send?phone=56976053701&text=hola,%20lo%20contacto%20desde%20la%20p%C3%A1gina%20web"),
    ("mail", "Santiago transfer email", "SCL transfer contact: reservas@trasladoaeropuerto.cl", "mailto:reservas@trasladoaeropuerto.cl"),
    ("car", "Survip transfer", "Transfer service from Puerto Montt airport to Puerto Varas.", "https://www.survip.cl/transfer-aeropuerto-puerto-montt-a-puerto-varas.php"),
]

TRAVEL_ICONS = {
    "car": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 17h14l-1.6-5.2A3 3 0 0 0 14.5 10h-5a3 3 0 0 0-2.9 1.8L5 17Z"/><path d="M7 17v2"/><path d="M17 17v2"/><path d="M6.5 14h11"/><circle cx="8" cy="17" r="1"/><circle cx="16" cy="17" r="1"/></svg>',
    "document": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M7 3h7l4 4v14H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z"/><path d="M14 3v5h5"/><path d="M8.5 13h7"/><path d="M8.5 16h5"/></svg>',
    "hotel": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 21V6a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v15"/><path d="M16 10h2a2 2 0 0 1 2 2v9"/><path d="M8 8h.01"/><path d="M12 8h.01"/><path d="M8 12h.01"/><path d="M12 12h.01"/><path d="M9 21v-4h3v4"/><path d="M3 21h18"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="6" width="16" height="12" rx="2"/><path d="m4 8 8 6 8-6"/></svg>',
    "map-pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-5.2 7-11a7 7 0 1 0-14 0c0 5.8 7 11 7 11Z"/><circle cx="12" cy="10" r="2.5"/></svg>',
    "message": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 18.5 6.2 15A7 7 0 1 1 9 17.4L5 18.5Z"/><path d="M9 10h6"/><path d="M9 13h4"/></svg>',
    "plane": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M10.5 20 13 13l7-2.5a1.3 1.3 0 0 0 0-2.5L4 3l3.8 7L4 17l6.5-2.4V20Z"/></svg>',
    "route": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M8.5 6H14a3 3 0 0 1 0 6h-4a3 3 0 0 0 0 6h5.5"/></svg>',
}

LOCATION_CAROUSEL_IMAGES = [
    ("01", "Puerto Varas and Osorno Volcano", "Osorno Volcano and Puerto Varas church by Lake Llanquihue", "ich2026/from-zip/pvaras.webp", 50, 50),
    ("02", "Lake District waterfall", "Waterfall in the Puerto Varas and Lake District area", "ich2026/from-zip/salto.jpg", 50, 50),
    ("03", "Lake Llanquihue activities", "Kayaks on Lake Llanquihue near Puerto Varas", "ich2026/from-zip/sea-kayak-puerto-varas.jpg", 50, 50),
    ("04", "Osorno Volcano view", "Osorno Volcano seen from the Puerto Varas area", "ich2026/from-zip/volcan-puerto-varas.jpg", 50, 50),
]


CONTENT = load_content_bundle()
SITE_CONTENT = CONTENT["site"]
COLLECTIONS = {
    name: [item for item in items if collection_item_complete(name, item)]
    for name, items in CONTENT["collections"].items()
}
CONTENT_PAGES = CONTENT["pages"]
PAGE_BY_ID = {page["id"]: page for page in CONTENT_PAGES}

SITE_URL = os.environ.get("SITE_URL", SITE_CONTENT.get("public_url", SITE_URL)).rstrip("/")
MEMBERSHIP_FORM = SITE_CONTENT["links"]["membership"]
CONFERENCE_FORM = SITE_CONTENT["links"]["registration"]
PRACTICAL_TIPS_CHILE = SITE_CONTENT["links"]["practical_tips"]


def _page_href(page_id: str) -> str:
    page = PAGE_BY_ID[page_id]
    route = page.get("route", "").strip("/")
    return f"{route}/" if route else ""


NAV_GROUPS = [
    (
        group["label"],
        [
            (item["page_id"], item["label"], _page_href(item["page_id"]))
            for item in group.get("items", [])
            if item.get("page_id") in PAGE_BY_ID
        ],
    )
    for group in SITE_CONTENT["navigation"].get("groups", [])
]
NAV = [item for _, items in NAV_GROUPS for item in items]
ICH_NAV_KEYS = set(SITE_CONTENT["navigation"].get("conference_subnav", []))
CONFERENCE_PAGE_KEYS = {page["id"] for page in CONTENT_PAGES if page.get("conference_page")}

BOARD = [
    (
        person["name"],
        (
            f'{person.get("role", "International Advisory Board")} | {person.get("country", "")}'
            if person.get("role") != "International Advisory Board"
            else person.get("country", "")
        ),
        person["image"],
        person.get("url", ""),
    )
    for person in COLLECTIONS.get("board", [])
]


def _committee_tuples(group: str) -> list[tuple[str, str, str, str, str, str]]:
    return [
        (
            person["name"],
            person.get("role", ""),
            person.get("affiliation", ""),
            person.get("location", ""),
            person["image"],
            person.get("url", ""),
        )
        for person in COLLECTIONS.get("committees", [])
        if person.get("group") == group
    ]


SCIENTIFIC_COMMITTEE = _committee_tuples("scientific")
LOCAL_COMMITTEE = _committee_tuples("local")
SPONSORS = [
    (item["group"], item["name"], SITE_URL + "/" if item.get("url") == "/" else item.get("url", ""), item["image"])
    for item in COLLECTIONS.get("sponsors", [])
]
SPONSOR_GROUP_LABELS = [(name, name) for name in ["Scientific societies", "Universities & research partners", "Sponsors"]]
FORMER_MEETINGS = [
    (
        item["number"],
        item["year"],
        item["location"],
        item.get("abstract_label", ""),
        item.get("abstract_url", ""),
        item.get("images", [""])[0] if item.get("images") else "",
        item.get("report_url", ""),
    )
    for item in COLLECTIONS.get("former_meetings", [])
]
FORMER_GALLERIES = [
    (item["number"], item["year"], item["location"], item.get("images", []))
    for item in COLLECTIONS.get("former_meetings", [])
    if item.get("images")
]
TRAVEL_LINKS = [
    (item.get("icon", "document"), item["label"], item.get("description", ""), item.get("url", ""))
    for item in COLLECTIONS.get("travel_links", [])
]
LOCATION_CAROUSEL_IMAGES = [
    (item.get("number", ""), item["title"], item.get("alt", ""), item["image"], item.get("focal_x", 50), item.get("focal_y", 50))
    for item in COLLECTIONS.get("location_carousel", [])
]

OG_IMAGES = {page["id"]: page.get("social_image", SITE_CONTENT.get("default_social_image", "ui/social-preview.jpg")) for page in CONTENT_PAGES}
HERO_IMAGES = {page["id"]: page.get("hero_image", page.get("social_image", "ui/social-preview.jpg")) for page in CONTENT_PAGES}


def prefix_for(out_path: str) -> str:
    parent = Path(out_path).parent
    return "" if str(parent) == "." else "../" * len(parent.parts)


def img(prefix: str, asset_path: str) -> str:
    return f"{prefix}assets/images/{asset_path}"


def load_image_manifest() -> dict[str, dict[str, object]]:
    manifest_path = ROOT / "assets" / "images" / "optimized" / "manifest.json"
    if not manifest_path.exists():
        return {}
    return json.loads(manifest_path.read_text(encoding="utf-8"))


IMAGE_MANIFEST = load_image_manifest()
IMAGE_DIMENSION_FALLBACKS = {
    "ui/home-hero-emblem-science.webp": (1855, 848),
    "ui/home-hero-global-medallion.webp": (1855, 848),
    "ui/home-hero-microscopy-aesthetic.webp": (1855, 848),
    "ui/home-hero-logo-background.webp": (1855, 848),
    "ich2026/4id.png": (1534, 774),
    "ich2026/from-zip/salto.jpg": (1000, 563),
}
FILE_VERSION_CACHE: dict[str, str] = {}


def strip_css_comments(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def minify_css(css: str) -> str:
    css = strip_css_comments(css)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>~])\s*", r"\1", css)
    css = re.sub(r";}", "}", css)
    return css.strip() + "\n"


def strip_js_comments(source: str) -> str:
    result: list[str] = []
    i = 0
    quote = ""
    escaped = False
    while i < len(source):
        char = source[i]
        next_char = source[i + 1] if i + 1 < len(source) else ""

        if quote:
            result.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = ""
            i += 1
            continue

        if char in {"'", '"', "`"}:
            quote = char
            result.append(char)
            i += 1
            continue

        if char == "/" and next_char == "/":
            i += 2
            while i < len(source) and source[i] not in "\r\n":
                i += 1
            continue

        if char == "/" and next_char == "*":
            i += 2
            while i + 1 < len(source) and not (source[i] == "*" and source[i + 1] == "/"):
                i += 1
            i += 2
            continue

        result.append(char)
        i += 1
    return "".join(result)


def minify_js(source: str) -> str:
    js = strip_js_comments(source)
    result: list[str] = []
    i = 0
    quote = ""
    escaped = False
    punct = set("{}()[].;,:?=<>+-*/%&|!")

    while i < len(js):
        char = js[i]

        if quote:
            result.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = ""
            i += 1
            continue

        if char in {"'", '"', "`"}:
            quote = char
            result.append(char)
            i += 1
            continue

        if char.isspace():
            next_index = i + 1
            while next_index < len(js) and js[next_index].isspace():
                next_index += 1
            previous = result[-1] if result else ""
            next_char = js[next_index] if next_index < len(js) else ""
            if previous and next_char and previous not in punct and next_char not in punct:
                result.append(" ")
            i = next_index
            continue

        if char in punct and result and result[-1] == " ":
            result.pop()
        result.append(char)
        i += 1

    return "".join(result).strip() + "\n"


def minify_static_assets() -> None:
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    (OUTPUT_ROOT / STYLESHEET).write_text(minify_css((ROOT / "styles.css").read_text(encoding="utf-8")), encoding="utf-8")
    (OUTPUT_ROOT / FONTSHEET).write_text(minify_css((ROOT / "fonts.css").read_text(encoding="utf-8")), encoding="utf-8")
    (OUTPUT_ROOT / SCRIPT).write_text(minify_js((ROOT / "script.js").read_text(encoding="utf-8")), encoding="utf-8")


def file_version(path: str) -> str:
    if path not in FILE_VERSION_CACHE:
        digest = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        FILE_VERSION_CACHE[path] = digest[:12]
    return FILE_VERSION_CACHE[path]


def asset_key(asset_path: str) -> str:
    return asset_path.split("?", 1)[0]


def asset_query_suffix(asset_path: str) -> str:
    parts = asset_path.split("?", 1)
    return f"?{parts[1]}" if len(parts) == 2 else ""


def format_attrs(values: dict[str, object]) -> str:
    parts = []
    for key, value in values.items():
        if value is None or (value == "" and key != "alt"):
            continue
        name = key[:-1] if key.endswith("_") else key
        parts.append(f'{name.replace("_", "-")}="{escape(str(value), quote=True)}"')
    return " ".join(parts)


def optimized_source(prefix: str, asset_path: str, sizes: str, format_name: str) -> str:
    manifest = IMAGE_MANIFEST.get(asset_key(asset_path))
    if not manifest:
        return ""
    formats = manifest.get("formats", {})  # type: ignore[assignment]
    variants = formats.get(format_name, []) if isinstance(formats, dict) else []
    if not variants and format_name == "webp":
        variants = manifest.get("variants", [])  # type: ignore[assignment]
    if not variants:
        return ""
    query_suffix = asset_query_suffix(asset_path)
    srcset = ", ".join(
        f'{prefix}assets/images/{variant["path"]}{query_suffix} {variant["width"]}w' for variant in variants
    )
    return f'<source {format_attrs({"type": f"image/{format_name}", "srcset": srcset, "sizes": sizes})}>'


def optimized_image_url(prefix: str, asset_path: str, *, format_name: str = "webp", max_width: int = 1280) -> str:
    manifest = IMAGE_MANIFEST.get(asset_key(asset_path))
    if not manifest:
        return img(prefix, asset_path)
    formats = manifest.get("formats", {})  # type: ignore[assignment]
    variants = formats.get(format_name, []) if isinstance(formats, dict) else []
    if not variants:
        variants = manifest.get("variants", [])  # type: ignore[assignment]
    if not variants:
        return img(prefix, asset_path)
    sorted_variants = sorted(variants, key=lambda item: item["width"])
    selected = next((variant for variant in sorted_variants if variant["width"] >= max_width), sorted_variants[-1])
    return f'{prefix}assets/images/{selected["path"]}{asset_query_suffix(asset_path)}'


def responsive_image(
    prefix: str,
    asset_path: str,
    alt: str,
    *,
    class_name: str = "",
    picture_class: str = "responsive-image",
    loading: str = "",
    decoding: str = "",
    fetchpriority: str = "",
    sizes: str = "100vw",
    aria_hidden: str = "",
    picture_attrs_extra: dict[str, object] | None = None,
) -> str:
    asset_path = asset_path.strip()
    if not asset_path:
        return ""
    manifest = IMAGE_MANIFEST.get(asset_key(asset_path))
    image_attrs: dict[str, object] = {
        "class": class_name,
        "src": img(prefix, asset_path),
        "alt": alt,
        "loading": loading,
        "decoding": decoding,
        "fetchpriority": fetchpriority,
        "aria_hidden": aria_hidden,
    }
    if manifest:
        image_attrs["width"] = manifest["width"]
        image_attrs["height"] = manifest["height"]
    elif asset_key(asset_path) in IMAGE_DIMENSION_FALLBACKS:
        width, height = IMAGE_DIMENSION_FALLBACKS[asset_key(asset_path)]
        image_attrs["width"] = width
        image_attrs["height"] = height
    picture_values: dict[str, object] = {"class": picture_class}
    if picture_attrs_extra:
        picture_values.update(picture_attrs_extra)
    picture_attrs = format_attrs(picture_values)
    picture_attrs = f" {picture_attrs}" if picture_attrs else ""
    sources = optimized_source(prefix, asset_path, sizes, "avif") + optimized_source(prefix, asset_path, sizes, "webp")
    return f'<picture{picture_attrs}>{sources}<img {format_attrs(image_attrs)}></picture>'


def preload_image(prefix: str, asset_path: str, sizes: str = "100vw") -> str:
    manifest = IMAGE_MANIFEST.get(asset_key(asset_path))
    if not manifest:
        return f'    <link rel="preload" as="image" href="{img(prefix, asset_path)}" fetchpriority="high">'
    formats = manifest.get("formats", {})  # type: ignore[assignment]
    format_name = "avif" if isinstance(formats, dict) and formats.get("avif") else "webp"
    variants = formats.get(format_name, []) if isinstance(formats, dict) else manifest.get("variants", [])  # type: ignore[assignment]
    if not variants:
        return f'    <link rel="preload" as="image" href="{img(prefix, asset_path)}" fetchpriority="high">'
    variants = sorted(variants, key=lambda item: item["width"])
    query_suffix = asset_query_suffix(asset_path)
    srcset = ", ".join(
        f'{prefix}assets/images/{variant["path"]}{query_suffix} {variant["width"]}w' for variant in variants
    )
    href = f'{prefix}assets/images/{variants[-1]["path"]}{query_suffix}'
    return f'<link {format_attrs({"rel": "preload", "as": "image", "href": href, "type": f"image/{format_name}", "imagesrcset": srcset, "imagesizes": sizes, "fetchpriority": "high"})}>'


def local(prefix: str, path: str = "") -> str:
    return f"{prefix}{path}"


def external_attrs(href: str) -> str:
    if href.startswith(("http://", "https://")) and not href.startswith(SITE_URL):
        return ' target="_blank" rel="noreferrer"'
    return ""


def contact_href(prefix: str) -> str:
    return local(prefix, _page_href("contact"))


def attrs(**values: str) -> str:
    return format_attrs(values)


def conference_json_ld() -> str:
    conference = SITE_CONTENT["conference"]
    payload = {
        "@context": "https://schema.org",
        "@type": "Event",
        "name": conference["name"],
        "alternateName": conference["short_name"],
        "startDate": conference["start_date"],
        "endDate": conference["end_date"],
        "eventStatus": "https://schema.org/EventScheduled",
        "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
        "location": {
            "@type": "Place",
            "name": conference["venue"],
            "address": {
                "@type": "PostalAddress",
                "addressLocality": "Puerto Varas",
                "addressRegion": "Los Lagos",
                "addressCountry": "CL",
            },
        },
        "organizer": {"@type": "Organization", "name": SITE_CONTENT["name"], "url": SITE_URL},
        "url": f'{SITE_URL}/{_page_href("ich2026")}'.rstrip("/"),
        "image": f'{SITE_URL}/assets/images/{PAGE_BY_ID["ich2026"]["social_image"]}',
        "description": PAGE_BY_ID["ich2026"]["description"],
    }
    return json.dumps(payload, ensure_ascii=True, separators=(",", ":"))


def travel_icon(name: str) -> str:
    return f'<span class="travel-link-icon" aria-hidden="true">{TRAVEL_ICONS[name]}</span>'


def travel_link_card(prefix: str, icon: str, label: str, description: str, href: str) -> str:
    resolved_href = href if href.startswith(("http://", "https://", "mailto:")) else local(prefix, href)
    target = "" if resolved_href.startswith("mailto:") else ' target="_blank" rel="noreferrer"'
    return (
        f'<a class="travel-link" href="{escape(resolved_href, quote=True)}"{target}>'
        f'{travel_icon(icon)}'
        f'<span class="travel-link-copy"><strong>{escape(label)}</strong><small>{escape(description)}</small></span>'
        "</a>"
    )


def clean_output(content: str) -> str:
    return "\n".join(line.rstrip() for line in content.splitlines()) + "\n"


def minify_html(content: str) -> str:
    content = re.sub(r"<!--.*?-->", "", content, flags=re.S)
    content = re.sub(r">\s+<", "><", content)
    content = re.sub(r"\s{2,}", " ", content)
    return content.strip() + "\n"


def header(prefix: str, active: str) -> str:
    nav_groups = []
    for group_label, links in NAV_GROUPS:
        items = []
        for key, label, href in links:
            current = ' aria-current="page"' if key == active else ""
            items.append(f'<a href="{local(prefix, href)}" data-nav="{key}"{current}>{escape(label)}</a>')
        nav_groups.append(
            f'<div class="nav-group" data-nav-group="{escape(group_label.lower())}"><span>{escape(group_label)}</span><div>{"".join(items)}</div></div>'
        )
    return f"""
    <header class="site-header" data-header>
      <a class="brand" href="{local(prefix)}" aria-label="{escape(SITE_CONTENT['name'], quote=True)}">
        {responsive_image(prefix, SITE_CONTENT['brand']['logo'], f"{SITE_CONTENT['name']} logo", class_name="brand-logo", loading="eager", decoding="async", sizes="140px")}
        <span class="brand-copy">
          <strong>{escape(SITE_CONTENT['brand']['line_1'])}</strong>
          <span>{escape(SITE_CONTENT['brand']['line_2'])}</span>
        </span>
      </a>
      <button class="menu-toggle" type="button" aria-label="Open navigation" aria-expanded="false" aria-controls="site-menu" data-menu-toggle>
        <span></span>
        <span></span>
        <span></span>
        <span class="sr-only">Menu</span>
      </button>
      <nav class="site-nav" id="site-menu" aria-label="Primary navigation" data-menu>
        {"".join(nav_groups)}
      </nav>
      <button class="theme-toggle" type="button" aria-label="Light mode active. Switch to dark mode." aria-pressed="false" title="Light mode active. Switch to dark mode." data-theme-tooltip="Light mode active. Switch to dark mode." data-theme-toggle>
        <span class="theme-icon theme-icon-sun" aria-hidden="true"></span>
        <span class="theme-icon theme-icon-moon" aria-hidden="true"></span>
        <span class="sr-only" data-theme-label>Light mode active. Switch to dark mode.</span>
      </button>
    </header>"""


def ich_subnav(prefix: str, active: str) -> str:
    links = []
    for key, label, href in NAV:
        if key not in ICH_NAV_KEYS:
            continue
        current = ' aria-current="page"' if key == active else ""
        links.append(f'<a href="{local(prefix, href)}" data-nav="{key}"{current}>{escape(label)}</a>')
    return f"""
      <nav class="subnav-strip" aria-label="ICH2026 section navigation">
        <span>ICH2026</span>
        <div>{"".join(links)}</div>
      </nav>"""


def footer(prefix: str) -> str:
    contacts = "".join(
        f'<a href="mailto:{escape(item["email"], quote=True)}">Contact {escape(item["label"])}: {escape(item["email"])}</a>'
        for item in SITE_CONTENT.get("contacts", [])
    )
    return f"""
    <footer class="site-footer-rich">
      <div>
        {responsive_image(prefix, SITE_CONTENT['brand']['logo'], f"{SITE_CONTENT['name']} logo", loading="lazy", decoding="async", sizes="190px")}
        <p>{escape(SITE_CONTENT['footer']['description'])}</p>
      </div>
      <nav aria-label="Site pages">
        <strong>{escape(SITE_CONTENT['footer']['site_heading'])}</strong>
        {''.join(f'<a href="{local(prefix, href)}">{escape(label)}</a>' for _, label, href in NAV)}
      </nav>
      <nav aria-label="Contact and actions">
        <strong>{escape(SITE_CONTENT['footer']['contact_heading'])}</strong>
        {contacts}
        <a href="{MEMBERSHIP_FORM}" target="_blank" rel="noreferrer">Apply for ISH membership</a>
        <a href="{CONFERENCE_FORM}" target="_blank" rel="noreferrer">ICH2026 registration form</a>
      </nav>
    </footer>"""


def doc(out_path: str, active: str, title: str, description: str, body: str) -> str:
    prefix = prefix_for(out_path)
    subnav = ich_subnav(prefix, active) if active in CONFERENCE_PAGE_KEYS else ""
    hero_preload = preload_image(prefix, HERO_IMAGES[active]) if active in HERO_IMAGES else ""

    page_dir = str(Path(out_path).parent)
    canonical = SITE_URL + "/" if page_dir == "." else f"{SITE_URL}/{page_dir}/"
    og_image = SITE_URL + "/assets/images/" + OG_IMAGES.get(active, "ui/home-science-hero.webp")

    json_ld = ""
    if active in CONFERENCE_PAGE_KEYS:
        json_ld = f'\n    <script type="application/ld+json">{conference_json_ld()}</script>'

    return f"""<!doctype html>
<html lang="{escape(SITE_CONTENT.get('language', 'en'), quote=True)}">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="description" content="{escape(description)}">
    <title>{escape(title)}</title>
    <!-- Open Graph -->
    <meta property="og:type" content="website">
    <meta property="og:title" content="{escape(title)}">
    <meta property="og:description" content="{escape(description)}">
    <meta property="og:image" content="{og_image}">
    <meta property="og:url" content="{canonical}">
    <meta property="og:site_name" content="{escape(SITE_CONTENT['name'], quote=True)}">
    <!-- Twitter Card -->
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{escape(title)}">
    <meta name="twitter:description" content="{escape(description)}">
    <meta name="twitter:image" content="{og_image}">
    <!-- Canonical -->
    <link rel="canonical" href="{canonical}">
    <link rel="icon" type="image/svg+xml" href="{prefix}assets/icons/ish-favicon.svg?v={file_version("assets/icons/ish-favicon.svg")}">
    <link rel="icon" href="{prefix}favicon.ico?v={file_version("favicon.ico")}" sizes="any">
    <link rel="icon" type="image/png" sizes="256x256" href="{prefix}assets/icons/ish-icon-256.png?v={file_version("assets/icons/ish-icon-256.png")}">
    <link rel="icon" type="image/png" sizes="512x512" href="{prefix}assets/icons/ish-icon-512.png?v={file_version("assets/icons/ish-icon-512.png")}">
    <link rel="apple-touch-icon" sizes="180x180" href="{prefix}assets/icons/apple-touch-icon.png?v={file_version("assets/icons/apple-touch-icon.png")}">
    <link rel="manifest" href="{prefix}site.webmanifest?v={file_version("site.webmanifest")}">
{hero_preload}
    <link rel="preload" href="{prefix}assets/fonts/montserrat-latin.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="{prefix}{FONTSHEET}?v={file_version(FONTSHEET)}">
{THEME_BOOTSTRAP}
    <link rel="stylesheet" href="{prefix}{STYLESHEET}?v={file_version(STYLESHEET)}">{json_ld}
  </head>
  <body data-page="{active}">
    <div class="scroll-progress" aria-hidden="true"></div>
    <a class="skip-link" href="#main-content">Skip to main content</a>
{header(prefix, active)}
    <div class="menu-backdrop" data-menu-backdrop hidden></div>
{subnav}
    <main id="main-content" tabindex="-1">
{body}
    </main>
{footer(prefix)}
    <button class="back-to-top" aria-label="Back to top" title="Back to top">↑</button>
    <script src="{prefix}{SCRIPT}?v={file_version(SCRIPT)}" defer></script>
  </body>
</html>
"""


def home_page(
    prefix: str,
    hero_image: str = "ui/home-science-hero.webp?v=virus-fill-20260521",
    hero_alt: str = "Large International Society for Hantaviruses logo emblem on a clean scientific background",
) -> str:
    hero_media = responsive_image(
        prefix,
        hero_image,
        hero_alt,
        picture_class="hero-media is-active",
        loading="eager",
        decoding="async",
        fetchpriority="high",
        sizes="100vw",
        picture_attrs_extra={
            "aria_hidden": "false",
        },
    )

    return f"""
      <section class="hero" aria-labelledby="hero-title" data-active-hero="0">
        <div class="hero-slides">
          {hero_media}
        </div>
        <div class="hero-overlay"></div>
        <div class="hero-content reveal is-visible">
          <p class="eyebrow">Research collaboration since 1989</p>
          <h1 id="hero-title">International Society for Hantaviruses</h1>
          <p class="hero-lede">A global scientific network advancing hantavirus research, clinical knowledge and international collaboration.</p>
          <div class="hero-actions" aria-label="Primary actions">
            <a class="button button-primary" href="{local(prefix, "ich2026/")}">ICH2026 in Chile</a>
            <a class="button button-secondary" href="{MEMBERSHIP_FORM}" target="_blank" rel="noreferrer">Apply for membership</a>
            <a class="button button-ghost" href="{local(prefix, "ich2026/abstracts-registration/")}">Abstracts & registration</a>
          </div>
        </div>
        <aside class="hero-panel" aria-label="ICH2026 conference brief">
          <div class="hero-panel-kicker">ICH2026</div>
          <span class="hero-panel-title">International Conference on Hantaviruses</span>
          <strong class="hero-panel-date">Nov 2-5, 2026</strong>
          <div class="hero-panel-meta" aria-label="Conference location and venue">
            <span>Puerto Varas, Chile</span>
            <span>Hotel Bellavista</span>
            <span class="hero-panel-deadline">Abstract deadline: August 16, 2026</span>
          </div>
          <div class="countdown" data-countdown="2026-11-02" aria-label="Time until ICH2026">
            <div class="countdown-unit"><span class="countdown-val" data-unit="days">--</span><span class="countdown-label">Days</span></div>
            <div class="countdown-unit"><span class="countdown-val" data-unit="hours">--</span><span class="countdown-label">Hours</span></div>
            <div class="countdown-unit"><span class="countdown-val" data-unit="minutes">--</span><span class="countdown-label">Minutes</span></div>
          </div>
          <a class="hero-panel-link" href="{local(prefix, "ich2026/abstracts-registration/")}">Submit abstract</a>
        </aside>
      </section>
      <section class="section intro-band">
        <div class="section-shell two-column">
          <div class="section-heading reveal">
            <p class="eyebrow">About ISH</p>
            <h2>Science-led coordination for a global zoonotic disease community.</h2>
          </div>
          <div class="prose reveal">
            <p>The International Society for Hantaviruses promotes knowledge on hantaviruses and associated diseases through research exchange, training and international scientific cooperation.</p>
            <p>The society connects experts in epidemiology, ecology, viral replication, host-pathogen interaction, pathogenesis, diagnostics, clinical management, vaccines and therapeutics.</p>
          </div>
        </div>
        <div class="section-shell society-gallery single-image" aria-label="ISH visual archive">
          <figure class="reveal">
            {responsive_image(prefix, "ui/society-archive-2.png", "ICH2023 Seoul meeting participants", loading="lazy", decoding="async", sizes="(max-width: 780px) 100vw, 1180px")}
            <figcaption>ICH2023 Seoul | Republic of Korea</figcaption>
          </figure>
        </div>
      </section>
      <section class="section data-section">
        <div class="section-shell">
          <div class="section-heading compact reveal">
            <p class="eyebrow">Research focus</p>
            <h2>A practical agenda for hantavirus science.</h2>
          </div>
          <div class="focus-grid" role="list">
            <a class="focus-item reveal" role="listitem" href="{local(prefix, "ich2026/programme/")}"><span>01</span><h3>Epidemiology & ecology</h3><p>Tracking viral diversity, reservoirs, climate influence and regional transmission dynamics.</p><strong>Programme themes</strong></a>
            <a class="focus-item reveal" role="listitem" href="{local(prefix, "ich2026/programme/")}"><span>02</span><h3>Virus-host biology</h3><p>Understanding replication, immune response, pathogenesis and host-pathogen interaction.</p><strong>Programme themes</strong></a>
            <a class="focus-item reveal" role="listitem" href="{local(prefix, "ich2026/programme/")}"><span>03</span><h3>Diagnostics & clinical management</h3><p>Improving early diagnosis, clinical management and risk assessment after exposure.</p><strong>Programme themes</strong></a>
            <a class="focus-item reveal" role="listitem" href="{local(prefix, "ich2026/programme/")}"><span>04</span><h3>Vaccines & therapeutics</h3><p>Accelerating translational work on prevention, treatment and preparedness.</p><strong>Programme themes</strong></a>
          </div>
        </div>
      </section>
      <section class="section research-domains">
        <div class="section-shell research-domain-layout">
          <div class="section-heading reveal">
            <p class="eyebrow">Scientific domains</p>
            <h2>From field ecology to clinical preparedness.</h2>
          </div>
          <div class="domain-list reveal" aria-label="Hantavirus research domains">
            <a href="{local(prefix, "ich2026/programme/")}">Reservoir ecology</a>
            <a href="{local(prefix, "ich2026/programme/")}">Viral evolution</a>
            <a href="{local(prefix, "ich2026/programme/")}">Host response</a>
            <a href="{local(prefix, "ich2026/programme/")}">Diagnostics</a>
            <a href="{local(prefix, "ich2026/programme/")}">Clinical management</a>
            <a href="{local(prefix, "ich2026/programme/")}">Vaccines</a>
            <a href="{local(prefix, "ich2026/programme/")}">Therapeutics</a>
          </div>
        </div>
      </section>
      <section class="section committees">
        <div class="section-shell">
          <div class="section-heading compact reveal">
            <p class="eyebrow">International Advisory Board</p>
            <h2>A global board connecting countries affected by hantavirus disease.</h2>
          </div>
          {advisory_grid(prefix)}
        </div>
      </section>
      <section class="section contact-band">
        <div class="section-shell contact-layout">
          <div class="section-heading reveal">
            <p class="eyebrow">Membership</p>
            <h2>Join the international hantavirus research network.</h2>
          </div>
          <div class="contact-actions reveal">
            <a class="button button-primary" href="{MEMBERSHIP_FORM}" target="_blank" rel="noreferrer">Apply for ISH membership</a>
            <a class="button button-secondary light" href="{contact_href(prefix)}">Contact ICH2026</a>
          </div>
        </div>
      </section>"""


def advisory_grid(prefix: str) -> str:
    cards = []
    for index, (name, role, image, href) in enumerate(BOARD):
        if "|" in role:
            title, country = [part.strip() for part in role.split("|", 1)]
        else:
            title, country = "International Advisory Board", role
        heading = f'<a href="{href}" target="_blank" rel="noreferrer">{escape(name)}</a>' if href else escape(name)
        officer_class = " advisor-officer" if index < 4 else ""
        honorary_class = " advisor-honorary" if name == "Connie Schmaljohn" else ""
        cards.append(
            f"""
            <article class="advisor{officer_class}{honorary_class} reveal" role="listitem">
              <div class="advisor-photo">{responsive_image(prefix, image, name, loading="lazy", decoding="async", sizes="(max-width: 520px) 128px, (max-width: 780px) 144px, (max-width: 1060px) 180px, 280px")}</div>
              <div class="advisor-copy">
                <span class="advisor-location">{escape(country)}</span>
                <h3>{heading}</h3>
                <p>{escape(title)}</p>
              </div>
            </article>"""
        )
    return f'<div class="advisory-grid" role="list">{"".join(cards)}</div>'


def page_hero(
    prefix: str,
    eyebrow: str,
    title: str,
    lede: str,
    image: str,
    ctas: list[tuple[str, str, str]] | None = None,
    breadcrumbs: list[tuple[str, str | None]] | None = None,
    image_credit: str = "",
) -> str:
    actions = ""
    if ctas:
        links = "".join(
            f'<a class="button {klass}" href="{href}"{external_attrs(href)}>{escape(label)}</a>'
            for label, href, klass in ctas
        )
        actions = f'<div class="hero-actions page-actions">{links}</div>'
    breadcrumb_html = ""
    if breadcrumbs:
        items = []
        for label, href in breadcrumbs:
            if href:
                items.append(f'<li><a href="{href}">{escape(label)}</a></li>')
            else:
                items.append(f'<li aria-current="page">{escape(label)}</li>')
        breadcrumb_html = f'<nav class="breadcrumb" aria-label="Breadcrumb"><ol>{"".join(items)}</ol></nav>'
    return f"""
      <section class="page-hero">
        {responsive_image(prefix, image, "", class_name="page-hero-bg", loading="eager", decoding="async", sizes="100vw", aria_hidden="true")}
        <div class="page-hero-overlay"></div>
        <div class="page-hero-copy reveal is-visible">
          {breadcrumb_html}
          <p class="eyebrow">{escape(eyebrow)}</p>
          <h1>{escape(title)}</h1>
          <p class="hero-lede">{escape(lede)}</p>
          {actions}
        </div>
        {f'<p class="page-hero-credit">{escape(image_credit)}</p>' if image_credit else ''}
      </section>"""


def committee_grid(
    prefix: str,
    people: list[tuple[str, str, str, str, str, str]],
    class_name: str = "committee-people-grid",
) -> str:
    def affiliation_html(affiliation: str) -> str:
        if affiliation == "National Institute of Infectious Diseases / Japan Institute for Health Security":
            return "National Institute of Infectious Diseases<br>Japan Institute for Health Security"
        return escape(affiliation)

    cards = []
    for name, role, affiliation, location, image, href in people:
        location_html = f"<span>{escape(location)}</span>" if location else ""
        cards.append(
            f"""
            <article class="committee-person reveal" role="listitem">
              {responsive_image(prefix, image, name, loading="lazy", decoding="async", sizes="(max-width: 520px) 156px, (max-width: 780px) 166px, 312px")}
              <div>
                <h3><a href="{href}" target="_blank" rel="noreferrer">{escape(name)}</a></h3>
                <p>{escape(role)}</p>
                <span>{affiliation_html(affiliation)}</span>
                {location_html}
              </div>
            </article>"""
        )
    return f'<div class="{class_name}" role="list">{"".join(cards)}</div>'


def committee_teaser(prefix: str) -> str:
    return f"""
      <section class="section committee-teaser">
        <div class="section-shell committee-teaser-layout">
          <div class="section-heading reveal">
            <p class="eyebrow">Organizing Committees</p>
            <h2>Scientific and local teams coordinating ICH2026.</h2>
            <p>Committee details now live on a dedicated page so the conference homepage stays focused and easy to scan.</p>
            <a class="button button-primary" href="{local(prefix, "ich2026/organizing-committees/")}">View committees</a>
          </div>
        </div>
      </section>"""


def committee_directory_section(prefix: str, section_id: str | None = None) -> str:
    scientific_people = committee_grid(prefix, SCIENTIFIC_COMMITTEE, "committee-people-grid committee-directory-grid")
    local_people = committee_grid(prefix, LOCAL_COMMITTEE, "committee-people-grid committee-directory-grid")
    id_attr = f' id="{escape(section_id)}"' if section_id else ""
    return f"""
      <section class="section committees committee-directory ich-committee-inline"{id_attr}>
        <div class="section-shell">
          <div class="section-heading compact reveal">
            <p class="eyebrow">Organizing Committees</p>
            <h2>International scientific direction and Chilean local organization.</h2>
            <p>Scientific and local teams coordinating ICH2026 in Puerto Varas.</p>
          </div>
          <div class="committee-tabs reveal" role="group" aria-label="Filter committees">
            <button type="button" class="is-active" data-committee-filter="all">All</button>
            <button type="button" data-committee-filter="scientific">Scientific</button>
            <button type="button" data-committee-filter="local">Local</button>
          </div>
          <div class="committee-directory-columns" data-committee-view="all">
            <div class="committee-section" data-committee-section="scientific">
              <div class="committee-label reveal">
                <span>Scientific Committee</span>
                <p>International scientific direction for the conference programme.</p>
              </div>
              {scientific_people}
            </div>
            <div class="committee-section" data-committee-section="local">
              <div class="committee-label reveal">
                <span>Local Organizing Committee</span>
                <p>Chilean host institutions coordinating the Puerto Varas meeting.</p>
              </div>
              {local_people}
            </div>
          </div>
        </div>
      </section>"""


def location_carousel(prefix: str) -> str:
    total = len(LOCATION_CAROUSEL_IMAGES)
    slides: list[str] = []
    thumbs: list[str] = []
    dots: list[str] = []

    for index, (number, title, alt, image_path, focal_x, focal_y) in enumerate(LOCATION_CAROUSEL_IMAGES):
        active_class = " is-active" if index == 0 else ""
        aria_hidden = "false" if index == 0 else "true"
        aria_pressed = "true" if index == 0 else "false"
        safe_title = escape(title)
        safe_label = escape(f"Show {title}", quote=True)

        slides.append(
            f"""
            <figure class="location-slide{active_class}" data-location-slide aria-hidden="{aria_hidden}" style="--location-focal-x:{float(focal_x):g}%;--location-focal-y:{float(focal_y):g}%">
              {responsive_image(prefix, image_path, alt, loading="lazy", decoding="async", sizes="(max-width: 780px) 92vw, 900px")}
              <figcaption><span>{number} / {total:02d}</span><strong>{safe_title}</strong></figcaption>
            </figure>"""
        )
        thumbs.append(
            f"""
            <button class="location-thumb{active_class}" type="button" data-location-control="{index}" aria-pressed="{aria_pressed}" aria-label="{safe_label}">
              {responsive_image(prefix, image_path, alt, loading="lazy", decoding="async", picture_class="location-thumb-image", sizes="(max-width: 780px) 23vw, 160px")}
              <span><small>{number}</small>{safe_title}</span>
            </button>"""
        )
        dots.append(
            f'<button class="location-carousel-dot{active_class}" type="button" data-location-control="{index}" aria-pressed="{aria_pressed}" aria-label="{safe_label}"><span class="sr-only">{safe_label}</span></button>'
        )

    return f"""
        <div class="section-shell location-carousel reveal" data-location-carousel aria-label="Puerto Varas location carousel">
          <div class="location-carousel-frame">
            <div class="location-carousel-stage" tabindex="0">
              {"".join(slides)}
              <div class="location-carousel-actions" aria-label="Location gallery controls">
                <button class="location-carousel-arrow is-prev" type="button" data-location-prev aria-label="Previous location photograph"><span aria-hidden="true"></span><span class="sr-only">Previous location photograph</span></button>
                <div class="location-carousel-dots" role="group" aria-label="Select location photograph">
                  {"".join(dots)}
                </div>
                <button class="location-carousel-arrow is-next" type="button" data-location-next aria-label="Next location photograph"><span aria-hidden="true"></span><span class="sr-only">Next location photograph</span></button>
              </div>
            </div>
            <div class="location-carousel-thumbs" aria-label="Location photographs">
              {"".join(thumbs)}
            </div>
          </div>
        </div>"""


def ich2026_page(prefix: str) -> str:
    return f"""
      <section class="ich-hero" aria-labelledby="ich-title">
        {responsive_image(prefix, "ich2026/ich2026-logo-landscape.png", "ICH2026 conference visual identity over the Puerto Varas and Osorno Volcano illustration", class_name="ich-hero-bg", fetchpriority="high", sizes="100vw")}
        <div class="ich-hero-overlay"></div>
        <a class="ich-hero-ish-logo" href="{local(prefix)}" aria-label="International Society for Hantaviruses home">
          {responsive_image(prefix, "ui/logo.png", "International Society for Hantaviruses logo", loading="eager", decoding="async", sizes="(max-width: 780px) 96px, 132px")}
        </a>
        <div class="ich-hero-copy reveal is-visible">
          <p class="eyebrow">International Conference on Hantaviruses</p>
          <h1 id="ich-title">Puerto Varas | Chile</h1>
          <p class="hero-lede">November 2-5 2026</p>
          <div class="ich-hero-meta" aria-label="Conference details">
            <span>Venue & Location</span>
            <strong class="ich-hero-map-line">
              <span>Hotel Bellavista, Lake District</span>
              <a class="text-link inline-map-link" href="https://goo.gl/maps/dv2jUC4hSGLvr2Ld9" target="_blank" rel="noreferrer" aria-label="Open Hotel Bellavista in Google Maps">{travel_icon("map-pin")}<span>Open map</span></a>
            </strong>
            <span>Specialized workshop</span>
            <strong>Andes Virus, November 5</strong>
          </div>
          <div class="hero-actions page-actions">
            <a class="button button-primary" href="{local(prefix, "ich2026/abstracts-registration/")}">Abstracts & registration</a>
            <a class="button button-secondary" href="{local(prefix, "ich2026/programme/")}">Scientific programme</a>
            <a class="button button-secondary" href="{local(prefix, "ich2026/venue/")}">Venue</a>
          </div>
        </div>
      </section>
      <section class="conference-summary" aria-label="ICH2026 quick facts">
        <div class="summary-item"><span>Dates</span><strong>November 2-5, 2026</strong></div>
        <div class="summary-item"><span>Abstract deadline</span><strong>August 16, 2026</strong></div>
        <div class="summary-item"><span>Early bird</span><strong>Until August 15</strong></div>
        <div class="summary-item"><span>Registration</span><strong>Open through 4ID</strong></div>
      </section>
      <section class="section intro-band">
        <div class="section-shell ich-story">
          <div class="section-heading reveal">
            <p class="eyebrow">Venue & Location</p>
            <h2>Puerto Varas, located in the scenic Lake District in Southern Chile.</h2>
          </div>
          <div class="prose reveal">
            <p>The 2026 meeting of the International Society for Hantaviruses will take place in Puerto Varas, located in the scenic Lake District in Southern Chile widely regarded as a gateway to Patagonia. The city sits at the foot of the iconic Osorno Volcano in southern Chile, providing a spectacular natural setting for scientific exchange and collaboration.</p>
            <p>The conference will bring together scientists and health professionals from around the world to share and discuss the latest advances across a broad range of topics, including viral epidemiology, ecology, virus-host interactions, pathogenesis, clinical aspects of disease, and the development of vaccines and therapeutics.</p>
          </div>
        </div>
      </section>
      <section class="section data-section">
        <div class="section-shell">
          <div class="section-heading compact reveal">
            <p class="eyebrow">Scientific Program & Keynote Speakers</p>
            <h2>An excellent platform for students, postdoctoral researchers, and established scientists.</h2>
            <p>The International Conference on Hantaviruses will provide an excellent platform for students, postdoctoral researchers, and established scientists to present their latest findings and engage with the international hantavirus research community. In addition, the organizing committee has invited leading experts in the field to deliver keynote lectures highlighting cutting-edge developments in hantavirus research.</p>
          </div>
        </div>
      </section>
      <section class="section intro-band">
        {location_carousel(prefix)}
      </section>
      {committee_directory_section(prefix, "committees")}
      <section class="section ich-workshop">
        <div class="section-shell ich-workshop-layout">
          <div class="section-heading reveal">
            <p class="eyebrow">Specialized Workshop: Andes Virus</p>
            <h2>A one-day workshop dedicated to Andes virus.</h2>
          </div>
          <div class="prose reveal">
            <p>In addition to the traditional ICH scientific program, the conference will feature on November 5 a one-day workshop dedicated to Andes virus, a pathogen of particular regional importance. This workshop will provide an opportunity for researchers, clinicians, and public health professionals to discuss the local epidemiology, clinical management, and public health response to hantavirus cardiopulmonary syndrome.</p>
            <p>Local authorities and decision-makers will also be invited to participate, fostering dialogue between the scientific community and public health stakeholders.</p>
            <a class="button button-primary" href="{local(prefix, "ich2026/programme/")}">Workshop programme</a>
          </div>
        </div>
      </section>
      <section class="section intro-band">
        <div class="section-shell contact-layout">
          <div class="section-heading reveal">
            <p class="eyebrow">Partners & Sponsors</p>
            <h2>Institutions and sponsors supporting the Puerto Varas meeting.</h2>
          </div>
          <div class="contact-actions reveal">
            <a class="button button-primary" href="{local(prefix, "ich2026/partners-sponsors/")}">View partners & sponsors</a>
          </div>
        </div>
      </section>"""


def organizing_committees_page(prefix: str) -> str:
    crumbs = [("Home", local(prefix)), ("ICH2026", local(prefix, "ich2026/")), ("Committees", None)]
    return f"""
      {page_hero(prefix, "ICH2026 Committees", "Organizing Committees", "Scientific and local teams coordinating ICH2026 in Puerto Varas.", "ich2026/from-zip/pvaras2.jpg", [("Partners & sponsors", local(prefix, "ich2026/partners-sponsors/"), "button-primary"), ("Programme", local(prefix, "ich2026/programme/"), "button-secondary")], breadcrumbs=crumbs)}
      {committee_directory_section(prefix)}"""


def keynote_page(prefix: str) -> str:
    crumbs = [("Home", local(prefix)), ("ICH2026", local(prefix, "ich2026/")), ("Keynote Speakers", None)]
    return f"""
      {page_hero(prefix, "Keynote speakers", "ICH2026 Keynote Speakers", "Invited experts presenting clinical, virological and countermeasure perspectives for ICH2026.", "ich2026/conference-volcano.jpg", breadcrumbs=crumbs)}
      <section class="section speakers">
        <div class="section-shell speaker-grid">
          <article class="speaker reveal">
            {responsive_image(prefix, "speakers/marcela-ferres.png", "Dr. Marcela Ferres", loading="lazy", decoding="async", sizes="196px")}
            <div>
              <h2>Dr. Marcela Ferres</h2>
              <p class="speaker-meta">Pontificia Universidad Catolica, Chile</p>
              <p>Dr. Marcela Ferres is a professor, pediatric infectious diseases specialist, and director of the Infectious Diseases and Molecular Virology Laboratory at the Faculty of Medicine, Universidad Catolica de Chile, and Red de Salud UC CHRISTUS in Santiago.</p>
              <p>Her hantavirus research focuses on the epidemiological, cellular and molecular factors involved in person-to-person transmission of Andes virus. Her work has contributed to studies on transmission risks, early diagnostic methods and viral detection in different body fluids.</p>
              <p>Dr. Ferres has authored more than 30 peer-reviewed publications in hantavirus, SARS-CoV-2 and diagnostic virology, and is the author of a Clinical Virology book currently in preparation for its third edition.</p>
              <a class="text-link" href="https://orcid.org/0000-0001-9415-4657" target="_blank" rel="noreferrer">ORCID profile</a>
            </div>
          </article>
          <article class="speaker reveal">
            {responsive_image(prefix, "speakers/jay-hooper.png", "Dr. Jay Hooper", loading="lazy", decoding="async", sizes="196px")}
            <div>
              <h2>Dr. Jay Hooper</h2>
              <p class="speaker-meta">United States Army Medical Research Institute of Infectious Diseases (USAMRIID), USA</p>
              <p>Dr. Jay Hooper is Chief of the Molecular Virology Branch at USAMRIID. His work focuses on the discovery and development of medical countermeasures against high-consequence viral diseases, including hemorrhagic fevers and diseases caused by poxviruses.</p>
              <p>He has more than 30 years of research experience with lethal viruses, largely in BSL-3 and BSL-4 high-containment settings. Dr. Hooper received a B.A. in Biology from Colby College and a Ph.D. in Virology from Harvard University; his research has produced more than 100 peer-reviewed publications and 15 patents.</p>
              <a class="text-link" href="https://orcid.org/0000-0002-4475-0415" target="_blank" rel="noreferrer">ORCID profile</a>
            </div>
          </article>
        </div>
      </section>"""


def programme_page(prefix: str) -> str:
    crumbs = [("Home", local(prefix)), ("ICH2026", local(prefix, "ich2026/")), ("Programme", None)]
    return f"""
      {page_hero(prefix, "ICH2026 Program", "International Hantavirus Conference", "November 2-4, followed by the Andes Virus Workshop on November 5.", "ich2026/ich2026-hero-emblem.jpg", [("Registration", local(prefix, "ich2026/abstracts-registration/"), "button-primary")], breadcrumbs=crumbs)}
      <section class="section program">
        <div class="section-shell">
          <div class="program-intro reveal">
            <p class="eyebrow">Programme overview</p>
            <h2>Scientific sessions and a focused Andes Virus Workshop.</h2>
            <p>The programme separates the main conference themes from the workshop day, keeping topics easy to scan for researchers, clinicians and public-health teams.</p>
          </div>
          <div class="program-grid program-support">
            <article class="program-track reveal"><p class="track-date">November 2-4</p><h3>International Hantavirus Conference</h3><p>The meeting will cover the following topics:</p><ul><li>Viral epidemiology, evolution &amp; genetics</li><li>Virus ecology and climate change</li><li>Viral replication</li><li>Virus-host interactions</li><li>Pathogenesis</li><li>Vaccines &amp; therapeutics</li><li>Clinical aspects &amp; diagnostics</li></ul></article>
            <article class="program-track highlight reveal"><p class="track-date">November 5</p><h3>Andes Virus Workshop</h3><p>Topics will cover the following aspects:</p><ul><li>Translation of vaccine &amp; therapeutics candidates</li><li>Early diagnosis</li><li>Management of Andes virus-exposed persons</li><li>Surveillance of Andes virus</li><li>Regional Network</li><li>Other topics</li><li>Round Table discussion</li></ul><p class="track-note">This workshop will be conducted with simultaneous translation (English-Spanish; Spanish-English).</p></article>
          </div>
        </div>
      </section>"""


def registration_page(prefix: str) -> str:
    crumbs = [("Home", local(prefix)), ("ICH2026", local(prefix, "ich2026/")), ("Abstracts & Registration", None)]
    return f"""
      {page_hero(prefix, "ICH2026 Registration & Abstract Submission", "Registration and abstract submission.", "Submit abstracts and complete registration through the official 4ID portal.", "venue/puerto-varas-waterfront.jpg", [("Submit abstract / register", CONFERENCE_FORM, "button-primary"), ("Contact", contact_href(prefix), "button-secondary")], breadcrumbs=crumbs)}
      <section class="section intro-band">
        <div class="section-shell registration-flow-layout">
          <div class="section-heading reveal"><p class="eyebrow">Deadlines</p><h2>Registration and abstract submission are open.</h2><p>Use the 4ID portal to submit abstracts and complete registration for ICH2026.</p><p>Abstract submission deadline: August 16, 2026.</p><p>Early bird registration deadline: September 1, 2026.</p><p>Abstracts should be 250 words maximum, excluding title, authors, and affiliations.</p><a class="button button-primary" href="{CONFERENCE_FORM}" target="_blank" rel="noreferrer">Submit abstract / register</a></div>
          <figure class="registration-portal reveal">
            <a href="{CONFERENCE_FORM}" target="_blank" rel="noreferrer" aria-label="Open the 4ID ICH2026 submission and registration portal">
              {responsive_image(prefix, "ich2026/4id.png", "4ID platform for ICH2026 registration and abstract submission", loading="lazy", decoding="async", sizes="(max-width: 780px) 92vw, 620px")}
            </a>
            <figcaption>4ID registration portal</figcaption>
          </figure>
        </div>
      </section>
      <section class="section data-section">
        <div class="section-shell">
          <div class="section-heading compact reveal">
            <p class="eyebrow">Registration fees</p>
            <h2>ICH2026 registration, November 2-4.</h2>
            <p>Fees are listed in Chilean pesos (CLP). USD amounts are approximate.</p>
            <p>The ICH2026 registration fee includes the Opening Reception on November 1, lunches on November 2 and 4, coffee breaks, and the Gala Dinner on November 4. For participants attending the Andes Virus Workshop on November 5, lunch and coffee breaks are also included.</p>
          </div>
          <div class="fee-table-wrap reveal">
            <table class="fee-table">
              <caption>ICH2026 registration fees</caption>
              <thead>
                <tr>
                  <th scope="col">Category</th>
                  <th scope="col">Early bird<br><span>Chilean Pesos</span></th>
                  <th scope="col">USD<br><span>approx.</span></th>
                  <th scope="col">Late<br><span>Chilean Pesos</span></th>
                  <th scope="col">USD<br><span>approx.</span></th>
                </tr>
              </thead>
              <tbody>
                <tr><th scope="row">Undergraduate Students</th><td>$240,000</td><td class="fee-usd">US$276</td><td>$275,000</td><td class="fee-usd">US$316</td></tr>
                <tr><th scope="row">Graduate Students</th><td>$280,000</td><td class="fee-usd">US$322</td><td>$350,000</td><td class="fee-usd">US$402</td></tr>
                <tr><th scope="row">Postdocs &amp; Research Assistants</th><td>$320,000</td><td class="fee-usd">US$368</td><td>$390,000</td><td class="fee-usd">US$448</td></tr>
                <tr><th scope="row">Standard <span>Research Professors, Physicians, Others</span></th><td>$380,000</td><td class="fee-usd">US$437</td><td>$450,000</td><td class="fee-usd">US$517</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>
      <section class="section intro-band">
        <div class="section-shell andv-fee-layout">
          <div class="section-heading reveal">
            <p class="eyebrow">ANDV Workshop</p>
            <h2>Andes Virus Workshop, November 5.</h2>
          </div>
          <div class="andv-fee-card reveal">
            <span>All categories</span>
            <strong class="andv-workshop-price">CLP 48,500</strong>
            <p>Participants may register for the ANDV Workshop separately or together with ICH2026.</p>
            <a class="button button-primary" href="{CONFERENCE_FORM}" target="_blank" rel="noreferrer">Register through 4ID</a>
          </div>
        </div>
      </section>"""


def venue_page(prefix: str) -> str:
    links = "".join(travel_link_card(prefix, icon, label, description, href) for icon, label, description, href in TRAVEL_LINKS)
    crumbs = [("Home", local(prefix)), ("ICH2026", local(prefix, "ich2026/")), ("Venue & Travel", None)]
    return f"""
      {page_hero(prefix, "ICH2026 Venue & Travel", "Hotel Bellavista, Puerto Varas.", "The 2026 meeting will take place in the Hotel Bellavista, Puerto Varas.", "venue/hotel-bellavista-window.jpg", [("Open map", "https://goo.gl/maps/dv2jUC4hSGLvr2Ld9", "button-primary"), ("Practical tips", local(prefix, PRACTICAL_TIPS_CHILE), "button-secondary"), ("Hotel Bellavista", "https://hotelbellavista.cl/", "button-secondary")], breadcrumbs=crumbs)}
      <section class="section venue">
        <div class="section-shell venue-layout">
          <div class="venue-copy reveal">
            <p class="eyebrow">How to get to Puerto Varas</p>
            <h2>A practical route into the Chilean Lake District.</h2>
            <div class="venue-address">
              <span>Venue address</span>
              <a href="https://goo.gl/maps/dv2jUC4hSGLvr2Ld9" target="_blank" rel="noreferrer">Av. Vicente Perez Rosales #060, Puerto Varas</a>
            </div>
            <div class="travel-steps">
              <div><span>Arrival</span><strong>Santiago (SCL)</strong><small>Immigration, luggage and domestic connection.</small></div>
              <div><span>Connection</span><strong>Puerto Montt (PMC)</strong><small>Domestic flight to El Tepual Airport.</small></div>
              <div><span>Transfer</span><strong>Puerto Varas</strong><small>Private transfer, taxi, bus or shuttle to the venue.</small></div>
            </div>
            <div class="travel-shortcuts" aria-label="Priority travel resources">
              <a href="https://www.survip.cl/transfer-aeropuerto-puerto-montt-a-puerto-varas.php" target="_blank" rel="noreferrer">{travel_icon("car")}<span><strong>Puerto Montt to Puerto Varas</strong><small>Survip transfer from El Tepual Airport (PMC) to Puerto Varas.</small></span></a>
              <a href="https://ww2.trasladoaeropuerto.cl/" target="_blank" rel="noreferrer">{travel_icon("plane")}<span><strong>Santiago SCL stop-over</strong><small>Transfer service for participants staying overnight near Santiago airport.</small></span></a>
            </div>
          </div>
          <figure class="venue-image reveal">{responsive_image(prefix, "venue/puerto-varas-waterfront.jpg", "Hotel Bellavista conference room", loading="lazy", decoding="async", sizes="(max-width: 1060px) 100vw, 520px")}<figcaption>Hotel Bellavista conference facilities</figcaption></figure>
        </div>
      </section>
      <section class="section intro-band">
        <div class="section-shell travel-detail-list">
          <article class="reveal">
            <p class="eyebrow">International arrival</p>
            <h2>Arrive through Santiago (SCL)</h2>
            <p>Most international travelers will arrive at Arturo Merino Benítez International Airport (SCL) in Santiago, Chile.</p>
            <h3>After landing</h3>
            <ul><li>Proceed through immigration and customs</li><li>Collect your luggage</li><li>Follow signs for domestic connections</li></ul>
            <p><strong>Tip:</strong> Allow at least 2-3 hours for connection time, especially if arriving from long-haul international flights.</p>
            <p>Alternatively, you may prefer to make a stop-over in Santiago. The Santiago transfer contact below is for SCL airport transfers and can be useful for overnight stays before the domestic flight to Puerto Montt. A curated list of hotels near Santiago airport will be added once confirmed by the organizing team. It is also possible to book <a class="text-link" href="https://www.tripadvisor.com/Attractions-g294305-Activities-Santiago_Santiago_Metropolitan_Region.html" target="_blank" rel="noreferrer">day trips</a> to diverse destinations, close to, or in <a class="text-link" href="https://www.viator.com/Santiago/d713?pid=P00095352&mcid=42383&medium=link&campaign=scltours" target="_blank" rel="noreferrer">Santiago</a>.</p>
          </article>
          <article class="reveal">
            <p class="eyebrow">Domestic connection</p>
            <h2>Fly from Santiago to Puerto Montt (PMC)</h2>
            <p>From Santiago, take a domestic flight to El Tepual Airport (PMC) in Puerto Montt.</p>
            <ul><li>Flight duration: approximately 1 hour 40 minutes</li><li>Airlines operate multiple daily flights</li></ul>
            <p><strong>Tip:</strong> Puerto Montt is the main gateway to the Los Lagos region and Puerto Varas.</p>
          </article>
          <article class="reveal">
            <p class="eyebrow">Airport transfer</p>
            <h2>Connect from Puerto Montt Airport to Puerto Varas</h2>
            <p>Puerto Varas is located approximately 20-30 km from the airport, with a travel time of about 25-30 minutes depending on traffic.</p>
            <p>Upon arrival at the airport, you will find several transportation options.</p>
            <h3>Private or Shared Transfer</h3>
            <ul><li>Pre-booked or available at the airport</li><li>Drop-off directly at your hotel</li><li>Travel time: ~30 minutes</li><li>Approximate amount: 15-25 USD</li></ul>
            <p>For the Puerto Montt to Puerto Varas route, participants can review the <a class="text-link" href="https://www.survip.cl/transfer-aeropuerto-puerto-montt-a-puerto-varas.php" target="_blank" rel="noreferrer">Survip transfer</a>. For participants spending a night in Santiago, the SCL transfer service is available through <a class="text-link" href="https://ww2.trasladoaeropuerto.cl/" target="_blank" rel="noreferrer">Airport Transfer</a>, <a class="text-link" href="https://api.whatsapp.com/send?phone=56976053701&text=hola,%20lo%20contacto%20desde%20la%20p%C3%A1gina%20web" target="_blank" rel="noreferrer">WhatsApp +56976053701</a>, or <a class="text-link" href="mailto:reservas@trasladoaeropuerto.cl">reservas@trasladoaeropuerto.cl</a>.</p>
            <h3>Taxi</h3>
            <ul><li>Available directly outside the terminal</li><li>Travel time: ~25-30 minutes</li><li>Safe and widely used</li><li>Estimated cost: 20-30 USD</li></ul>
            <h3>Bus / Shuttle</h3>
            <ul><li>Budget-friendly option</li><li>Travel time: ~30-40 minutes depending on route</li><li>Estimated cost: 2 USD</li><li>Departures from Puerto Montt bus terminal</li></ul>
            <p>Taxis and transfers are the most convenient options for international travelers.</p>
          </article>
          <article class="reveal">
            <p class="eyebrow">Final destination</p>
            <h2>Puerto Varas</h2>
            <p>Puerto Varas is a scenic lakeside city located in southern Chile, known for:</p>
            <ul><li>Lake Llanquihue</li><li>Osorno Volcano</li><li>Easy access to national parks and research sites</li></ul>
            <h3>Travel Tips</h3>
            <ul><li>Currency: Chilean Peso (CLP)</li><li>Most taxis and services accept cards, but carrying some cash is recommended</li><li>ATMs usually offer foreign-language menus and dispense Chilean pesos. Cash withdrawal limits are commonly around US$200 equivalent per transaction.</li><li>Weather can change quickly - bring appropriate clothing</li><li>Spanish is the local language, but basic English is commonly understood in tourism services</li></ul>
          </article>
        </div>
      </section>
      <section class="section data-section">
        <div class="section-shell"><div class="section-heading compact reveal"><p class="eyebrow">Travel resources</p><h2>Venue, airport and transfer contacts for ICH2026 participants.</h2></div><div class="travel-link-list reveal">{links}</div></div>
      </section>"""


def sponsors_page(prefix: str) -> str:
    groups = []
    for category, label in SPONSOR_GROUP_LABELS:
        cards = "".join(
            f'<a class="sponsor reveal" href="{href}" target="_blank" rel="noreferrer">{responsive_image(prefix, image, name, loading="lazy", decoding="async", sizes="360px")}<span>{escape(name)}</span></a>'
            for item_category, name, href, image in SPONSORS
            if item_category == category
        )
        groups.append(
            f"""
            <section class="sponsor-group" aria-labelledby="sponsor-group-{escape(category.lower().replace(" ", "-").replace("&", "and"))}">
              <div class="sponsor-group-heading reveal">
                <h2 id="sponsor-group-{escape(category.lower().replace(" ", "-").replace("&", "and"))}">{escape(category)}</h2>
              </div>
              <div class="sponsor-grid" role="list">{cards}</div>
            </section>"""
        )
    crumbs = [("Home", local(prefix)), ("ICH2026", local(prefix, "ich2026/")), ("Partners & Sponsors", None)]
    return f"""
      {page_hero(prefix, "Partners & sponsors", "ICH2026 partners and sponsors.", "Organizations supporting the ICH2026 scientific meeting in Puerto Varas, Chile.", "ich2026/pto-varas2.png", breadcrumbs=crumbs)}
      <section class="section sponsors"><div class="section-shell sponsors-layout">{"".join(groups)}</div></section>"""


def archive_cell(prefix: str, label: str, href: str, *, is_image: bool = False, caption: str = "") -> str:
    if href:
        target_href = img(prefix, href) if is_image else local(prefix, href)
        if is_image:
            image_caption = caption or label
            return (
                f'<a class="archive-link" href="{target_href}" data-lightbox-src="{target_href}" '
                f'data-lightbox-caption="{escape(image_caption)}">{escape(label)}</a>'
            )
        return f'<a class="archive-link" href="{target_href}" target="_blank" rel="noreferrer">{escape(label)}</a>'
    return '<span class="archive-muted">-</span>'


def abstract_book_link(prefix: str, label: str, href: str) -> str:
    if not href:
        return ""
    icon = (
        '<span class="archive-abstract-icon" aria-hidden="true">'
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M7 3h7l4 4v14H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z"/>'
        '<path d="M14 3v5h5"/>'
        '<path d="M8.5 13h7"/>'
        '<path d="M8.5 16h5"/>'
        '</svg></span>'
    )
    return (
        f'<a class="archive-abstract-link" href="{local(prefix, href)}" target="_blank" rel="noreferrer">'
        f'{icon}<span>{escape(label or "Abstract Book")}</span></a>'
    )


def former_images_for_year(year: str) -> list[str]:
    for _, gallery_year, _, images in FORMER_GALLERIES:
        if gallery_year == year:
            return images
    return []


def timeline_abstract_link(prefix: str, label: str, href: str) -> str:
    if not href:
        return ""
    return (
        f'<a class="archive-timeline-abstract" href="{local(prefix, href)}" target="_blank" rel="noreferrer" '
        f'aria-label="{escape(label or "Abstract Book")}">'
        '<span class="archive-timeline-abstract-icon" aria-hidden="true">'
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M7 3h7l4 4v14H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z"/>'
        '<path d="M14 3v5h5"/><path d="M8.5 13h7"/><path d="M8.5 16h5"/>'
        '</svg></span><span>Abstract</span></a>'
    )


def timeline_report_link(prefix: str, href: str) -> str:
    if not href or not href.startswith("assets/"):
        return ""
    return (
        f'<a class="archive-timeline-abstract archive-timeline-report" href="{local(prefix, href)}" target="_blank" rel="noreferrer" '
        'aria-label="Meeting Report">'
        '<span class="archive-timeline-abstract-icon" aria-hidden="true">'
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M7 3h7l4 4v14H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z"/>'
        '<path d="M14 3v5h5"/><path d="M9 12h6"/><path d="M9 15h4"/>'
        '</svg></span><span>Report</span></a>'
    )


def former_meetings_timeline(prefix: str) -> str:
    items = []
    timeline_entries = list(reversed(FORMER_MEETINGS))
    for index, (number, year, location, abstract_label, abstract_href, _, report_href) in enumerate(timeline_entries):
        links = timeline_abstract_link(prefix, abstract_label, abstract_href) + timeline_report_link(prefix, report_href)
        meeting = next((item for item in COLLECTIONS.get("former_meetings", []) if item["year"] == year), {})
        if meeting.get("gallery_url"):
            links += f'<a class="archive-timeline-abstract" href="{local(prefix, str(meeting["gallery_url"]))}"><span>Photo gallery</span></a>'
        document_links = f'<div class="archive-timeline-links">{links}</div>' if links else ""
        items.append(
            f"""
            <li class="archive-timeline-item" style="--timeline-index: {index}">
              <div class="archive-timeline-card">
                <span class="archive-timeline-no">{escape(number)}</span>
                <time class="archive-timeline-year" datetime="{escape(year)}">{escape(year)}</time>
                <strong class="archive-timeline-location">{escape(location)}</strong>
                {document_links}
              </div>
            </li>"""
        )
    return f"""
      <div class="archive-timeline-wrap reveal">
        <ol class="archive-timeline" aria-label="International Hantavirus Conference timeline">
          {"".join(items)}
        </ol>
      </div>"""


def former_meeting_materials(prefix: str) -> str:
    cards = []
    meeting_lookup = {year: (number, abstract_label, abstract_href) for number, year, _, abstract_label, abstract_href, _, _ in FORMER_MEETINGS}
    for _, year, location, images in FORMER_GALLERIES:
        number, abstract_label, abstract_href = meeting_lookup.get(year, ("", "Abstract Book", ""))
        if not images and not abstract_href:
            continue
        lead = images[0] if images else "ui/society-archive-2.png"
        meeting = next((item for item in COLLECTIONS.get("former_meetings", []) if item["year"] == year), {})
        if meeting.get("gallery_url"):
            gallery_href = local(prefix, str(meeting["gallery_url"]))
            photo_count = sum(len(album.get("photos", [])) for album in COLLECTIONS.get("conference_photos", []))
            cards.append(f'''
              <article class="archive-material reveal" data-archive-year="{escape(year)}">
                <a class="archive-material-image" href="{gallery_href}" aria-label="View ICH2026 photo gallery">
                  {responsive_image(prefix, lead, 'ICH2026 participants in Puerto Varas, Chile', loading='lazy', sizes='(max-width: 780px) 92vw, 360px')}
                  <span class="archive-photo-count">{photo_count} photos</span><span class="archive-gallery-label">View gallery</span>
                </a>
                <div class="archive-material-copy"><span>{escape(number)} | {escape(year)}</span><h3>{escape(location)}</h3><a href="{gallery_href}">Explore the albums</a></div>
              </article>''')
            continue
        photo_count = len(images)
        gallery_id = f"former-{year}"
        gallery_links = []
        for index, asset in enumerate(images, start=1):
            caption = f"ICH {year} | {location} | Photo {index} of {photo_count}"
            lightbox_src = optimized_image_url(prefix, asset)
            gallery_links.append(
                f'<a class="archive-hidden-lightbox" href="{img(prefix, asset)}" '
                f'data-lightbox-src="{lightbox_src}" data-lightbox-full-src="{img(prefix, asset)}" data-lightbox-group="{escape(gallery_id)}" '
                f'data-lightbox-caption="{escape(caption)}" data-lightbox-alt="{escape(f"ICH {year} {location} photo {index}")}" tabindex="-1" aria-hidden="true">Photo {index}</a>'
            )
        hidden_gallery = "".join(gallery_links[1:])
        materials_label = f"{escape(number)} | {escape(year)}"
        lead_caption = f"ICH {year} | {location} | Photo 1 of {photo_count}"
        photo_label = f"{photo_count} photo" if photo_count == 1 else f"{photo_count} photos"
        lead_lightbox_src = optimized_image_url(prefix, lead)
        cards.append(
            f"""
            <article class="archive-material reveal" data-archive-year="{escape(year)}">
              <a class="archive-material-image" href="{img(prefix, lead)}" data-lightbox-src="{lead_lightbox_src}" data-lightbox-full-src="{img(prefix, lead)}" data-lightbox-group="{escape(gallery_id)}" data-lightbox-caption="{escape(lead_caption)}" aria-label="Open {escape(photo_label)} from ICH {escape(year)} in {escape(location)}">
                {responsive_image(prefix, lead, f"ICH {year} {location}", loading="lazy", decoding="async", sizes="(max-width: 780px) 92vw, 360px")}
                <span class="archive-photo-count">{escape(photo_label)}</span>
                <span class="archive-gallery-label">View gallery</span>
              </a>
              <div class="archive-material-copy">
                <span>{materials_label}</span>
                <h3>{escape(location)}</h3>
                {abstract_book_link(prefix, "Abstract Book", abstract_href)}
                {hidden_gallery}
              </div>
            </article>"""
        )
    return f'<div class="archive-material-grid">{"".join(cards)}</div>'


def former_meetings_page(prefix: str) -> str:
    return (
        f"""
      {page_hero(prefix, "Society archive", "Former Meetings", "A concise archive of International Hantavirus Conference milestones.", "former-meetings/2023-seoul-2.jpg", [("ICH2026", local(prefix, "ich2026/"), "button-primary")])}
      <section class="section intro-band">
        <div class="section-shell two-column">
          <div class="section-heading reveal">
            <p class="eyebrow">International meetings</p>
            <h2>Triennial exchange across hantavirus research communities.</h2>
          </div>
          <div class="prose reveal">
            <p>The International Society for Hantaviruses was founded in 1989 with its first meeting in Seoul, Korea. This archive now includes photo and abstract-book material recovered from the Webpage asset package.</p>
          </div>
        </div>
        <div class="section-shell archive-awards reveal">
          <p class="eyebrow">Lectureship awards</p>
          <div>
            <h2>Two lectureship awards frame the scientific legacy of each triennial ICH.</h2>
            <p>At each triennial ICH, the Ho Wang Lee Lifetime Award recognizes a senior hantavirologist for exceptional contributions to hantavirus research, while the Joel M. Dalrymple Memorial Award honors an early- to mid-career researcher whose innovative and forward-looking work reflects the legacy of Dr. Dalrymple at the U.S. Army Medical Research Institute of Infectious Diseases.</p>
          </div>
        </div>
      </section>"""
        f"""
      <section class="section data-section">
        <div class="section-shell">
          <div class="section-heading compact reveal">
            <p class="eyebrow">Conference timeline</p>
            <h2>Editions of the International Conference on Hantaviruses</h2>
          </div>
          {former_meetings_timeline(prefix)}
        </div>
      </section>
      <section class="section intro-band">
        <div class="section-shell">
          <div class="section-heading compact reveal">
            <p class="eyebrow">Photos & abstracts</p>
            <h2>Available visual records and abstract books.</h2>
          </div>
          {former_meeting_materials(prefix)}
        </div>
      </section>"""
    )


def communications_page(prefix: str) -> str:
    who_event = "https://www.who.int/news-room/events/detail/2026/05/15/default-calendar/emergency-scientific-consultation-on-andes-virus-medical-countermeasures-(mcm)-r-d"
    who_focus = "https://www.who.int/news-room/events/detail/2026/05/20/default-calendar/hantavirus-in-focus-i-what-we-know-and-what-it-means"
    statement_href = "https://zenodo.org/records/20298312"
    news_items = [
        {
            "category": "ISH statement",
            "date": "May 19, 2026",
            "title": "Andes virus transmission and current outbreak investigation",
            "description": "Statement from ISH and members of the international hantavirus research and clinical community, linked to the Zenodo record supplied by the team.",
            "href": statement_href,
            "external": True,
            "label": "Open Zenodo record",
        },
        {
            "category": "WHO guidance",
            "date": "May 15, 2026",
            "title": "Laboratory testing of Andes virus infection",
            "description": "WHO interim guidance for laboratory testing of Andes virus infection.",
            "href": "https://www.who.int/publications/i/item/B09765",
            "external": True,
            "label": "Read WHO guidance",
        },
        {
            "category": "ECDC update",
            "date": "May 2026",
            "title": "Andes hantavirus outbreak in cruise ship",
            "description": "ECDC epidemiological update and associated guidance for the Andes hantavirus outbreak.",
            "href": "https://www.ecdc.europa.eu/en/infectious-disease-topics/hantavirus-infection/surveillance-and-updates/andes-hantavirus-outbreak",
            "external": True,
            "label": "View ECDC update",
        },
        {
            "category": "WHO webinar",
            "date": "May 20, 2026",
            "title": "Hantavirus in Focus I: what we know and what it means",
            "description": "WHO EPI-WIN webinar on the current multi-country hantavirus event, public-health implications and community protection.",
            "href": who_focus,
            "external": True,
            "label": "View WHO webinar",
        },
        {
            "category": "WHO R&D Blueprint",
            "date": "WHO",
            "title": "R&D Blueprint for epidemics",
            "description": "WHO programme for rapid activation of research and development during epidemics, including the Andes virus MCM R&D consultation.",
            "href": "https://www.who.int/teams/blueprint",
            "external": True,
            "label": "Open WHO Blueprint",
        },
        {
            "category": "WHO consultation",
            "date": "May 15, 2026",
            "title": "Emergency scientific consultation on Andes virus MCM R&D",
            "description": "WHO convened an emergency scientific consultation on Andes virus medical countermeasures. Session 1 was chaired by Nicole Tischler.",
            "href": who_event,
            "external": True,
            "label": "View WHO event",
        },
        {
            "category": "Public-health resource",
            "date": "WHO",
            "title": "WHO hantavirus health topic",
            "description": "A reference point for public-health context, disease information and international guidance.",
            "href": "https://www.who.int/health-topics/hantavirus#tab=tab_1",
            "external": True,
            "label": "Read WHO topic",
        },
        {
            "category": "Webinar",
            "date": "PHA4GE",
            "title": "Hantavirus and genomic epidemiology",
            "description": "A scientific webinar focused on sequencing, genomic epidemiology and implementation questions for hantavirus surveillance.",
            "href": "https://pha4ge.org/webinars/hantavirus-and-genomic-epidemiology-has-it-been-smooth-sailing/",
            "external": True,
            "label": "Watch webinar",
        },
    ]
    lead_item = news_items[0]
    secondary_items = news_items[1:]
    news_cards = []
    for item in secondary_items:
        target = ' target="_blank" rel="noreferrer"' if item["external"] else ""
        card_class = "news-card reveal"
        news_cards.append(
            f"""
            <a class="{card_class}" href="{item["href"]}"{target}>
              <span class="news-card-type">{escape(item["category"])}</span>
              <span class="news-card-date">{escape(item["date"])}</span>
              <h3>{escape(item["title"])}</h3>
              <p>{escape(item["description"])}</p>
              <strong>{escape(item["label"])}</strong>
            </a>"""
        )
    return f"""
      {page_hero(prefix, "Society communications", "Communications", "Statements, public-health resources and scientific exchange updates.", "ich2026/hantavirus-em.jpg")}
      <section class="section intro-band newsroom">
        <div class="section-shell news-lead-single">
          <article class="news-lead-card reveal">
            <div class="news-kicker"><span>{escape(lead_item["category"])}</span><time>{escape(lead_item["date"])}</time></div>
            <h2>{escape(lead_item["title"])}</h2>
            <p>{escape(lead_item["description"])}</p>
            <a class="button button-primary" href="{lead_item["href"]}" target="_blank" rel="noreferrer">{escape(lead_item["label"])}</a>
          </article>
        </div>
      </section>
      <section class="section news-updates">
        <div class="section-shell two-column news-section-heading">
          <div class="section-heading reveal">
            <p class="eyebrow">Latest updates</p>
            <h2>Verified resources for the hantavirus community.</h2>
          </div>
        </div>
        <div class="section-shell news-grid" role="list">{"".join(news_cards)}</div>
      </section>"""


def contact_section() -> str:
    return f"""
      <section class="section contact" id="contact">
        <div class="section-shell contact-layout">
          <div class="section-heading reveal"><p class="eyebrow">Contact</p><h2>Institutional and ICH2026 contacts</h2></div>
          <div class="contact-actions reveal">
            <a class="contact-email" href="mailto:ish@hantavirussociety.org">ISH: ish@hantavirussociety.org</a>
            <a class="contact-email" href="mailto:ICH2026@hantavirussociety.org">ICH2026: ICH2026@hantavirussociety.org</a>
          </div>
        </div>
      </section>"""


def contact_page(prefix: str) -> str:
    return contact_section()


def about_page(prefix: str) -> str:
    return f"""
      {page_hero(prefix, "About ISH", "About the International Society for Hantaviruses", "Founded in 1989 with its first Meeting in Seoul (Korea).", "ui/home-science-hero.webp?v=virus-fill-20260521", [("Apply for ISH Membership", MEMBERSHIP_FORM, "button-primary")])}
      <section class="section intro-band">
        <div class="section-shell about-logo-card reveal">
          {responsive_image(prefix, "ui/logo.png", "International Society for Hantaviruses logo", loading="lazy", decoding="async", sizes="190px")}
          <div>
            <span>International Society for Hantaviruses</span>
          </div>
        </div>
        <div class="section-shell two-column">
          <div class="section-heading reveal">
            <p class="eyebrow">About ISH</p>
            <h2>About the International Society for Hantaviruses</h2>
          </div>
          <div class="prose reveal">
            <p>This society was founded in 1989 with its first Meeting in Seoul (Korea), to promote the advancement and promulgation of knowledge on hantaviruses and the diseases they cause. It also fosters collaboration and the exchange of expertise in all areas of knowledge, including viral epidemiology and ecology, viral replication, host interactions, pathogenesis, advances in vaccine and therapeutics, diagnostics and clinical management.</p>
            <p>The society is led by an International Advisory Board composed of members from countries most affected by hantaviruses, reflecting its global scope and commitment to addressing regional challenges. Since its establishment, the society has convened a triennial meeting that brings together researchers, clinicians, and public health professionals. The next International Hantavirus Conference (ICH) will be held in November 2026 in Puerto Varas, Chile.</p>
            <a class="button button-primary" href="{MEMBERSHIP_FORM}" target="_blank" rel="noreferrer">Apply for ISH Membership</a>
          </div>
        </div>
        <div class="section-shell society-gallery single-image" aria-label="ICH2023 Seoul">
          <figure class="reveal">
            {responsive_image(prefix, "ui/society-archive-2.png", "ICH2023 Seoul meeting participants", loading="lazy", decoding="async", sizes="(max-width: 780px) 100vw, 1180px")}
            <figcaption>ICH2023 Seoul | Republic of Korea</figcaption>
          </figure>
        </div>
      </section>
      <section class="section committees">
        <div class="section-shell">
          <div class="section-heading compact reveal">
            <p class="eyebrow">International Advisory Board</p>
            <h2>Global advisory leadership across hantavirus-affected regions.</h2>
          </div>
          {advisory_grid(prefix)}
        </div>
      </section>
      {contact_section()}"""


def interpolate_content(value: str) -> str:
    conference = SITE_CONTENT.get("conference", {})

    def replace(match: re.Match[str]) -> str:
        return str(conference.get(match.group(1), match.group(0)))

    return re.sub(r"\{\{conference\.([a-z0-9_]+)\}\}", replace, value)


def content_page_href(prefix: str, page_id: str) -> str:
    page = PAGE_BY_ID.get(page_id)
    if not page:
        return "#"
    return local(prefix, _page_href(page_id))


def content_href(prefix: str, item: dict[str, object]) -> str:
    if item.get("page_id"):
        return content_page_href(prefix, str(item["page_id"]))
    if item.get("site_link"):
        href = str(SITE_CONTENT.get("links", {}).get(str(item["site_link"]), "#"))
    else:
        href = str(item.get("url") or item.get("href") or "#")
    if href.startswith(("http://", "https://", "mailto:", "tel:", "#")):
        return href
    return local(prefix, href.lstrip("/"))


def content_actions(prefix: str, actions: list[dict[str, object]], *, page_actions: bool = False) -> str:
    if not actions:
        return ""
    links = []
    class_map = {
        "primary": "button-primary",
        "secondary": "button-secondary",
        "outline": "button-outline",
        "ghost": "button-ghost",
        "secondary-light": "button-secondary light",
    }
    for action in actions:
        href = content_href(prefix, action)
        label = escape(interpolate_content(str(action.get("label", "Open"))))
        klass = class_map.get(str(action.get("style", "primary")), "button-primary")
        links.append(f'<a class="button {klass}" href="{escape(href, quote=True)}"{external_attrs(href)}>{label}</a>')
    extra = " page-actions" if page_actions else ""
    return f'<div class="hero-actions{extra}">{"".join(links)}</div>'


def content_paragraphs(data: dict[str, object]) -> str:
    paragraphs = data.get("paragraphs", [])
    if not isinstance(paragraphs, list):
        return ""
    return "".join(f"<p>{escape(interpolate_content(str(paragraph)))}</p>" for paragraph in paragraphs)


def mark_content_section(html: str, section: dict[str, object]) -> str:
    section_id = escape(str(section.get("id", "section")), quote=True)
    section_type = escape(str(section.get("type", "unknown")), quote=True)
    marker = f'data-cms-section="{section_id}" data-cms-type="{section_type}"'
    return re.sub(r"<(section|div)(\s)", rf"<\1 {marker}\2", html, count=1)


def content_breadcrumbs(prefix: str, page: dict[str, object]) -> list[tuple[str, str | None]]:
    crumbs: list[tuple[str, str | None]] = [("Home", local(prefix))]
    if str(page.get("route", "")).startswith("former-meetings/"):
        crumbs.append(("Former Meetings", content_page_href(prefix, "former")))
    if page.get("conference_page") and page["id"] != "ich2026":
        crumbs.append(("ICH2026", content_page_href(prefix, "ich2026")))
    crumbs.append((str(page.get("title", page["id"])).split(" | ", 1)[0], None))
    return crumbs


def render_home_hero(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    conference = SITE_CONTENT["conference"]
    image_path = str(data.get("image", "ui/home-science-hero.webp"))
    hero_media = responsive_image(
        prefix,
        image_path,
        str(data.get("image_alt", "")),
        picture_class="hero-media is-active",
        loading="eager",
        decoding="async",
        fetchpriority="high",
        sizes="100vw",
        picture_attrs_extra={"aria_hidden": "false"},
    )
    actions = data.get("actions", [])
    actions_html = content_actions(prefix, actions if isinstance(actions, list) else [])
    panel_href = content_page_href(prefix, str(data.get("panel_link_page_id", "registration")))
    memory_panel = ""
    if data.get("panel_mode") == "archive":
        cover = str(PAGE_BY_ID["ich2026-gallery"]["hero_image"])
        memory_panel = f'''
          <aside class="hero-panel conference-memory" aria-label="ICH2026 conference memories">
            <a href="{panel_href}" class="conference-memory-link">
              {responsive_image(prefix, cover, 'ICH2026 participants beside Lake Llanquihue', loading='eager', sizes='(max-width: 780px) 40vw, 190px')}
              <span class="conference-memory-copy"><span class="conference-memory-kicker">ICH2026 · Puerto Varas</span>
              <strong>Conference memories</strong><span>November 1–5, 2026</span>
              <span class="conference-memory-action"><img src="{prefix}assets/icons/images.svg" width="20" height="20" alt="" aria-hidden="true">{escape(str(data.get('panel_link_label', 'View photo gallery')))}</span></span>
            </a>
          </aside>'''
    else:
        memory_panel = f"""<aside class="hero-panel" aria-label="ICH2026 conference brief">
          <div class="hero-panel-kicker">{escape(str(data.get('panel_kicker', 'ICH2026')))}</div>
          <span class="hero-panel-title">{escape(str(data.get('panel_title', '')))}</span>
          <strong class="hero-panel-date">{escape(str(data.get('panel_date', conference['dates_label'])))}</strong>
          <div class="hero-panel-meta" aria-label="Conference location and venue">
            <span>{escape(str(data.get('panel_location', conference['location'])))}</span>
            <span>{escape(str(data.get('panel_venue', conference['venue'])))}</span>
            {f'<span class="hero-panel-deadline">{escape(str(data.get("panel_deadline_prefix", "Abstract deadline:")))} {escape(conference["abstract_deadline"])}</span>' if data.get('show_abstract_deadline', True) else ''}
          </div>
          <div class="countdown" data-countdown="{escape(str(data.get('countdown_date', conference['start_date'])), quote=True)}" aria-label="Time until ICH2026">
            <div class="countdown-unit"><span class="countdown-val" data-unit="days">--</span><span class="countdown-label">Days</span></div>
            <div class="countdown-unit"><span class="countdown-val" data-unit="hours">--</span><span class="countdown-label">Hours</span></div>
            <div class="countdown-unit"><span class="countdown-val" data-unit="minutes">--</span><span class="countdown-label">Minutes</span></div>
          </div>
          <a class="hero-panel-link" href="{panel_href}">{escape(str(data.get('panel_link_label', 'Submit abstract')))}</a>
        </aside>"""
    html = f"""
      <section class="hero" aria-labelledby="hero-title" data-active-hero="0">
        <div class="hero-slides">{hero_media}</div>
        <div class="hero-overlay"></div>
        <div class="hero-content reveal is-visible">
          <p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p>
          <h1 id="hero-title">{escape(str(data.get('title', '')))}</h1>
          <p class="hero-lede">{escape(str(data.get('lede', '')))}</p>
          {actions_html}
        </div>
        {memory_panel}
      </section>"""
    return mark_content_section(html, section)


def render_page_hero(prefix: str, page: dict[str, object], section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    actions = data.get("actions", [])
    ctas = []
    class_map = {
        "primary": "button-primary",
        "secondary": "button-secondary",
        "ghost": "button-ghost",
    }
    if isinstance(actions, list):
        for action in actions:
            ctas.append(
                (
                    str(action.get("label", "Open")),
                    content_href(prefix, action),
                    class_map.get(str(action.get("style", "primary")), "button-primary"),
                )
            )
    crumbs = content_breadcrumbs(prefix, page) if data.get("breadcrumbs") else None
    html = page_hero(
        prefix,
        str(data.get("eyebrow", "")),
        str(data.get("title", page.get("title", ""))),
        str(data.get("lede", "")),
        str(data.get("image", page.get("hero_image", "ui/social-preview.jpg"))),
        ctas or None,
        breadcrumbs=crumbs,
        image_credit=str(data.get("image_credit", "")),
    )
    return mark_content_section(html, section)


def render_split_text(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    variant = str(section.get("variant", "intro"))
    actions = data.get("actions", [])
    actions_html = content_actions(prefix, actions if isinstance(actions, list) else [])
    copy = content_paragraphs(data) + actions_html
    if variant == "workshop":
        html = f"""
          <section class="section ich-workshop"><div class="section-shell ich-workshop-layout">
            <div class="section-heading reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(interpolate_content(str(data.get('heading', ''))))}</h2></div>
            <div class="prose reveal">{copy}</div>
          </div></section>"""
    elif variant == "awards":
        html = f"""
          <section class="section intro-band"><div class="section-shell archive-awards reveal">
            <p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p>
            <div><h2>{escape(interpolate_content(str(data.get('heading', ''))))}</h2>{copy}</div>
          </div></section>"""
    else:
        html = f"""
          <section class="section intro-band"><div class="section-shell two-column">
            <div class="section-heading reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(interpolate_content(str(data.get('heading', ''))))}</h2></div>
            <div class="prose reveal">{copy}</div>
          </div></section>"""
    return mark_content_section(html, section)


def render_heading_text(section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    variant = str(section.get("variant", "data"))
    section_class = "data-section" if variant == "data" else "intro-band"
    html = f"""
      <section class="section {section_class}"><div class="section-shell">
        <div class="section-heading compact reveal">
          <p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p>
          <h2>{escape(str(data.get('heading', '')))}</h2>
          {content_paragraphs(data)}
        </div>
      </div></section>"""
    return mark_content_section(html, section)


def render_single_image(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    html = f"""
      <section class="section intro-band"><div class="section-shell society-gallery single-image" aria-label="{escape(str(data.get('caption', 'Image')), quote=True)}">
        <figure class="reveal">{responsive_image(prefix, str(data.get('image', '')), str(data.get('alt', '')), loading='lazy', decoding='async', sizes='(max-width: 780px) 100vw, 1180px')}<figcaption>{escape(str(data.get('caption', '')))}</figcaption></figure>
      </div></section>"""
    return mark_content_section(html, section)


def render_logo_mark(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    html = f"""
      <section class="section intro-band"><div class="section-shell about-logo-card reveal">
        {responsive_image(prefix, str(data.get('image', SITE_CONTENT['brand']['logo'])), str(data.get('alt', '')), loading='lazy', decoding='async', sizes='190px')}
        <div><span>{escape(str(data.get('label', '')))}</span></div>
      </div></section>"""
    return mark_content_section(html, section)


def render_feature_grid(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    items_html = []
    for item in data.get("items", []):
        href = content_href(prefix, item)
        items_html.append(
            f'<a class="focus-item reveal" role="listitem" href="{escape(href, quote=True)}">'
            f'<span>{escape(str(item.get("number", "")))}</span><h3>{escape(str(item.get("title", "")))}</h3>'
            f'<p>{escape(str(item.get("description", "")))}</p><strong>{escape(str(item.get("link_label", "Learn more")))}</strong></a>'
        )
    html = f"""
      <section class="section data-section"><div class="section-shell">
        <div class="section-heading compact reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2></div>
        <div class="focus-grid" role="list">{''.join(items_html)}</div>
      </div></section>"""
    return mark_content_section(html, section)


def render_opportunity_grid(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    items_html = []
    for item in data.get("items", []):
        if not isinstance(item, dict):
            continue
        details = item.get("details", [])
        details_html = ""
        if isinstance(details, list) and details:
            details_html = "<ul>" + "".join(f"<li>{escape(str(detail))}</li>" for detail in details) + "</ul>"
        actions = item.get("actions", [])
        actions_html = content_actions(prefix, actions if isinstance(actions, list) else [])
        deadline = interpolate_content(str(item.get("deadline", "")))
        items_html.append(
            '<article class="opportunity-item reveal" role="listitem">'
            '<div class="opportunity-meta">'
            f'<span>{escape(str(item.get("tag", "Opportunity")))}</span>'
            f'<strong>{escape(str(item.get("deadline_label", "Deadline")))} {escape(deadline)}</strong>'
            "</div>"
            f'<h3>{escape(str(item.get("title", "")))}</h3>'
            f'<p>{escape(str(item.get("description", "")))}</p>'
            f"{details_html}{actions_html}</article>"
        )
    introduction = str(data.get("introduction", ""))
    intro_html = f'<p class="opportunity-introduction">{escape(introduction)}</p>' if introduction else ""
    html = f"""
      <section class="section data-section registration-opportunities"><div class="section-shell">
        <div class="section-heading compact reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2>{intro_html}</div>
        <div class="opportunity-grid" role="list">{''.join(items_html)}</div>
      </div></section>"""
    return mark_content_section(html, section)


def render_award_profiles(section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    profiles = []
    for item in data.get("items", []):
        if not isinstance(item, dict):
            continue
        historical_note = str(item.get("historical_note", ""))
        note_html = f'<p class="award-historical-note">{escape(historical_note)}</p>' if historical_note else ""
        profiles.append(
            '<article class="award-profile reveal" role="listitem">'
            f'<span class="award-profile-number">{escape(str(item.get("number", "")))}</span>'
            f'<h3>{escape(str(item.get("title", "")))}</h3>'
            f'<p>{escape(str(item.get("description", "")))}</p>{note_html}</article>'
        )
    introduction = str(data.get("introduction", ""))
    intro_html = f"<p>{escape(introduction)}</p>" if introduction else ""
    html = f"""
      <section class="section intro-band award-profiles-section"><div class="section-shell">
        <div class="award-profiles-intro reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2>{intro_html}</div>
        <div class="award-profile-grid" role="list">{''.join(profiles)}</div>
      </div></section>"""
    return mark_content_section(html, section)


def render_award_link(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    href = content_href(prefix, data)
    html = f'<section id="{escape(str(section.get("id", "award-link")), quote=True)}" class="award-shortcut"><div class="section-shell"><a href="{escape(href, quote=True)}">{escape(str(data.get("label", "ISH Awards 2026")))}<span aria-hidden="true">&rarr;</span></a></div></section>'
    return mark_content_section(html, section)


def render_conference_awards(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    items = COLLECTIONS.get(str(data.get("collection", "award_recipients")), [])
    groups = []
    for award in dict.fromkeys(str(item.get("award", "")) for item in items):
        profiles = []
        for item in items:
            if item.get("award") != award:
                continue
            photo = responsive_image(prefix, str(item["image"]), "", loading="lazy", decoding="async", sizes="176px", aria_hidden="true", picture_attrs_extra={"data-recipient": str(item.get("id", ""))}) if item.get("image") else ""
            paragraphs = "".join(f'<p>{escape(str(value))}</p>' for value in item.get("paragraphs", []))
            biography = f'<details class="speaker-biography"><summary>Biography</summary>{paragraphs}</details>' if paragraphs else ""
            abstract = "".join(f'<p>{escape(str(value))}</p>' for value in item.get("abstract", []))
            abstract_html = f'<details class="speaker-biography"><summary>Award lecture abstract</summary>{abstract}</details>' if abstract else ""
            lecture = f'<div class="conference-award-lecture"><span>Award Lecture</span><h5>{escape(str(item["lecture_title"]))}</h5></div>' if item.get("lecture_title") else ""
            orcid = f'<a class="text-link" href="{escape(str(item["url"]), quote=True)}" target="_blank" rel="noreferrer">ORCID profile</a>' if item.get("url") else ""
            profiles.append(f'<article class="conference-award-person"><div class="conference-award-person-header">{photo}<div><h4>{escape(str(item.get("name", "")))}</h4><p class="conference-award-affiliation">{escape(str(item.get("affiliation", "")))}</p></div></div><div class="conference-award-details">{lecture}<div class="conference-award-disclosures">{biography}{abstract_html}</div>{orcid}</div></article>')
        recipient_label = "Co-recipients" if len(profiles) > 1 else "Recipient"
        group_class = "is-shared" if len(profiles) > 1 else "is-single"
        groups.append(f'<div class="conference-award-group {group_class}"><div class="conference-award-heading"><h3>{escape(award)}</h3><span>{recipient_label}</span></div><div class="conference-award-profiles">{"".join(profiles)}</div></div>')
    archive_links = "".join(f'<a href="{escape(content_href(prefix, action), quote=True)}">{escape(str(action.get("label", "Previous award recipients")))}<span aria-hidden="true">{"&darr;" if str(action.get("url", "")).startswith("#") else "&rarr;"}</span></a>' for action in data.get("actions", []))
    archive_nav = f'<nav class="conference-award-archive" aria-label="Award history">{archive_links}</nav>' if archive_links else ""
    html = f'<section id="{escape(str(section.get("id", "award-recipients-2026")), quote=True)}" class="section conference-awards"><div class="section-shell"><div class="section-heading compact reveal"><p class="eyebrow">{escape(str(data.get("eyebrow", "")))}</p><h2>{escape(str(data.get("heading", "")))}</h2><p>{escape(str(data.get("introduction", "")))}</p></div><div class="conference-award-groups">{"".join(groups)}</div>{archive_nav}</div></section>'
    return mark_content_section(html, section)


def render_award_archive(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    award_items = COLLECTIONS.get(str(data.get("collection", "awards")), [])
    group_sections = []
    for group in data.get("groups", []):
        if not isinstance(group, dict):
            continue
        group_id = str(group.get("id", ""))
        recipients = sorted(
            (item for item in award_items if str(item.get("award", "")) == group_id),
            key=lambda item: int(str(item.get("year", "0"))) if str(item.get("year", "")).isdigit() else 0,
            reverse=True,
        )
        rows = []
        for recipient in recipients:
            year = str(recipient.get("year", ""))
            rows.append(
                '<li class="award-recipient">'
                f'<time datetime="{escape(year, quote=True)}">{escape(year)}</time>'
                f'<div><strong>{escape(str(recipient.get("recipient", "")))}</strong><span>{escape(str(recipient.get("location", "")))}</span></div>'
                "</li>"
            )
        group_sections.append(
            '<section class="award-history-group">'
            f'<h3>{escape(str(group.get("title", "")))}</h3><ol>{"".join(rows)}</ol></section>'
        )
    image_html = ""
    image = str(data.get("image", ""))
    if image:
        image_html = (
            '<figure class="award-history-figure reveal">'
            f'{responsive_image(prefix, image, str(data.get("image_alt", "")), loading="lazy", decoding="async", sizes="(max-width: 780px) 92vw, 520px")}'
            f'<figcaption>{escape(str(data.get("caption", "")))}</figcaption></figure>'
        )
    actions = data.get("actions", [])
    html = f"""
      <section id="{escape(str(section.get('id', 'award-history')), quote=True)}" class="section data-section award-history-section"><div class="section-shell">
        <div class="award-history-lead"><div class="section-heading compact reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2><p>{escape(str(data.get('introduction', '')))}</p>{content_actions(prefix, actions if isinstance(actions, list) else [])}</div>{image_html}</div>
        <div class="award-history-grid">{''.join(group_sections)}</div>
      </div></section>"""
    return mark_content_section(html, section)


def render_link_tags(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    href = content_page_href(prefix, str(data.get("page_id", "programme")))
    links = "".join(f'<a href="{href}">{escape(str(label))}</a>' for label in data.get("items", []))
    html = f"""
      <section class="section research-domains"><div class="section-shell research-domain-layout">
        <div class="section-heading reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2></div>
        <div class="domain-list reveal" aria-label="Hantavirus research domains">{links}</div>
      </div></section>"""
    return mark_content_section(html, section)


def render_cta(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    actions = data.get("actions", [])
    section_class = "intro-band" if section.get("variant") == "intro" else "contact-band"
    html = f"""
      <section class="section {section_class}"><div class="section-shell contact-layout">
        <div class="section-heading reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2></div>
        <div class="contact-actions reveal">{content_actions(prefix, actions if isinstance(actions, list) else [])}</div>
      </div></section>"""
    return mark_content_section(html, section)


def render_rich_text(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    actions = data.get("actions", [])
    html = f"""
      <section class="section intro-band"><div class="section-shell editable-rich-section">
        <div class="section-heading compact reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2></div>
        <div class="prose reveal">{sanitize_rich_html(str(data.get('body_html', '')))}{content_actions(prefix, actions if isinstance(actions, list) else [])}</div>
      </div></section>"""
    return mark_content_section(html, section)


def render_people_directory(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    html = f"""
      <section class="section committees"><div class="section-shell">
        <div class="section-heading compact reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2></div>
        {advisory_grid(prefix)}
      </div></section>"""
    return mark_content_section(html, section)


def render_committees(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    scientific_people = committee_grid(prefix, SCIENTIFIC_COMMITTEE, "committee-people-grid committee-directory-grid")
    local_people = committee_grid(prefix, LOCAL_COMMITTEE, "committee-people-grid committee-directory-grid")
    html = f"""
      <section class="section committees committee-directory ich-committee-inline" id="committees">
        <div class="section-shell">
          <div class="section-heading compact reveal">
            <p class="eyebrow">{escape(str(data.get('eyebrow', 'Organizing Committees')))}</p>
            <h2>{escape(str(data.get('heading', 'International scientific direction and Chilean local organization.')))}</h2>
            <p>{escape(str(data.get('description', 'Scientific and local teams coordinating ICH2026 in Puerto Varas.')))}</p>
          </div>
          <div class="committee-tabs reveal" role="group" aria-label="Filter committees">
            <button type="button" class="is-active" data-committee-filter="all">All</button>
            <button type="button" data-committee-filter="scientific">Scientific</button>
            <button type="button" data-committee-filter="local">Local</button>
          </div>
          <div class="committee-directory-columns" data-committee-view="all">
            <div class="committee-section" data-committee-section="scientific">
              <div class="committee-label reveal"><span>Scientific Committee</span><p>International scientific direction for the conference programme.</p></div>
              {scientific_people}
            </div>
            <div class="committee-section" data-committee-section="local">
              <div class="committee-label reveal"><span>Local Organizing Committee</span><p>Chilean host institutions coordinating the Puerto Varas meeting.</p></div>
              {local_people}
            </div>
          </div>
        </div>
      </section>"""
    return mark_content_section(html, section)


def render_contact(section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    contacts = "".join(
        f'<a class="contact-email" href="mailto:{escape(item["email"], quote=True)}">{escape(item["label"])}: {escape(item["email"])}</a>'
        for item in SITE_CONTENT.get("contacts", [])
    )
    html = f"""
      <section class="section contact" id="contact"><div class="section-shell contact-layout">
        <div class="section-heading reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', 'Contact')))}</p><h2>{escape(str(data.get('heading', 'Institutional and ICH2026 contacts')))}</h2></div>
        <div class="contact-actions reveal">{contacts}</div>
      </div></section>"""
    return mark_content_section(html, section)


def render_conference_hero(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    meta_html = []
    for item in data.get("meta", []):
        link = ""
        if item.get("url"):
            href = str(item["url"])
            link = (
                f'<a class="text-link inline-map-link" href="{escape(href, quote=True)}" target="_blank" rel="noreferrer">'
                f'{travel_icon("map-pin")}<span>{escape(str(item.get("link_label", "Open")))}</span></a>'
            )
        value_class = " class=\"ich-hero-map-line\"" if link else ""
        meta_html.append(
            f'<span>{escape(str(item.get("label", "")))}</span><strong{value_class}><span>{escape(str(item.get("value", "")))}</span>{link}</strong>'
        )
    actions = data.get("actions", [])
    html = f"""
      <section class="ich-hero" aria-labelledby="ich-title">
        {responsive_image(prefix, str(data.get('image', 'ich2026/ich2026-logo-landscape.png')), str(data.get('image_alt', '')), class_name='ich-hero-bg', fetchpriority='high', sizes='100vw')}
        <div class="ich-hero-overlay"></div>
        <a class="ich-hero-ish-logo" href="{local(prefix)}" aria-label="{escape(SITE_CONTENT['name'], quote=True)} home">
          {responsive_image(prefix, SITE_CONTENT['brand']['logo'], f"{SITE_CONTENT['name']} logo", loading='eager', decoding='async', sizes='(max-width: 780px) 96px, 132px')}
        </a>
        <div class="ich-hero-copy reveal is-visible">
          <p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p>
          <h1 id="ich-title">{escape(str(data.get('title', '')))}</h1>
          <p class="hero-lede">{escape(str(data.get('lede', '')))}</p>
          <div class="ich-hero-meta" aria-label="Conference details">{''.join(meta_html)}</div>
          {content_actions(prefix, actions if isinstance(actions, list) else [], page_actions=True)}
        </div>
      </section>"""
    return mark_content_section(html, section)


def render_summary(section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    conference = SITE_CONTENT.get("conference", {})
    items = []
    for item in data.get("items", []):
        value = item.get("value", "")
        if item.get("conference_field"):
            value = conference.get(item["conference_field"], value)
        items.append(f'<div class="summary-item"><span>{escape(str(item.get("label", "")))}</span><strong>{escape(str(value))}</strong></div>')
    html = f'<section class="conference-summary" aria-label="{escape(str(data.get("aria_label", "Quick facts")), quote=True)}">{"".join(items)}</section>'
    return mark_content_section(html, section)


def render_carousel(prefix: str, section: dict[str, object]) -> str:
    html = f'<section class="section intro-band">{location_carousel(prefix)}</section>'
    return mark_content_section(html, section)


def render_speakers(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    people = COLLECTIONS.get(str(data.get("collection", "speakers")), [])
    cards = []
    for person in sorted(people, key=lambda person: str(person.get("sort_name", person.get("name", ""))).casefold()):
        paragraphs = "".join(f'<p>{escape(str(paragraph))}</p>' for paragraph in person.get("paragraphs", []))
        role = f'<p class="speaker-role">{escape(str(person.get("role", "")))}</p>' if person.get("role") else ""
        keynote_title = str(person.get("keynote_title", "")).strip()
        keynote = f'<div class="speaker-keynote"><span>Keynote</span><h3>{escape(keynote_title)}</h3></div>' if keynote_title else '<p class="speaker-keynote-pending">Keynote title to be announced.</p>'
        link = ""
        if person.get("url"):
            link = f'<a class="text-link" href="{escape(person["url"], quote=True)}" target="_blank" rel="noreferrer">{escape(person.get("link_label", "Profile"))}</a>'
        cards.append(
            f'<article class="speaker reveal">{responsive_image(prefix, person["image"], person["name"], loading="lazy", decoding="async", sizes="196px")}<div><h2>{escape(person["name"])}</h2>{role}<p class="speaker-meta">{escape(person.get("affiliation", ""))}</p>{keynote}<details class="speaker-biography"><summary>Biography</summary>{paragraphs}</details>{link}</div></article>'
        )
    html = f'<section class="section speakers"><div class="section-shell speaker-grid">{"".join(cards)}</div></section>'
    return mark_content_section(html, section)


def render_programme_tracks(section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    tracks = []
    for track in data.get("tracks", []):
        class_name = "program-track highlight reveal" if track.get("highlight") else "program-track reveal"
        items = "".join(f"<li>{escape(str(item))}</li>" for item in track.get("items", []))
        note = f'<p class="track-note">{escape(str(track.get("note", "")))}</p>' if track.get("note") else ""
        tracks.append(
            f'<article class="{class_name}"><p class="track-date">{escape(str(track.get("date", "")))}</p><h3>{escape(str(track.get("title", "")))}</h3><p>{escape(str(track.get("description", "")))}</p><ul>{items}</ul>{note}</article>'
        )
        if data.get("collapsible"):
            tracks[-1] = f'<details class="programme-topics"><summary><span>{escape(str(track.get("date", "")))}</span><strong>{escape(str(track.get("title", "")))}</strong></summary><div><p>{escape(str(track.get("description", "")))}</p><ul>{items}</ul>{note}</div></details>'
    if data.get("collapsible"):
        html = f'<section class="section programme-topics-section"><div class="section-shell"><div class="section-heading compact"><p class="eyebrow">{escape(str(data.get("eyebrow", "")))}</p><h2>{escape(str(data.get("heading", "")))}</h2></div>{"".join(tracks)}</div></section>'
        return mark_content_section(html, section)
    html = f"""
      <section class="section program"><div class="section-shell">
        <div class="program-intro reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2><p>{escape(str(data.get('introduction', '')))}</p></div>
        <div class="program-grid program-support">{''.join(tracks)}</div>
      </div></section>"""
    return mark_content_section(html, section)


def render_programme_arrival(section: dict[str, object]) -> str:
    data = section.get("data", {})
    html = f"""
      <section class="programme-arrival"><div class="section-shell">
        <div><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2><p>{escape(str(data.get('venue', '')))}</p></div>
        <dl><div><dt>On-site registration</dt><dd>{escape(str(data.get('registration_time', '')))}</dd></div><div><dt>Opening Event</dt><dd>{escape(str(data.get('opening_time', '')))}</dd></div></dl>
        <p class="programme-arrival-note">{escape(str(data.get('note', '')))}</p>
      </div></section>"""
    return mark_content_section(html, section)


def render_programme_agenda(section: dict[str, object]) -> str:
    data = section.get("data", {})
    days = []
    for day in data.get("days", []):
        events = []
        for event in day.get("events", []):
            kind = str(event.get("kind", "scientific"))
            kind_class = kind if kind in {"scientific", "optional", "social", "workshop"} else "scientific"
            detail = f'<p>{escape(str(event["detail"]))}</p>' if event.get("detail") else ""
            events.append(f'<div class="programme-event is-{kind_class}"><span class="programme-event-time">{escape(str(event.get("time", "")))}</span><div><h3>{escape(str(event.get("title", "")))}</h3>{detail}</div></div>')
        days.append(f'<div class="programme-day"><div class="programme-day-label"><h3>{escape(str(day.get("day", "")))}</h3><span>{escape(str(day.get("date", "")))}</span></div><div>{"".join(events)}</div></div>')
    html = f'<section class="section programme-agenda"><div class="section-shell"><div class="section-heading compact"><p class="eyebrow">{escape(str(data.get("eyebrow", "")))}</p><h2>{escape(str(data.get("heading", "")))}</h2><p>{escape(str(data.get("note", "")))}</p></div><div class="programme-days">{"".join(days)}</div></div></section>'
    return mark_content_section(html, section)


def render_presentation_guidelines(section: dict[str, object]) -> str:
    data = section.get("data", {})
    items = []
    for item in data.get("items", []):
        note = f'<small>{escape(str(item["note"]))}</small>' if item.get("note") else ""
        items.append(f'<div><h3>{escape(str(item.get("title", "")))}</h3><strong>{escape(str(item.get("value", "")))}</strong><p>{escape(str(item.get("detail", "")))}</p>{note}</div>')
    html = f'<section class="section programme-guidelines"><div class="section-shell"><div class="section-heading compact"><p class="eyebrow">{escape(str(data.get("eyebrow", "")))}</p><h2>{escape(str(data.get("heading", "")))}</h2></div><div class="programme-guideline-items">{"".join(items)}</div></div></section>'
    return mark_content_section(html, section)


def render_media_split(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    image_href = content_href(prefix, {"site_link": data.get("image_url_site_link")}) if data.get("image_url_site_link") else ""
    if data.get("image_url"):
        image_href = content_href(prefix, {"url": data["image_url"]})
    image_html = responsive_image(prefix, str(data.get("image", "")), str(data.get("image_alt", "")), loading="lazy", decoding="async", sizes="(max-width: 780px) 92vw, 620px")
    if image_href:
        image_html = f'<a href="{escape(image_href, quote=True)}"{external_attrs(image_href)} aria-label="Open linked resource">{image_html}</a>'
    actions = data.get("actions", [])
    workshop = section.get("variant") == "workshop-access"
    access = data.get("access", {})
    access_html = ""
    if workshop and isinstance(access, dict):
        password = escape(str(access.get("password", "")))
        access_html = f'''
          <dl class="workshop-credentials">
            <div><dt>Zoom meeting ID</dt><dd>{escape(str(access.get('meeting_id', '')))}</dd></div>
            <div><dt>Passcode</dt><dd><strong>{password}</strong>
              <button class="news-copy-button" type="button" data-copy-text="{escape(str(access.get('password', '')), quote=True)}" aria-label="Copy Zoom password" title="Copy passcode">
                <span class="news-copy-icon" aria-hidden="true"></span><span data-copy-label aria-live="polite">Copy</span>
              </button>
            </dd></div>
          </dl>'''
    section_attrs = f' id="{escape(str(section["id"]), quote=True)}"' if workshop else ""
    section_class = " workshop-access" if workshop else " conference-poster" if section.get("variant") == "poster" else ""
    actions_html = content_actions(prefix, actions if isinstance(actions, list) else [])
    html = f"""
      <section{section_attrs} class="section intro-band{section_class}"><div class="section-shell registration-flow-layout">
        <div class="section-heading reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2>{content_paragraphs(data)}{actions_html}{access_html}</div>
        <figure class="registration-portal reveal">{image_html}<figcaption>{escape(str(data.get('caption', '')))}</figcaption></figure>
      </div></section>"""
    return mark_content_section(html, section)


def render_fee_table(section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    columns = data.get("columns", [])
    rows = data.get("rows", [])
    headings = []
    for column in columns:
        detail = f'{"<br>" if not column.get("status") else ""}<span>{escape(str(column.get("detail", "")))}</span>' if column.get("detail") else ""
        status = f'<strong class="fee-status">{escape(str(column["status"]))}</strong>' if column.get("status") else ""
        headings.append(f'<th scope="col">{escape(str(column.get("label", "")))}{status}{detail}</th>')
    body_rows = []
    for row in rows:
        detail = f' <span>{escape(str(row.get("category_detail", "")))}</span>' if row.get("category_detail") else ""
        values = []
        for index, value in enumerate(row.get("values", []), start=1):
            klass = ' class="fee-usd"' if index in {2, 4} else ""
            values.append(f'<td{klass}>{escape(str(value))}</td>')
        row_class = ' class="is-restricted"' if row.get("highlight") else ""
        body_rows.append(f'<tr{row_class}><th scope="row">{escape(str(row.get("category", "")))}{detail}</th>{"".join(values)}</tr>')
    notice = data.get("notice", {})
    notice_html = ""
    if isinstance(notice, dict) and notice.get("body"):
        notice_html = f'<aside class="fee-access-notice reveal" aria-label="{escape(str(notice.get("heading", "Important fee information")), quote=True)}"><strong>{escape(str(notice.get("heading", "Important fee information")))}</strong><p>{escape(str(notice.get("body", "")))}</p></aside>'
    html = f"""
      <section class="section data-section"><div class="section-shell">
        <div class="section-heading compact reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2>{content_paragraphs(data)}</div>
        <div class="fee-table-wrap reveal"><table class="fee-table"><caption>{escape(str(data.get('caption', 'Registration fees')))}</caption><thead><tr>{''.join(headings)}</tr></thead><tbody>{''.join(body_rows)}</tbody></table></div>{notice_html}
      </div></section>"""
    return mark_content_section(html, section)


def render_price_callout(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    actions = data.get("actions", [])
    secondary_price = str(data.get("secondary_price", ""))
    secondary_price_html = f'<em class="andv-workshop-usd">{escape(secondary_price)}</em>' if secondary_price else ""
    html = f"""
      <section class="section intro-band"><div class="section-shell andv-fee-layout">
        <div class="section-heading reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2></div>
        <div class="andv-fee-card reveal"><span>{escape(str(data.get('label', '')))}</span><strong class="andv-workshop-price">{escape(str(data.get('price', '')))}</strong>{secondary_price_html}<p>{escape(str(data.get('description', '')))}</p>{content_actions(prefix, actions if isinstance(actions, list) else [])}</div>
      </div></section>"""
    return mark_content_section(html, section)


def render_venue_overview(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    steps = "".join(
        f'<div><span>{escape(str(item.get("label", "")))}</span><strong>{escape(str(item.get("title", "")))}</strong><small>{escape(str(item.get("description", "")))}</small></div>'
        for item in data.get("steps", [])
    )
    shortcuts = []
    for item in data.get("shortcuts", []):
        href = content_href(prefix, item)
        shortcuts.append(
            f'<a href="{escape(href, quote=True)}"{external_attrs(href)}>{travel_icon(str(item.get("icon", "car")))}<span><strong>{escape(str(item.get("title", "")))}</strong><small>{escape(str(item.get("description", "")))}</small></span></a>'
        )
    section_id = escape(str(section.get("id", "getting-there")), quote=True)
    html = f"""
      <section id="{section_id}" class="section venue"><div class="section-shell venue-layout">
        <div class="venue-copy reveal">
          <p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2>
          <div class="venue-address"><span>{escape(str(data.get('address_label', 'Venue address')))}</span><a href="{escape(str(data.get('map_url', '')), quote=True)}" target="_blank" rel="noreferrer">{escape(str(data.get('address', '')))}</a></div>
          <div class="travel-steps">{steps}</div><div class="travel-shortcuts" aria-label="Priority travel resources">{''.join(shortcuts)}</div>
        </div>
        <figure class="venue-image reveal">{responsive_image(prefix, str(data.get('image', '')), str(data.get('image_alt', '')), loading='lazy', decoding='async', sizes='(max-width: 1060px) 100vw, 520px')}<figcaption>{escape(str(data.get('caption', '')))}</figcaption></figure>
      </div></section>"""
    return mark_content_section(html, section)


def render_venue_anchor_nav(section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    links = "".join(
        f'<a href="{escape(str(item.get("url", "#")), quote=True)}">{escape(str(item.get("label", "")))}</a>'
        for item in data.get("items", [])
    )
    html = f"""
      <section class="venue-anchor-band" aria-label="{escape(str(data.get('label', 'Venue and travel sections')), quote=True)}">
        <div class="section-shell"><nav class="venue-anchor-nav">{links}</nav></div>
      </section>"""
    return mark_content_section(html, section)


def render_transfer_directory(section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    items = COLLECTIONS.get(str(data.get("collection", "transfers")), [])
    entries = []
    for item in items:
        routes = "".join(f"<li>{escape(str(route))}</li>" for route in item.get("routes", []))
        conditions = "".join(f"<li>{escape(str(value))}</li>" for value in item.get("conditions", []))
        rate_values = "".join(
            f"<strong>{escape(str(value))}</strong>"
            for value in (item.get("clp_rate", ""), item.get("usd_rate", ""))
            if value
        )
        phone = str(item.get("phone", ""))
        email = str(item.get("email", ""))
        url = str(item.get("url", ""))
        contacts = "".join(
            value
            for value in [
                f'<a href="mailto:{escape(email, quote=True)}">{escape(email)}</a>' if email else "",
                f'<a href="tel:{escape(re.sub(r"[^+0-9]", "", phone), quote=True)}">{escape(phone)}</a>' if phone else "",
                f'<a href="{escape(url, quote=True)}"{external_attrs(url)}>Operator website</a>' if url else "",
            ]
            if value
        )
        primary_class = " is-primary" if item.get("primary") else ""
        entries.append(
            f"""
            <article class="transfer-entry{primary_class} reveal">
              <div class="transfer-entry-heading"><span>{escape(str(item.get('service_type', 'Transfer service')))}</span><h3>{escape(str(item.get('name', '')))}</h3><p>{escape(str(item.get('includes', '')))}</p></div>
              <div class="transfer-entry-route"><span>Route</span><ul>{routes}</ul></div>
              <div class="transfer-entry-rate">{rate_values}<small>{escape(str(item.get('price_basis', '')))}</small><span>{escape(str(item.get('duration', '')))}</span></div>
              {f'<ul class="transfer-conditions">{conditions}</ul>' if conditions else ''}
              <div class="transfer-entry-contact">{contacts}</div>
            </article>"""
        )
    section_id = escape(str(section.get("id", "airport-transfers")), quote=True)
    html = f"""
      <section id="{section_id}" class="section travel-directory transfer-directory"><div class="section-shell">
        <div class="travel-directory-heading reveal"><div><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2></div><p>{escape(str(data.get('introduction', '')))}</p></div>
        <div class="transfer-directory-list">{''.join(entries)}</div>
      </div></section>"""
    return mark_content_section(html, section)


def render_hotel_directory(section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    items = COLLECTIONS.get(str(data.get("collection", "hotels")), [])
    entries = []
    for item in items:
        rates = []
        for rate in item.get("rates", []):
            secondary = f'<span>{escape(str(rate.get("usd", "")))}</span>' if rate.get("usd") else ""
            rates.append(
                f"""
                <div class="hotel-rate-row">
                  <div><strong>{escape(str(rate.get('room', '')))}</strong><small>{escape(str(rate.get('occupancy', '')))} · {escape(str(rate.get('basis', '')))}</small></div>
                  <div><strong>{escape(str(rate.get('clp', '')))}</strong>{secondary}</div>
                </div>"""
            )
        email = str(item.get("booking_email", ""))
        phone = str(item.get("booking_phone", ""))
        url = str(item.get("url", ""))
        featured_class = " is-featured" if item.get("featured") else ""
        entries.append(
            f"""
            <article class="hotel-directory-row{featured_class} reveal">
              <div class="hotel-directory-name"><span>{escape(str(item.get('category', 'Hotel')))}</span><h3>{escape(str(item.get('name', '')))}</h3><p>{escape(str(item.get('summary', '')))}</p></div>
              <div class="hotel-directory-rates">{''.join(rates)}<p>{escape(str(item.get('rate_note', '')))}</p></div>
              <div class="hotel-directory-contact">
                <span>{escape(str(item.get('distance', '')))}</span>
                <small>Reservations: {escape(str(item.get('booking_via', '')))}</small>
                {f'<a href="mailto:{escape(email, quote=True)}">{escape(email)}</a>' if email else ''}
                {f'<a href="tel:{escape(re.sub(r"[^+0-9]", "", phone), quote=True)}">{escape(phone)}</a>' if phone else ''}
                {f'<a class="text-link" href="{escape(url, quote=True)}"{external_attrs(url)}>Hotel details</a>' if url else ''}
              </div>
            </article>"""
        )
    section_id = escape(str(section.get("id", "hotels")), quote=True)
    html = f"""
      <section id="{section_id}" class="section hotel-directory-section"><div class="section-shell">
        <div class="travel-directory-heading reveal"><div><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2></div><p>{escape(str(data.get('introduction', '')))}</p></div>
        <div class="hotel-directory-list">{''.join(entries)}</div>
        <p class="travel-source-note reveal">{escape(str(data.get('note', '')))}</p>
      </div></section>"""
    return mark_content_section(html, section)


def render_tour_directory(section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    items = COLLECTIONS.get(str(data.get("collection", "tours")), [])
    rows = []
    for index, item in enumerate(items, start=1):
        rows.append(
            f"""
            <article class="tour-directory-row reveal">
              <span class="tour-directory-number">{index:02d}</span>
              <div><h3>{escape(str(item.get('name', '')))}</h3><p>{escape(str(item.get('includes', '')))}</p></div>
              <div class="tour-directory-meta"><span>{escape(str(item.get('duration', '')))}</span><strong>{escape(str(item.get('clp_rate', '')))}</strong><strong>{escape(str(item.get('usd_rate', '')))}</strong><small>{escape(str(item.get('price_basis', '')))}</small></div>
            </article>"""
        )
    email = str(data.get("email", ""))
    phone = str(data.get("phone", ""))
    url = str(data.get("url", ""))
    section_id = escape(str(section.get("id", "optional-tours")), quote=True)
    html = f"""
      <section id="{section_id}" class="section travel-directory tour-directory"><div class="section-shell">
        <div class="travel-directory-heading reveal"><div><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2></div><p>{escape(str(data.get('introduction', '')))}</p></div>
        <div class="tour-directory-list">{''.join(rows)}</div>
        <div class="tour-operator-contact reveal"><div><span>Third-party operator</span><strong>{escape(str(data.get('operator', '')))}</strong><p>{escape(str(data.get('conditions', '')))}</p></div><div><a href="mailto:{escape(email, quote=True)}">{escape(email)}</a><a href="tel:{escape(re.sub(r'[^+0-9]', '', phone), quote=True)}">{escape(phone)}</a><a class="button button-outline" href="{escape(url, quote=True)}"{external_attrs(url)}>Contact JCA Turismo</a></div></div>
      </div></section>"""
    return mark_content_section(html, section)


def render_stopover_panel(section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    links = []
    for item in data.get("links", []):
        url = str(item.get("url", "#"))
        links.append(
            f'<a href="{escape(url, quote=True)}"{external_attrs(url)}>{travel_icon(str(item.get("icon", "plane")))}<span><strong>{escape(str(item.get("label", "")))}</strong><small>{escape(str(item.get("description", "")))}</small></span></a>'
        )
    email = str(data.get("transfer_email", ""))
    phone = str(data.get("transfer_phone", ""))
    section_id = escape(str(section.get("id", "santiago-stopover")), quote=True)
    html = f"""
      <section id="{section_id}" class="section travel-stopover"><div class="section-shell">
        <div class="travel-stopover-copy reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2>{sanitize_rich_html(str(data.get('body_html', '')))}</div>
        <div class="travel-stopover-links reveal">{''.join(links)}</div>
        <div class="travel-stopover-contact reveal"><span>Santiago transfer contact</span><a href="mailto:{escape(email, quote=True)}">{escape(email)}</a><a href="tel:{escape(re.sub(r'[^+0-9]', '', phone), quote=True)}">{escape(phone)}</a></div>
      </div></section>"""
    return mark_content_section(html, section)


def render_article_list(section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    articles = []
    for article in data.get("articles", []):
        articles.append(
            f'<article class="reveal"><p class="eyebrow">{escape(str(article.get("eyebrow", "")))}</p><h2>{escape(str(article.get("heading", "")))}</h2>{sanitize_rich_html(str(article.get("body_html", "")))}</article>'
        )
    html = f'<section class="section intro-band"><div class="section-shell travel-detail-list">{"".join(articles)}</div></section>'
    return mark_content_section(html, section)


def render_resource_links(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    items = COLLECTIONS.get(str(data.get("collection", "travel_links")), [])
    links = "".join(
        travel_link_card(prefix, str(item.get("icon", "document")), str(item.get("label", "")), str(item.get("description", "")), str(item.get("url", "")))
        for item in items
    )
    html = f"""
      <section class="section data-section"><div class="section-shell"><div class="section-heading compact reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2></div><div class="travel-link-list reveal">{links}</div></div></section>"""
    return mark_content_section(html, section)


def render_sponsors(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    sponsors = COLLECTIONS.get(str(data.get("collection", "sponsors")), [])
    groups = []
    for group_name in data.get("groups", []):
        cards = []
        for item in sponsors:
            if item.get("group") != group_name:
                continue
            href = SITE_URL + "/" if item.get("url") == "/" else str(item.get("url", ""))
            cards.append(
                f'<a class="sponsor reveal" href="{escape(href, quote=True)}"{external_attrs(href)}>{responsive_image(prefix, item["image"], item["name"], loading="lazy", decoding="async", sizes="360px")}<span>{escape(item["name"])}</span></a>'
            )
        group_id = re.sub(r"[^a-z0-9]+", "-", str(group_name).lower()).strip("-")
        groups.append(
            f'<section class="sponsor-group" aria-labelledby="sponsor-group-{group_id}"><div class="sponsor-group-heading reveal"><h2 id="sponsor-group-{group_id}">{escape(str(group_name))}</h2></div><div class="sponsor-grid" role="list">{"".join(cards)}</div></section>'
        )
    html = f'<section class="section sponsors"><div class="section-shell sponsors-layout">{"".join(groups)}</div></section>'
    return mark_content_section(html, section)


def render_communications(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    items = [
        item
        for item in COLLECTIONS.get(str(data.get("collection", "communications")), [])
        if item.get("published") is not False
    ]
    if not items:
        return ""

    def item_body(item: dict[str, object]) -> str:
        rich = sanitize_rich_html(str(item.get("body_html", "")))
        if rich:
            return f'<div class="news-rich-body">{rich}</div>'
        return f'<div class="news-rich-body"><p>{escape(str(item.get("description", "")))}</p></div>'

    def item_image(item: dict[str, object], class_name: str, sizes: str) -> str:
        image = str(item.get("image", "")).strip()
        if not image:
            return ""
        alt = str(item.get("image_alt", "")).strip() or str(item.get("title", ""))
        return f'<div class="{class_name}">{responsive_image(prefix, image, alt, loading="lazy", decoding="async", sizes=sizes)}</div>'

    def event_item(item: dict[str, object]) -> str:
        event = item.get("event", {})
        if not isinstance(event, dict):
            event = {}
        event_id = re.sub(r"[^a-z0-9_-]+", "-", str(item.get("id", "event")).lower()).strip("-")
        title_id = f"{event_id}-title"
        objectives = "".join(
            f'<li><span>{index:02d}</span><p>{escape(str(objective))}</p></li>'
            for index, objective in enumerate(event.get("objectives", []), start=1)
        )
        href = str(item.get("url", ""))
        date_iso = escape(str(event.get("date_iso", "")), quote=True)
        date_label = escape(str(event.get("date_label", item.get("date", ""))))
        event_label = escape(str(event.get("label", "Open consultation")))
        event_time = escape(str(event.get("time", "")))
        event_duration = escape(str(event.get("duration", "")))
        event_format = escape(str(event.get("format", "Virtual")))
        event_platform = escape(str(event.get("platform", "")))
        password = escape(str(event.get("password", "")))
        return f'''
          <article class="news-event-feature reveal" id="{event_id}" aria-labelledby="{title_id}">
            <header class="news-event-intro">
              <div class="news-event-kicker"><span>{escape(str(item.get('category', '')))}</span><span>{event_label}</span></div>
              <h3 id="{title_id}">{escape(str(item.get('title', '')))}</h3>
              <p>{escape(str(event.get('introduction', item.get('description', ''))))}</p>
            </header>
            <div class="news-event-details">
              <div class="news-event-schedule" aria-label="Meeting details">
                <div><span>Date</span><time datetime="{date_iso}">{date_label}</time></div>
                <div><span>Time</span><strong>{event_time}</strong><small>{event_duration}</small></div>
                <div><span>Format</span><strong>{event_format}</strong><small>{event_platform}</small></div>
              </div>
              <section class="news-event-objectives" aria-labelledby="{event_id}-objectives">
                <h4 id="{event_id}-objectives">Meeting objectives</h4>
                <ol>{objectives}</ol>
              </section>
            </div>
            <footer class="news-event-footer">
              <div class="news-event-notes">
                <p>{escape(str(event.get('questions', '')))}</p>
                <p>{escape(str(event.get('agenda_note', '')))}</p>
                <p class="news-event-organizer">{escape(str(event.get('organizer', '')))}</p>
              </div>
              <div class="news-event-access">
                <span>Zoom password</span>
                <div class="news-event-password">
                  <strong>{password}</strong>
                  <button class="news-copy-button" type="button" data-copy-text="{escape(str(event.get('password', '')), quote=True)}" aria-label="Copy Zoom password" title="Copy password">
                    <span class="news-copy-icon" aria-hidden="true"></span>
                    <span data-copy-label aria-live="polite">Copy</span>
                  </button>
                </div>
                <a class="button button-primary" href="{escape(href, quote=True)}"{external_attrs(href)}>{escape(str(item.get('label', 'Join meeting')))}</a>
              </div>
            </footer>
          </article>'''

    lead = next((item for item in items if item.get("featured")), items[0])
    event_items = [item for item in items if item is not lead and item.get("presentation") == "event"]
    cards = []
    for item in items:
        if item is lead or item in event_items:
            continue
        href = str(item.get("url", ""))
        cards.append(
            f'<article class="news-card reveal">{item_image(item, "news-card-media", "(max-width: 780px) 92vw, 420px")}<span class="news-card-type">{escape(item.get("category", ""))}</span><span class="news-card-date">{escape(item.get("date", ""))}</span><h3>{escape(item.get("title", ""))}</h3>{item_body(item)}<a class="news-card-link" href="{escape(href, quote=True)}"{external_attrs(href)}><strong>{escape(item.get("label", "Open"))}</strong></a></article>'
        )
    lead_href = str(lead.get("url", ""))
    events_html = "".join(event_item(item) for item in event_items)
    event_list = f'<div class="section-shell news-event-list">{events_html}</div>' if events_html else ""
    grid_class = "news-grid news-grid-after-events" if events_html else "news-grid"
    html = f"""
      <section class="section intro-band newsroom"><div class="section-shell news-lead-single"><article class="news-lead-card reveal">{item_image(lead, "news-lead-media", "(max-width: 780px) 100vw, 1180px")}<div class="news-kicker"><span>{escape(lead.get('category', ''))}</span><time>{escape(lead.get('date', ''))}</time></div><h2>{escape(lead.get('title', ''))}</h2>{item_body(lead)}<a class="button button-primary" href="{escape(lead_href, quote=True)}"{external_attrs(lead_href)}>{escape(lead.get('label', 'Open'))}</a></article></div></section>
      <section class="section news-updates"><div class="section-shell two-column news-section-heading"><div class="section-heading reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', 'Latest updates')))}</p><h2>{escape(str(data.get('heading', '')))}</h2></div></div>{event_list}<div class="section-shell {grid_class}" role="list">{''.join(cards)}</div></section>"""
    return mark_content_section(html, section)


def render_former_timeline(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    html = f"""
      <section class="section data-section"><div class="section-shell"><div class="section-heading compact reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2></div>{former_meetings_timeline(prefix)}</div></section>"""
    return mark_content_section(html, section)


def render_former_materials(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    html = f"""
      <section class="section intro-band"><div class="section-shell"><div class="section-heading compact reveal"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2></div>{former_meeting_materials(prefix)}</div></section>"""
    return mark_content_section(html, section)


def render_gallery(prefix: str, section: dict[str, object]) -> str:
    data = section.get("data", {})
    assert isinstance(data, dict)
    figures = []
    for index, item in enumerate(data.get("items", []), start=1):
        figures.append(
            f'<figure class="reveal">{responsive_image(prefix, str(item.get("image", "")), str(item.get("alt", "")), loading="lazy", decoding="async", sizes="(max-width: 780px) 92vw, 420px")}<figcaption>{escape(str(item.get("caption", f"Image {index}")))}</figcaption></figure>'
        )
    html = f'<section class="section intro-band"><div class="section-shell"><div class="section-heading compact reveal"><p class="eyebrow">{escape(str(data.get("eyebrow", "Gallery")))}</p><h2>{escape(str(data.get("heading", "")))}</h2></div><div class="cms-gallery">{"".join(figures)}</div></div></section>'
    return mark_content_section(html, section)


def album_cover(album: dict[str, object]) -> dict[str, object]:
    photos = album.get("photos", [])
    return next((photo for photo in photos if photo["id"] == album.get("cover_id")), photos[0]) if photos else {}


def render_gallery_teaser(prefix: str, section: dict[str, object]) -> str:
    data = section["data"]
    albums = COLLECTIONS.get(str(data.get("collection", "conference_photos")), [])
    href = content_page_href(prefix, str(data.get("page_id", "ich2026-gallery")))
    images = []
    for album in albums:
        if album["id"] not in {"group-pictures", "closing-dinner", "andv-workshop"}:
            continue
        cover = album_cover(album)
        if not cover:
            continue
        images.append(f'''<a class="memory-preview" href="{href}#{escape(album['id'])}">
          {responsive_image(prefix, str(cover['image']), f"ICH2026 · {album['title']}", loading='lazy', decoding='async', sizes='(max-width: 600px) 90vw, 400px')}
          <span>{escape(str(album['title']))}</span></a>''')
    count = sum(len(album.get("photos", [])) for album in albums)
    html = f'''<section class="section memory-teaser"><div class="section-shell">
      <div class="memory-teaser-heading"><div class="section-heading"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p>
      <h2>{escape(str(data.get('heading', '')))}</h2>{content_paragraphs(data)}</div>
      <a class="button button-primary" href="{href}">{escape(str(data.get('label', 'View photo gallery')))}</a></div>
      <div class="memory-previews">{''.join(images)}</div><p class="memory-total">{count} photographs · {len(albums)} albums</p>
      </div></section>'''
    return mark_content_section(html, section)


def render_photo_albums(prefix: str, section: dict[str, object]) -> str:
    data = section["data"]
    albums = COLLECTIONS.get(str(data.get("collection", "conference_photos")), [])
    downloads = {item["id"]: item for item in COLLECTIONS.get("photo_downloads", [])}
    index_links = []
    album_sections = []
    for album_index, album in enumerate(albums, start=1):
        photos = album.get("photos", [])
        if not photos:
            continue
        album_id = escape(str(album["id"]), quote=True)
        title = escape(str(album["title"]))
        cover = album_cover(album)
        index_links.append(f'''<a class="album-index-link" href="#{album_id}">
          {responsive_image(prefix, str(cover['image']), f"ICH2026 · {album['title']}", loading='lazy', decoding='async', sizes='(max-width: 600px) 45vw, 280px')}
          <strong>{title}</strong><span>{escape(str(album['date']))} · {len(photos)} photos</span></a>''')
        tiles = []
        for photo_index, photo in enumerate(photos, start=1):
            caption = f"ICH2026 · {album['title']} · Photo {photo_index} of {len(photos)}"
            hidden = " hidden" if photo_index > 12 else ""
            full_src = img(prefix, str(photo["image"]))
            download = downloads.get(photo["id"], {})
            download_url = str(download.get("url", ""))
            download_attrs = ""
            download_button = ""
            if urlparse(download_url).scheme == "https" and urlparse(download_url).netloc:
                dimensions = f"{int(download['width']):,} × {int(download['height']):,} px · " if download.get('width') and download.get('height') else "HD · "
                size = f"{dimensions}{int(download['bytes']) / 1_000_000:.1f} MB"
                download_attrs = f' data-lightbox-download="{escape(download_url, quote=True)}" data-lightbox-download-info="{escape(size, quote=True)}"'
                download_button = f'<a class="photo-download-link" href="{escape(download_url, quote=True)}" target="_blank" rel="noopener noreferrer" aria-label="Download HD photo {photo_index} from {title}" title="Open high-resolution photo on Google Drive"><span class="lightbox-download-icon" aria-hidden="true"></span><span>Download HD</span></a>'
            tiles.append(f'''<div class="photo-item"{hidden}><a class="photo-tile" href="{full_src}" data-lightbox-src="{full_src}"{download_attrs}
              data-lightbox-group="ich2026-{album_id}" data-lightbox-caption="{escape(caption, quote=True)}"
              data-lightbox-alt="{escape(caption, quote=True)}" aria-label="Open {escape(caption, quote=True)}"{hidden}>
              <img src="{img(prefix, str(photo['thumbnail']))}" alt="{escape(caption, quote=True)}"
                width="{int(photo['thumbnail_width'])}" height="{int(photo['thumbnail_height'])}" loading="lazy" decoding="async">
              <span class="photo-tile-number" aria-hidden="true">{photo_index:02d}</span></a>{download_button}</div>''')
        more = f'<button class="button button-outline" type="button" data-album-more aria-controls="photos-{album_id}">Show more photos</button>' if len(photos) > 12 else ""
        album_sections.append(f'''<section class="photo-album" id="{album_id}" data-photo-album aria-labelledby="title-{album_id}">
          <header class="photo-album-heading"><div><p class="eyebrow">{album_index:02d} / {len(albums):02d} · {escape(str(album['date']))}</p><h3 id="title-{album_id}">{title}</h3></div>
          <a href="#albums" class="album-back">All albums ↑</a></header>
          <div class="photo-grid" id="photos-{album_id}">{''.join(tiles)}</div>
          <div class="photo-album-footer"><span data-album-count role="status">{min(12, len(photos))} of {len(photos)} photos</span>{more}</div>
          </section>''')
    total = sum(len(album.get("photos", [])) for album in albums)
    html = f'''<section id="albums" class="section conference-albums"><div class="section-shell">
      <div class="section-heading compact"><p class="eyebrow">{escape(str(data.get('eyebrow', '')))}</p><h2>{escape(str(data.get('heading', '')))}</h2><p>{total} photographs · {len(albums)} albums · Puerto Varas, Chile</p></div>
      <nav class="album-index" aria-label="Photo albums">{''.join(index_links)}</nav>{''.join(album_sections)}
      <noscript><style>.photo-item[hidden]{{display:flex}} .photo-tile[hidden]{{display:block}} [data-album-more], [data-album-count]{{display:none}}</style></noscript>
      </div></section>'''
    return mark_content_section(html, section)


def render_content_section(prefix: str, page: dict[str, object], section: dict[str, object]) -> str:
    section_type = str(section.get("type", ""))
    if section_type == "home_hero":
        return render_home_hero(prefix, section)
    if section_type == "page_hero":
        return render_page_hero(prefix, page, section)
    if section_type == "conference_hero":
        return render_conference_hero(prefix, section)
    if section_type == "split_text":
        return render_split_text(prefix, section)
    if section_type == "heading_text":
        return render_heading_text(section)
    if section_type == "single_image":
        return render_single_image(prefix, section)
    if section_type == "logo_mark":
        return render_logo_mark(prefix, section)
    if section_type == "feature_grid":
        return render_feature_grid(prefix, section)
    if section_type == "opportunity_grid":
        return render_opportunity_grid(prefix, section)
    if section_type == "award_profiles":
        return render_award_profiles(section)
    if section_type == "award_archive":
        return render_award_archive(prefix, section)
    if section_type == "conference_awards":
        return render_conference_awards(prefix, section)
    if section_type in {"award_link", "page_link"}:
        return render_award_link(prefix, section)
    if section_type == "link_tags":
        return render_link_tags(prefix, section)
    if section_type == "people_directory":
        return render_people_directory(prefix, section)
    if section_type == "committees":
        return render_committees(prefix, section)
    if section_type == "contact":
        return render_contact(section)
    if section_type == "cta":
        return render_cta(prefix, section)
    if section_type == "summary":
        return render_summary(section)
    if section_type == "carousel":
        return render_carousel(prefix, section)
    if section_type == "speakers":
        return render_speakers(prefix, section)
    if section_type == "programme_tracks":
        return render_programme_tracks(section)
    if section_type == "programme_arrival":
        return render_programme_arrival(section)
    if section_type == "programme_agenda":
        return render_programme_agenda(section)
    if section_type == "presentation_guidelines":
        return render_presentation_guidelines(section)
    if section_type == "media_split":
        return render_media_split(prefix, section)
    if section_type == "fee_table":
        return render_fee_table(section)
    if section_type == "price_callout":
        return render_price_callout(prefix, section)
    if section_type == "venue_overview":
        return render_venue_overview(prefix, section)
    if section_type == "venue_anchor_nav":
        return render_venue_anchor_nav(section)
    if section_type == "transfer_directory":
        return render_transfer_directory(section)
    if section_type == "hotel_directory":
        return render_hotel_directory(section)
    if section_type == "tour_directory":
        return render_tour_directory(section)
    if section_type == "stopover_panel":
        return render_stopover_panel(section)
    if section_type == "article_list":
        return render_article_list(section)
    if section_type == "resource_links":
        return render_resource_links(prefix, section)
    if section_type == "sponsors":
        return render_sponsors(prefix, section)
    if section_type == "communications":
        return render_communications(prefix, section)
    if section_type == "former_timeline":
        return render_former_timeline(prefix, section)
    if section_type == "former_materials":
        return render_former_materials(prefix, section)
    if section_type == "gallery":
        return render_gallery(prefix, section)
    if section_type == "photo_albums":
        return render_photo_albums(prefix, section)
    if section_type == "gallery_teaser":
        return render_gallery_teaser(prefix, section)
    if section_type == "rich_text":
        return render_rich_text(prefix, section)
    raise ValueError(f"Unsupported section type '{section_type}' in page '{page['id']}'.")


def content_page(prefix: str, page_id: str) -> str:
    page = PAGE_BY_ID[page_id]
    return "".join(
        render_content_section(prefix, page, section)
        for section in page.get("sections", [])
        if section.get("visible", True)
    )


def content_page_builder(page_id: str):
    return lambda prefix: content_page(prefix, page_id)


def output_path_for_page(page: dict[str, object]) -> str:
    route = str(page.get("route", "")).strip("/")
    return f"{route}/index.html" if route else "index.html"


PAGES = [
    (
        output_path_for_page(page),
        page["id"],
        page["title"],
        page["description"],
        content_page_builder(page["id"]),
    )
    for page in CONTENT_PAGES
]


def generate_sitemap() -> None:
    urls = []
    priorities = {"home": "1.0", "about": "0.9", "ich2026": "0.9"}
    for out_path, active, *_ in PAGES:
        page_dir = str(Path(out_path).parent)
        loc = SITE_URL + "/" if page_dir == "." else f"{SITE_URL}/{page_dir}/"
        priority = priorities.get(active, "0.8")
        changefreq = "weekly" if active in ("home", "about", "ich2026") else "monthly"
        urls.append(
            f"  <url>\n    <loc>{loc}</loc>\n    <changefreq>{changefreq}</changefreq>\n    <priority>{priority}</priority>\n  </url>"
        )
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += "\n".join(urls)
    sitemap += "\n</urlset>\n"
    (OUTPUT_ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print("sitemap.xml")


def main() -> None:
    minify_static_assets()
    FILE_VERSION_CACHE.clear()
    for out_path, active, title, description, builder in PAGES:
        prefix = prefix_for(out_path)
        html = minify_html(clean_output(doc(out_path, active, title, description, builder(prefix))))
        target = OUTPUT_ROOT / out_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
        print(out_path)
    generate_sitemap()


if __name__ == "__main__":
    main()
