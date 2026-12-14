"""Facts for huntventuresafaris.com, taken from the 2027–28 hunt sheets and company profile.
Edit facts here; every page is generated from this file."""

SITE = "https://www.huntventuresafaris.com"

COMPANY = {
    "name": "Hunt Venture Safaris",
    "legal": "Hunt Venture Safaris (Pvt) Limited",
    "licence": "Govt. Licence ID-2087",
    "licence_no": "ID-2087",
    "founded": "1996",
    "ranges": "Karakoram · Himalaya · Hindu Kush",
    "phones": ["+92 311 166 7829", "+92 300 989 3205"],
    "whatsapp": "+92 311 166 7829",
    "whatsapp_digits": "923111667829",
    "email": "huntventuresafaris@gmail.com",
    "address_lines": ["Hotel Riveria, River View Road", "Chinar Bagh, Gilgit", "Gilgit-Baltistan, Pakistan – 15100"],
    "street": "Hotel Riveria, River View Road, Chinar Bagh",
    "locality": "Gilgit",
    "region": "Gilgit-Baltistan",
    "postcode": "15100",
    "reply": "We usually reply within 10–15 minutes.",
    "deposit": "A 50% deposit confirms your hunt; the balance is due 20 days before the hunt starts.",
    "season": "2027–28",
    "social": ["https://www.instagram.com/hvs.pak/"],
}

# The people behind the company. Add "photo": "<image name>" once a portrait is in assets/img (see IMAGES).
TEAM = [
    {
        "name": "Naeem Ud Din",
        "initials": "NU",
        "photo": "team-naeem",
        "photo_pos": "64% 30%",
        "photo_alt": "Naeem Ud Din with a blue sheep in the mountains of Gilgit-Baltistan",
        "role": "Managing Director · Professional Hunter",
        "bio": [
            "Naeem has guided trophy hunts in Gilgit-Baltistan for more than twenty years and is among the most experienced professional hunters in the region. 99% of the hunts he has led have ended with a trophy.",
            "He has hosted accomplished hunters from the United States, Canada and Europe, and he is known among them for his professionalism, from the first message to the last day on the mountain.",
        ],
    },
    {
        "name": "Furrukh Ejaz",
        "initials": "FE",
        "photo": "team-furrukh",
        "photo_pos": "44% 45%",
        "photo_alt": "Furrukh Ejaz in the cockpit during his years as a Pakistan Army Aviation pilot",
        "role": "Director",
        "bio": [
            "Furrukh is a former Pakistan Army Aviation gunship pilot, and few people know the terrain of Gilgit-Baltistan as well as he does: its valleys, ridges and passes, from the air and on foot.",
            "A keen hunter himself, he has hunted all over Pakistan, from Tharparkar in Sindh to Balochistan, Khyber Pakhtunkhwa and Gilgit-Baltistan.",
            "His love of the mountains goes far beyond his work. An experienced trekker, he has walked to K2 Base Camp and to the other great base camps of the region, and he brings that same knowledge of the high country to every hunt we plan.",
        ],
    },
    {
        "name": "Muhammad Sheryar",
        "initials": "MS",
        "photo": "team-sheryar",
        "photo_pos": "50% 40%",
        "photo_alt": "Muhammad Sheryar in a mountain valley in northern Pakistan",
        "role": "Director of Operations · Boots on the ground",
        "bio": [
            "Sheryar is Naeem's son and carries the family's work into its next generation. He has hunted in the mountains of Gilgit-Baltistan for six years.",
            "As Director of Operations he is our boots on the ground, looking after each hunt in the field alongside the guides, camp staff and the community's game watchers.",
            "A graduate software engineer, Sheryar has trekked to almost every base camp in the region, from K2 and Rakaposhi to Fairy Meadows. He loves discovering and exploring new places.",
        ],
    },
    {
        "name": "Ali Ahsan",
        "initials": "AA",
        "photo": "team-ali",
        "photo_pos": "52% 35%",
        "photo_alt": "Ali Ahsan in a snow-covered mountain valley in northern Pakistan",
        "role": "Digital Marketing & Social Media",
        "bio": [
            "Ali brings our work in the mountains to hunters around the world. He holds a bachelor's degree in Information Technology and manages all of Hunt Venture Safaris' social media and digital marketing.",
            "He shares photographs, stories and news from every season, so that hunters, booking agents and friends of the company can follow life in the field long before they book a hunt of their own.",
        ],
    },
]

INCLUDED = [
    "Trophy hunting permit for one {permit}",
    "Provincial shooting licence fee",
    "Firearm import and export documentation",
    "Pakistan visa assistance and {airport}airport transfers",
    "Accommodation in {base} and at hunting camps",
    "Full board meals, tea and coffee",
    "Mineral and treated drinking water",
    "{flights}",
    "4x4 transport, including if flights are cancelled",
    "{guide}",
    "Government liaison for permits and documents",
    "Baggage up to 50 kg or two duffle bags",
    "Tents, cutlery, safety and camping equipment",
    "Shikar guide, cook and support staff",
    "Airport tax, road tolls, entry and parking fees",
    "First aid kit",
    "Trophy permit formalities and fees",
    "Trophy skinning, salting and packing",
]

NOT_INCLUDED = [
    "Personal insurance and medication",
    "Ground or helicopter rescue",
    "Personal clothing and equipment",
    "Excess baggage, shipment and customs clearance",
    "Personal expenses: calls, laundry, drinks, room service, à la carte meals",
    "Trophy export from Pakistan",
    "Gratuities for guides, cooks and staff",
    "Any service not listed as included",
]

# Prices in US dollars, one hunter, trophy permit and licence fee included (regular rates as listed on BookYourHunt).
# None means "on request". Shown as "From US$…" on cards, hunt pages and rate tables.
PRICE_FROM = {
    "astore-markhor": None,
    "himalayan-ibex": 26800,
    "blue-sheep": 57400,
    "blanford-urial-sindh-ibex": 54000,
    "punjab-urial": None,
}
COMPANION_PRICE = 5000
# Single-species prices shown alongside the combination hunt
SINGLE_PRICES = {"blanford-urial-sindh-ibex": [("sindh", 42000), ("blanford", 49000)]}

# Markhor auction alert sign-ups go to a Google Form (huntventuresafaris@gmail.com) linked to a Google Sheet.
AUCTION_FORM = {
    "action": "https://docs.google.com/forms/d/e/1FAIpQLScDaHyPLknMD4MFxT58IvIUWY05BuIN7FutGYD9_JOcNeVccg/formResponse",
    "email": "entry.1505657659", "name": "entry.1590450208", "country": "entry.1485116342", "page": "entry.2030925319",
}

# Gilgit-Baltistan Astore markhor permit auctions (sources in content/guides/astore-markhor-hunting-cost.md)
MARKHOR_AUCTIONS = [  # season, permits, base, winning bids (US$)
    ("2026–27", "3", 200000, [356000, 301000, 294000]),
    ("2025–26", "4", 200000, [370000, 286000, 270000, 240000]),
    ("2024–25", "4", 150000, [161000]),
]  # non-hunting companion, all hunts with a rate table

PERMIT_NOTE = ("Rates are based on trophy permit fees for the 2027–28 season. Permits are allocated to Pakistani "
               "outfitters through an open government auction. We absorb minor increases; a substantial rise in "
               "permit fees will be communicated and invoiced separately.")

GILGIT_EXTRAS = {"airport": "", "base": "Gilgit", "flights": "Return flights Islamabad – Gilgit",
                 "guide": "Licensed mountain guide and professional hunter"}

HUNTS = [
    {
        "slug": "astore-markhor", "es_slug": "markhor-de-astore",
        "name": "Astore Markhor", "short": "Markhor",
        "sci": "Capra falconeri falconeri",
        "region": "Gilgit-Baltistan", "group": "north",
        "area": "Nagar, Skardu, Astore, Gilgit, Bunji, Kargah",
        "legal": "15 October – 30 April",
        "best": "Mid November – mid February",
        "best_months": [11, 12, 1, 2],
        "alt": (2500, 4700), "alt_text": "2,500 – 4,700 m",
        "duration": "20 days", "duration_note": "15 hunting days",
        "days": 20,
        "route": "Islamabad to Islamabad",
        "permit": "Astore Markhor",
        "extras": GILGIT_EXTRAS,
        "img": "markhor-snow", "img_alt": "A hunter with a mature Astore markhor in the snow, Gilgit-Baltistan",
        "gallery": [
                    ("gallery-06", "Naeem Ud Din with a Spanish hunter and his Astore markhor, Skardu"),
                    ("gallery-01", "Naeem Ud Din with an Austrian hunter and his Astore markhor at Rehman Nala (formerly Shaitan Nala), Bunji"),
                    ("gallery-03", "Naeem Ud Din with a client's markhor horns after skinning and cleaning"),
                    ("gallery-04", "Naeem Ud Din with a client's markhor horns after a hunt in Bunji"),
                    ("gallery-02", "Naeem Ud Din with an Astore markhor taken by an American hunter in Nagar"),
                    ("gallery-05", "A successful Astore markhor hunt")],
        "summary": "Pakistan's national animal, hunted on the steep cliffs and forested slopes of Gilgit-Baltistan. Our longest hunt: 15 full hunting days.",
        "card": "Known for its majestic spiral horns, hunted in the rugged terrain of Gilgit-Baltistan.",
        "terrain": "Astore markhor live on steep cliffs, rocky slopes and forest edges between 2,500 and 4,700 m. Expect long climbs and stalks at altitude on most days; the 15 hunting days give time for weather and for finding the right animal.",
        "itinerary": [
            ("Day 1", "Arrive in Islamabad", False),
            ("Day 2", "Fly to Gilgit; complete trophy permit formalities", False),
            ("Day 3", "Travel to the community-controlled hunting area", False),
            ("Days 4–18", "Fifteen full days for the hunting expedition", True),
            ("Day 19", "Return to Gilgit", False),
            ("Day 20", "Fly to Islamabad and depart", False),
        ],
        "faq": [
            ("When is the best time to hunt Astore markhor?", "The legal hunting period is 15 October to 30 April. We recommend mid November to mid February."),
            ("How long is the markhor hunt?", "20 days from Islamabad to Islamabad, with 15 full hunting days in the community-controlled hunting area."),
            ("Is the markhor permit included?", "Yes. The trophy hunting permit for one Astore markhor and the provincial shooting licence fee are included. Permits are allocated to Pakistani outfitters through an open government auction."),
            ("Is trophy export included?", "Trophy skinning, salting and packing and the trophy permit formalities are included. Trophy export from Pakistan, shipment and customs clearance are arranged separately."),
        ],
        "related": ["himalayan-ibex", "blue-sheep"],
    },
    {
        "slug": "himalayan-ibex", "es_slug": "ibice-del-himalaya",
        "name": "Himalayan Ibex", "short": "Ibex",
        "sci": "Capra ibex sibirica",
        "region": "Gilgit-Baltistan", "group": "north",
        "area": "District Hunza (Upper Hunza)",
        "legal": "1 November – 26 April",
        "best": "Mid November – mid February",
        "best_months": [11, 12, 1, 2],
        "alt": (2500, 4700), "alt_text": "2,500 – 4,700 m",
        "duration": "10 – 12 days", "duration_note": "5 hunting days in the plan",
        "days": 10,
        "route": "Islamabad to Islamabad",
        "permit": "Himalayan Ibex",
        "extras": GILGIT_EXTRAS,
        "img": "ibex-hunza", "img_alt": "A hunter with a Himalayan ibex below snow-covered peaks in Upper Hunza",
        "home_img": "ibex-handshake",  # home page card only
        "home_img_alt": "A hunter shakes hands with his guide over a Himalayan ibex in the snow-covered mountains of Gilgit-Baltistan",
        "gallery": [("gallery-12", "Naeem Ud Din with a hunter and a mature Himalayan ibex"),
                    ("gallery-10", "A handshake over a Himalayan ibex"),
                    ("gallery-13", "Himalayan ibex beneath the peaks of Gilgit-Baltistan"),
                    ("gallery-09", "Himalayan ibex in a snow-covered valley"),
                    ("gallery-11", "Himalayan ibex, Hunza"),
                    ("gallery-14", "Himalayan ibex after a snowfall")],
        "summary": "Long, ridged horns and steep high country in Upper Hunza. A focused hunt of 10 to 12 days from Islamabad.",
        "card": "Our guides take you deep into the mountains for this goat, known for its horns and its agility on steep slopes.",
        "terrain": "Himalayan ibex hold on steep rock and scree between 2,500 and 4,700 m in Upper Hunza. Hunting is mostly glassing from high ground followed by stalks across rock and snow.",
        "itinerary": [
            ("Day 1", "Arrive in Islamabad", False),
            ("Day 2", "Fly to Gilgit; complete trophy permit formalities", False),
            ("Day 3", "Travel to the community-controlled hunting area", False),
            ("Days 4–8", "Five days of hunting; evening of day 8 return to Gilgit", True),
            ("Day 9", "Fly back to Islamabad", False),
            ("Day 10", "Departure from Islamabad", False),
        ],
        "faq": [
            ("When is the best time to hunt Himalayan ibex?", "The legal hunting period is 1 November to 26 April. We recommend mid November to mid February."),
            ("Where does the ibex hunt take place?", "In District Hunza (Upper Hunza), Gilgit-Baltistan, in a community-controlled hunting area."),
            ("How many hunting days are there?", "The 10-day plan includes five days of hunting. The hunt can run 10 to 12 days; extra hunting days can be added on request."),
            ("Can I combine ibex with another species?", "Yes. Hunters often combine Himalayan ibex with markhor or blue sheep. Tell us what you have in mind and we will plan the dates."),
        ],
        "related": ["astore-markhor", "blue-sheep"],
    },
    {
        "slug": "blue-sheep", "es_slug": "carnero-azul",
        "name": "Blue Sheep", "short": "Blue sheep",
        "sci": "Pseudois nayaur",
        "region": "Gilgit-Baltistan", "group": "north",
        "area": "Shimshal Valley, District Hunza",
        "legal": "1 November – 30 April",
        "best": "November, March and April",
        "best_months": [11, 3, 4],
        "alt": (3200, 4500), "alt_text": "3,200 – 4,500 m",
        "duration": "15 – 16 days", "duration_note": "7 hunting days and a two-day trek each way",
        "days": 15,
        "route": "Islamabad to Islamabad",
        "permit": "Blue Sheep",
        "extras": GILGIT_EXTRAS,
        "img": "bluesheep-peak", "img_alt": "A blue sheep trophy facing a snow-covered peak in the Shimshal Valley",
        "home_img": "bluesheep-naeem",  # home page card only
        "home_img_alt": "Naeem Ud Din, our professional hunter, with a mature blue sheep in the mountains of Gilgit-Baltistan",
        "gallery": [("gallery-16", "Naeem Ud Din with a blue sheep"),
                    ("gallery-17", "Blue sheep, Shimshal, with the hunting team"),
                    ("hunters-climbing", "Hunters and a guide climbing a steep rock face")],
        "summary": "The highest and most remote of our hunts: a two-day trek into the Shimshal Valley, then seven full days at 3,200–4,500 m.",
        "card": "Found in the high-altitude regions of northern Pakistan, offering an exhilarating hunt in breathtaking landscapes.",
        "terrain": "Blue sheep live on open high slopes between 3,200 and 4,500 m. Reaching them takes a two-day trek in from the road head, so good fitness and time to acclimatise matter more on this hunt than on any other we run.",
        "itinerary": [
            ("Day 1", "Arrive in Islamabad", False),
            ("Day 2", "Fly to Gilgit; complete trophy permit formalities", False),
            ("Day 3", "Travel to the community-controlled hunting area", False),
            ("Days 4–5", "Trek to reach the blue sheep habitat", False),
            ("Days 6–12", "Seven full days for the hunting expedition", True),
            ("Days 13–14", "Begin the return trek and drive back to Gilgit", False),
            ("Day 15", "Fly from Gilgit back to Islamabad", False),
        ],
        "faq": [
            ("When is the best time to hunt blue sheep?", "The legal hunting period is 1 November to 30 April. We recommend November, March and April."),
            ("How fit do I need to be?", "Fit enough to trek for two days at altitude and hunt between 3,200 and 4,500 m. Tell us about your fitness and previous mountain hunts and we will advise honestly."),
            ("Where is the Shimshal Valley?", "In District Hunza, Gilgit-Baltistan, close to the border with China. We reach the hunting area by road and then on foot."),
        ],
        "related": ["himalayan-ibex", "astore-markhor"],
    },
    {
        "slug": "blanford-urial-sindh-ibex", "es_slug": "urial-de-blanford-e-ibice-de-sind",
        "name": "Blanford Urial & Sindh Ibex", "short": "Urial & Sindh ibex",
        "sci": None,
        "region": "Sindh – Balochistan", "group": "south",
        "area": "Dureji, Sindh – Balochistan",
        "legal": "1 November – 30 April",
        "best": "December and January",
        "best_months": [12, 1],
        "alt": None, "alt_text": "500 – 3,000 ft (flat terrain)",
        "duration": "9 days", "duration_note": "5 hunting days: 3 for urial, 2 for ibex",
        "days": 9,
        "route": "Karachi to Karachi",
        "permit": "Blanford urial and one Sindh ibex",
        "permit_plural": True,
        "extras": {"airport": "Karachi ", "base": "Karachi", "flights": "Domestic return flight",
                   "guide": "Licensed guide and professional hunter"},
        "img": "sindh-ibex", "img_alt": "A Sindh ibex on a desert ridge in Dureji",
        "gallery": [("sindh-ibex-hunter", "A hunter with a Sindh ibex in the Dureji hills")],
        "summary": "Two species in one southern trip: three days for Blanford urial and two for Sindh ibex in the hills of Dureji.",
        "card": "A combination hunt in the dry hills of Dureji, Karachi to Karachi in nine days.",
        "terrain": "Dureji lies between 500 and 3,000 ft, in dry, broken hills on the border of Sindh and Balochistan. The terrain is far easier than our mountain hunts, which makes this a good first hunt in Pakistan or a pairing with a northern species.",
        "itinerary": [
            ("Day 1", "Arrive in Karachi; transfer to the hotel", False),
            ("Day 2", "Depart for the hunting area", False),
            ("Days 3–5", "Three full days for Blanford urial hunting", True),
            ("Days 6–7", "Two full days for Sindh ibex hunting", True),
            ("Day 8", "Return journey to Karachi", False),
            ("Day 9", "Departure flight home", False),
        ],
        "faq": [
            ("When is the best time for the Dureji combination hunt?", "The legal hunting period is 1 November to 30 April. We recommend December and January."),
            ("Where does the hunt start?", "In Karachi. The hunt runs nine days, Karachi to Karachi, with accommodation in Karachi and at the hunting camp."),
            ("Are both permits included?", "Yes. Trophy hunting permits for Blanford urial and Sindh ibex are included, with the provincial shooting licence fee."),
        ],
        "related": ["punjab-urial", "astore-markhor"],
    },
    {
        "slug": "punjab-urial", "es_slug": "urial-del-punjab",
        "name": "Punjab Urial", "short": "Punjab urial",
        "sci": None,
        "region": "Punjab", "group": "south",
        "area": "Kala Bagh, Jhelum, Padri",
        "legal": None,
        "best": "December – March",
        "best_months": [12, 1, 2, 3],
        "alt": None, "alt_text": None,
        "duration": "Up to 5 hunting days", "duration_note": None,
        "days": None,
        "route": None,
        "permit": "Punjab Urial",
        "extras": None,
        "img": "urial-outcrop", "img_alt": "A wild urial on a rocky outcrop",
        "gallery": [],
        "summary": "A short hunt in the Salt Range country of Punjab: up to five hunting days, best from December to March.",
        "card": "A short southern hunt in Kala Bagh, Jhelum and Padri, best from December to March.",
        "terrain": None,
        "itinerary": [],
        "faq": [
            ("When is the best time to hunt Punjab urial?", "We recommend December to March."),
            ("Where do you hunt Punjab urial?", "In the Kala Bagh, Jhelum and Padri areas of Punjab."),
            ("Can you send a full itinerary?", "Yes. Ask us and we will send the itinerary, dates and 2027–28 rate for the Punjab urial hunt."),
        ],
        "related": ["blanford-urial-sindh-ibex", "himalayan-ibex"],
    },
]

HUNT_BY_SLUG = {h["slug"]: h for h in HUNTS}

GUIDES = ["permits-and-cites", "trophy-export", "firearms", "travel-and-logistics", "hunting-seasons", "astore-markhor-hunting-cost"]
# Display order: best and cleanest photos first.
GALLERY = [
    ('gallery-09', 'ibex', 'Himalayan ibex in a snow-covered valley', 'Íbice del Himalaya en un valle nevado'),
    ('gallery-16', 'bluesheep', 'Naeem Ud Din with a blue sheep', 'Naeem Ud Din con un carnero azul'),
    ('gallery-10', 'ibex', 'A handshake over a Himalayan ibex', 'Un apretón de manos junto a un íbice del Himalaya'),
    ('gallery-12', 'ibex', 'Naeem Ud Din with a hunter and a mature Himalayan ibex', 'Naeem Ud Din con un cazador y un íbice del Himalaya adulto'),
    ('gallery-13', 'ibex', 'Himalayan ibex beneath the peaks of Gilgit-Baltistan', 'Íbice del Himalaya bajo las cumbres de Gilgit-Baltistán'),
    ('gallery-11', 'ibex', 'Himalayan ibex, Hunza', 'Íbice del Himalaya, Hunza'),
    ('gallery-06', 'markhor', 'Naeem Ud Din with a Spanish hunter and his Astore markhor, Skardu', 'Naeem Ud Din con un cazador español y su markhor de Astore, Skardu'),
    ('gallery-17', 'bluesheep', 'Blue sheep, Shimshal, with the hunting team', 'Carnero azul, Shimshal, con el equipo de caza'),
    ('gallery-18', 'field', 'Garlands for a successful hunt', 'Guirnaldas para celebrar una cacería con éxito'),
    ('gallery-08', 'field', 'Spotting markhor from the valley floor', 'Avistando markhor desde el fondo del valle'),
    ('gallery-20', 'field', 'Naeem Ud Din in the mountains', 'Naeem Ud Din en las montañas'),
    ('gallery-19', 'field', 'Setting up camp on a hunt in Astore', 'Montando el campamento en una cacería en Astore'),
    ('gallery-03', 'markhor', "Naeem Ud Din with a client's markhor horns after skinning and cleaning", 'Naeem Ud Din con los cuernos de markhor de un cliente tras el desollado y la limpieza'),
    ('gallery-04', 'markhor', "Naeem Ud Din with a client's markhor horns after a hunt in Bunji", 'Naeem Ud Din con los cuernos de markhor de un cliente tras una cacería en Bunji'),
    ('gallery-01', 'markhor', 'Naeem Ud Din with an Austrian hunter and his Astore markhor at Rehman Nala (formerly Shaitan Nala), Bunji', 'Naeem Ud Din con un cazador austriaco y su markhor de Astore en Rehman Nala (antes Shaitan Nala), Bunji'),
    ('gallery-14', 'ibex', 'Himalayan ibex after a snowfall', 'Íbice del Himalaya tras una nevada'),
    ('gallery-15', 'ibex', 'Himalayan ibex high above the valley', 'Íbice del Himalaya en lo alto del valle'),
    ('gallery-07', 'markhor', 'Kashmir markhor, Chitral, from our early years', 'Markhor de Cachemira, Chitral, de nuestros primeros años'),
    ('gallery-02', 'markhor', 'Naeem Ud Din with an Astore markhor taken by an American hunter in Nagar', 'Naeem Ud Din con un markhor de Astore cazado por un cazador estadounidense en Nagar'),
    ('gallery-05', 'markhor', 'A successful Astore markhor hunt', 'Una cacería de markhor de Astore con éxito'),
]
