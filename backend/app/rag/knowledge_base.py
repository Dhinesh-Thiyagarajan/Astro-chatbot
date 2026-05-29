"""
Curated astrology knowledge base for the RAG tool.
These notes ground the agent's interpretations in consistent, referenced material.
"""

ASTROLOGY_NOTES = [
    # ── PLANETS ──────────────────────────────────────────────────────────────
    {
        "id": "planet_sun",
        "category": "planet",
        "title": "The Sun",
        "content": (
            "The Sun represents the core self, ego, vitality, and life purpose. "
            "It shows how we shine and what we are here to become. "
            "The Sun's sign describes the fundamental character and the conscious will. "
            "A strong Sun (in Leo, Aries, or its own house) gives confidence and leadership. "
            "The Sun rules Leo and the 5th house. Its themes include creativity, identity, "
            "the father, authority figures, and the heart."
        ),
    },
    {
        "id": "planet_moon",
        "category": "planet",
        "title": "The Moon",
        "content": (
            "The Moon governs emotions, instincts, memory, and the subconscious. "
            "It describes our emotional needs, how we nurture and are nurtured, "
            "and our relationship with the mother. The Moon changes signs every 2.5 days, "
            "making it the fastest-moving personal planet. "
            "The Moon rules Cancer and the 4th house. Its themes include home, family, "
            "habits, the past, and emotional security."
        ),
    },
    {
        "id": "planet_mercury",
        "category": "planet",
        "title": "Mercury",
        "content": (
            "Mercury rules communication, intellect, reasoning, and short-distance travel. "
            "It describes how we think, speak, write, and process information. "
            "Mercury retrograde (3–4 times per year, ~3 weeks each) is associated with "
            "miscommunications, travel delays, and technology glitches — a good time to "
            "review rather than launch. Mercury rules Gemini and Virgo, and the 3rd and 6th houses."
        ),
    },
    {
        "id": "planet_venus",
        "category": "planet",
        "title": "Venus",
        "content": (
            "Venus governs love, beauty, pleasure, values, and relationships. "
            "It describes what we find attractive, how we relate to others romantically, "
            "and our aesthetic sensibilities. Venus also rules money and material comfort. "
            "Venus rules Taurus and Libra, and the 2nd and 7th houses. "
            "Venus retrograde (every 18 months, ~40 days) often brings past relationships "
            "back into focus and is not ideal for new romantic commitments."
        ),
    },
    {
        "id": "planet_mars",
        "category": "planet",
        "title": "Mars",
        "content": (
            "Mars is the planet of action, drive, ambition, and desire. "
            "It describes how we assert ourselves, pursue goals, and handle conflict. "
            "Mars also governs physical energy, sexuality, and courage. "
            "Mars rules Aries and (traditionally) Scorpio, and the 1st and 8th houses. "
            "Mars retrograde (every ~2 years, ~2 months) can slow action and internalize drive."
        ),
    },
    {
        "id": "planet_jupiter",
        "category": "planet",
        "title": "Jupiter",
        "content": (
            "Jupiter is the planet of expansion, abundance, wisdom, and good fortune. "
            "It shows where we grow, where we are lucky, and our philosophical outlook. "
            "Jupiter spends about a year in each sign. "
            "Jupiter rules Sagittarius and (traditionally) Pisces, and the 9th and 12th houses. "
            "Its themes include higher education, travel, spirituality, and optimism."
        ),
    },
    {
        "id": "planet_saturn",
        "category": "planet",
        "title": "Saturn",
        "content": (
            "Saturn is the planet of discipline, responsibility, karma, and limitation. "
            "It shows where we must work hard, face challenges, and build lasting structures. "
            "Saturn spends about 2.5 years in each sign. The Saturn Return (ages 28–30, 58–60) "
            "is a major life milestone. Saturn rules Capricorn and (traditionally) Aquarius, "
            "and the 10th and 11th houses. Its themes include career, authority, time, and mastery."
        ),
    },
    {
        "id": "planet_uranus",
        "category": "planet",
        "title": "Uranus",
        "content": (
            "Uranus is the planet of revolution, innovation, sudden change, and liberation. "
            "It spends about 7 years in each sign, marking generational shifts. "
            "Uranus rules Aquarius and the 11th house. "
            "Its themes include technology, rebellion, originality, and awakening. "
            "Uranus transits often bring unexpected disruptions that ultimately free us."
        ),
    },
    {
        "id": "planet_neptune",
        "category": "planet",
        "title": "Neptune",
        "content": (
            "Neptune governs dreams, spirituality, illusion, compassion, and dissolution. "
            "It spends about 14 years in each sign. Neptune rules Pisces and the 12th house. "
            "Its themes include mysticism, art, addiction, sacrifice, and the collective unconscious. "
            "Neptune transits can bring inspiration and spiritual opening, but also confusion and idealization."
        ),
    },
    {
        "id": "planet_pluto",
        "category": "planet",
        "title": "Pluto",
        "content": (
            "Pluto governs transformation, power, death and rebirth, and the unconscious shadow. "
            "It spends 12–31 years in each sign (its orbit is elliptical). "
            "Pluto rules Scorpio and the 8th house. "
            "Its themes include deep psychological change, power dynamics, sexuality, and regeneration. "
            "Pluto transits are slow but profound, often marking irreversible life transformations."
        ),
    },
    # ── SIGNS ─────────────────────────────────────────────────────────────────
    {
        "id": "sign_aries",
        "category": "sign",
        "title": "Aries (March 21 – April 19)",
        "content": (
            "Aries is the first sign of the zodiac, a cardinal fire sign ruled by Mars. "
            "Aries energy is pioneering, courageous, impulsive, and competitive. "
            "Aries people are natural initiators who thrive on challenge and new beginnings. "
            "Shadow side: impatience, aggression, and difficulty finishing what they start."
        ),
    },
    {
        "id": "sign_taurus",
        "category": "sign",
        "title": "Taurus (April 20 – May 20)",
        "content": (
            "Taurus is a fixed earth sign ruled by Venus. "
            "Taurus energy is patient, sensual, reliable, and pleasure-seeking. "
            "Taurus people value stability, beauty, and material comfort. "
            "Shadow side: stubbornness, possessiveness, and resistance to change."
        ),
    },
    {
        "id": "sign_gemini",
        "category": "sign",
        "title": "Gemini (May 21 – June 20)",
        "content": (
            "Gemini is a mutable air sign ruled by Mercury. "
            "Gemini energy is curious, communicative, adaptable, and witty. "
            "Gemini people are natural connectors who love learning and variety. "
            "Shadow side: inconsistency, superficiality, and anxiety."
        ),
    },
    {
        "id": "sign_cancer",
        "category": "sign",
        "title": "Cancer (June 21 – July 22)",
        "content": (
            "Cancer is a cardinal water sign ruled by the Moon. "
            "Cancer energy is nurturing, intuitive, protective, and emotionally deep. "
            "Cancer people are deeply connected to home, family, and the past. "
            "Shadow side: moodiness, clinginess, and difficulty letting go."
        ),
    },
    {
        "id": "sign_leo",
        "category": "sign",
        "title": "Leo (July 23 – August 22)",
        "content": (
            "Leo is a fixed fire sign ruled by the Sun. "
            "Leo energy is creative, generous, dramatic, and warm-hearted. "
            "Leo people seek recognition and love to inspire others. "
            "Shadow side: pride, need for validation, and domineering tendencies."
        ),
    },
    {
        "id": "sign_virgo",
        "category": "sign",
        "title": "Virgo (August 23 – September 22)",
        "content": (
            "Virgo is a mutable earth sign ruled by Mercury. "
            "Virgo energy is analytical, practical, service-oriented, and detail-focused. "
            "Virgo people excel at problem-solving and improving systems. "
            "Shadow side: perfectionism, criticism, and worry."
        ),
    },
    {
        "id": "sign_libra",
        "category": "sign",
        "title": "Libra (September 23 – October 22)",
        "content": (
            "Libra is a cardinal air sign ruled by Venus. "
            "Libra energy is diplomatic, fair-minded, social, and aesthetically attuned. "
            "Libra people seek balance, harmony, and meaningful partnerships. "
            "Shadow side: indecisiveness, people-pleasing, and avoidance of conflict."
        ),
    },
    {
        "id": "sign_scorpio",
        "category": "sign",
        "title": "Scorpio (October 23 – November 21)",
        "content": (
            "Scorpio is a fixed water sign ruled by Pluto (and traditionally Mars). "
            "Scorpio energy is intense, perceptive, transformative, and magnetic. "
            "Scorpio people are drawn to depth, mystery, and psychological truth. "
            "Shadow side: jealousy, control, and difficulty trusting."
        ),
    },
    {
        "id": "sign_sagittarius",
        "category": "sign",
        "title": "Sagittarius (November 22 – December 21)",
        "content": (
            "Sagittarius is a mutable fire sign ruled by Jupiter. "
            "Sagittarius energy is adventurous, philosophical, optimistic, and freedom-loving. "
            "Sagittarius people seek truth, wisdom, and expansive experiences. "
            "Shadow side: restlessness, bluntness, and overcommitment."
        ),
    },
    {
        "id": "sign_capricorn",
        "category": "sign",
        "title": "Capricorn (December 22 – January 19)",
        "content": (
            "Capricorn is a cardinal earth sign ruled by Saturn. "
            "Capricorn energy is ambitious, disciplined, responsible, and strategic. "
            "Capricorn people are natural builders who play the long game. "
            "Shadow side: workaholism, emotional coldness, and fear of failure."
        ),
    },
    {
        "id": "sign_aquarius",
        "category": "sign",
        "title": "Aquarius (January 20 – February 18)",
        "content": (
            "Aquarius is a fixed air sign ruled by Uranus (and traditionally Saturn). "
            "Aquarius energy is innovative, humanitarian, independent, and visionary. "
            "Aquarius people are ahead of their time and value collective progress. "
            "Shadow side: detachment, contrarianism, and emotional unavailability."
        ),
    },
    {
        "id": "sign_pisces",
        "category": "sign",
        "title": "Pisces (February 19 – March 20)",
        "content": (
            "Pisces is a mutable water sign ruled by Neptune (and traditionally Jupiter). "
            "Pisces energy is compassionate, imaginative, spiritual, and empathic. "
            "Pisces people are deeply intuitive and often artistically gifted. "
            "Shadow side: escapism, boundary issues, and self-sacrifice."
        ),
    },
    # ── HOUSES ────────────────────────────────────────────────────────────────
    {
        "id": "house_1",
        "category": "house",
        "title": "1st House — Self and Identity",
        "content": (
            "The 1st house (Ascendant) represents the self, physical appearance, first impressions, "
            "and how we project ourselves into the world. It is the mask we wear and the lens "
            "through which we experience life. Planets here are highly visible and influential."
        ),
    },
    {
        "id": "house_2",
        "category": "house",
        "title": "2nd House — Values and Resources",
        "content": (
            "The 2nd house governs personal finances, possessions, self-worth, and values. "
            "It shows how we earn and spend money, what we own, and what we value most. "
            "Planets here influence financial patterns and relationship with material security."
        ),
    },
    {
        "id": "house_3",
        "category": "house",
        "title": "3rd House — Communication and Learning",
        "content": (
            "The 3rd house rules communication, siblings, short trips, early education, and the mind. "
            "It describes how we think, speak, and gather information. "
            "Planets here influence writing, speaking, and local connections."
        ),
    },
    {
        "id": "house_4",
        "category": "house",
        "title": "4th House — Home and Roots",
        "content": (
            "The 4th house (IC) governs home, family, roots, ancestry, and the private self. "
            "It describes our emotional foundation and relationship with the mother (or primary caregiver). "
            "Planets here influence domestic life and sense of belonging."
        ),
    },
    {
        "id": "house_5",
        "category": "house",
        "title": "5th House — Creativity and Joy",
        "content": (
            "The 5th house rules creativity, romance, children, play, and self-expression. "
            "It describes how we have fun, create, and experience joy. "
            "Planets here influence artistic talent, love affairs, and relationship with children."
        ),
    },
    {
        "id": "house_6",
        "category": "house",
        "title": "6th House — Health and Service",
        "content": (
            "The 6th house governs daily routines, health, work, and service. "
            "It describes our work habits, relationship with the body, and how we help others. "
            "Planets here influence health patterns and work environment."
        ),
    },
    {
        "id": "house_7",
        "category": "house",
        "title": "7th House — Partnerships",
        "content": (
            "The 7th house (Descendant) rules committed partnerships — romantic and business. "
            "It describes what we seek in a partner and how we relate one-on-one. "
            "Planets here influence marriage, contracts, and open enemies."
        ),
    },
    {
        "id": "house_8",
        "category": "house",
        "title": "8th House — Transformation and Shared Resources",
        "content": (
            "The 8th house governs death, rebirth, shared finances, sexuality, and the occult. "
            "It describes deep psychological transformation and what we share with others. "
            "Planets here influence inheritance, taxes, and profound life changes."
        ),
    },
    {
        "id": "house_9",
        "category": "house",
        "title": "9th House — Philosophy and Expansion",
        "content": (
            "The 9th house rules higher education, long-distance travel, philosophy, and spirituality. "
            "It describes our worldview, beliefs, and quest for meaning. "
            "Planets here influence teaching, publishing, and cross-cultural experiences."
        ),
    },
    {
        "id": "house_10",
        "category": "house",
        "title": "10th House — Career and Public Life",
        "content": (
            "The 10th house (Midheaven) governs career, public reputation, authority, and life goals. "
            "It describes how we are seen by the world and our professional ambitions. "
            "Planets here are highly visible and influential in public life."
        ),
    },
    {
        "id": "house_11",
        "category": "house",
        "title": "11th House — Community and Hopes",
        "content": (
            "The 11th house rules friendships, groups, social causes, and long-term hopes. "
            "It describes our relationship with community and collective ideals. "
            "Planets here influence social networks, humanitarian work, and future visions."
        ),
    },
    {
        "id": "house_12",
        "category": "house",
        "title": "12th House — The Hidden Realm",
        "content": (
            "The 12th house governs the unconscious, hidden matters, solitude, and spiritual retreat. "
            "It describes what is hidden from view — including self-undoing patterns and karmic debts. "
            "Planets here operate subtly and often emerge in dreams, isolation, or spiritual practice."
        ),
    },
    # ── ASPECTS ───────────────────────────────────────────────────────────────
    {
        "id": "aspect_conjunction",
        "category": "aspect",
        "title": "Conjunction (0°)",
        "content": (
            "A conjunction occurs when two planets are within ~8° of each other. "
            "It is the most powerful aspect, blending the energies of both planets intensely. "
            "Whether harmonious or challenging depends on the planets involved."
        ),
    },
    {
        "id": "aspect_sextile",
        "category": "aspect",
        "title": "Sextile (60°)",
        "content": (
            "A sextile is a 60° angle between planets, considered a harmonious aspect. "
            "It represents opportunity, ease, and cooperative energy. "
            "Sextiles require some effort to activate but flow naturally once engaged."
        ),
    },
    {
        "id": "aspect_square",
        "category": "aspect",
        "title": "Square (90°)",
        "content": (
            "A square is a 90° angle, considered a challenging aspect. "
            "It creates tension, friction, and the drive to overcome obstacles. "
            "Squares are powerful motivators — the friction they create often produces growth."
        ),
    },
    {
        "id": "aspect_trine",
        "category": "aspect",
        "title": "Trine (120°)",
        "content": (
            "A trine is a 120° angle, the most harmonious aspect. "
            "It represents natural talent, ease, and flowing energy between planets. "
            "Trines can indicate gifts that come so naturally they may be taken for granted."
        ),
    },
    {
        "id": "aspect_opposition",
        "category": "aspect",
        "title": "Opposition (180°)",
        "content": (
            "An opposition is a 180° angle, representing polarity and tension. "
            "It often manifests as conflict between two areas of life or projection onto others. "
            "The challenge is to integrate both poles rather than choosing one over the other."
        ),
    },
    # ── SPECIAL TOPICS ────────────────────────────────────────────────────────
    {
        "id": "topic_retrograde",
        "category": "special",
        "title": "Retrograde Planets",
        "content": (
            "A planet is retrograde when it appears to move backward from Earth's perspective. "
            "Retrograde planets in the natal chart suggest internalized, reflective energy in that area. "
            "Mercury retrograde (3–4x/year) affects communication and technology. "
            "Venus retrograde (every 18 months) affects relationships and values. "
            "Mars retrograde (every ~2 years) affects drive and action. "
            "Outer planet retrogrades are less personally significant but mark collective review periods."
        ),
    },
    {
        "id": "topic_saturn_return",
        "category": "special",
        "title": "Saturn Return",
        "content": (
            "The Saturn Return occurs when Saturn returns to the exact position it occupied at birth, "
            "approximately every 29.5 years. The first return (ages 28–30) marks the transition to "
            "full adulthood — a time of reckoning with responsibilities, career, and life structure. "
            "The second return (ages 58–60) invites reflection on legacy and wisdom. "
            "Saturn Returns are challenging but ultimately clarifying."
        ),
    },
    {
        "id": "topic_north_node",
        "category": "special",
        "title": "North and South Nodes",
        "content": (
            "The Lunar Nodes are not planets but mathematical points where the Moon's orbit "
            "intersects the ecliptic. The North Node (Rahu) represents the soul's evolutionary direction — "
            "qualities to develop in this lifetime. The South Node (Ketu) represents past-life patterns "
            "and innate gifts that can become crutches. Working toward the North Node brings growth."
        ),
    },
    {
        "id": "topic_career",
        "category": "special",
        "title": "Career in the Birth Chart",
        "content": (
            "Career is primarily shown by the 10th house (Midheaven), its ruling planet, and any "
            "planets in the 10th house. The 6th house shows daily work and service. "
            "The 2nd house shows earning capacity. Saturn's placement indicates where discipline "
            "and mastery are required. Jupiter shows where expansion and opportunity flow. "
            "The Sun's sign and house also describe the career path that aligns with core identity."
        ),
    },
    {
        "id": "topic_relationships",
        "category": "special",
        "title": "Relationships in the Birth Chart",
        "content": (
            "Relationships are shown primarily by the 7th house (Descendant) and its ruling planet. "
            "Venus describes what we find attractive and how we love. Mars shows what we desire. "
            "The Moon shows emotional needs in relationships. "
            "Synastry (comparing two charts) and composite charts are used for relationship analysis. "
            "The 5th house governs romance and dating; the 7th governs committed partnership."
        ),
    },
    {
        "id": "topic_disclaimer",
        "category": "special",
        "title": "Astrology as Guidance",
        "content": (
            "Astrology is a symbolic language for self-reflection and guidance. "
            "It describes tendencies and potentials, not fixed destinies. "
            "Astrological readings are for personal insight and spiritual reflection only. "
            "They are not a substitute for medical, legal, financial, or psychological advice. "
            "Always consult qualified professionals for decisions in those domains."
        ),
    },
]
