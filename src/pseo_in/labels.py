"""Code labels used in the analysis.

Degree-level codes follow the LEHD public-use schema for PSEO.
Field titles are the 2-digit series titles of the NCES Classification of
Instructional Programs (CIP 2020).
"""

DEGREE_LEVELS = {
    "01": "Certificate < 1 year",
    "02": "Certificate 1-2 years",
    "03": "Associate",
    "04": "Certificate 2-4 years",
    "05": "Bachelor's",
    "06": "Post-baccalaureate certificate",
    "07": "Master's",
    "08": "Post-master's certificate",
    "17": "Doctoral - research/scholarship",
    "18": "Doctoral - professional practice",
}

# Status flags on PSEO indicators (LEHD standard status flags).
STATUS_OK = "1"          # value published
STATUS_SUPPRESSED = "5"  # suppressed: fewer than 30 graduates (low quality)
STATUS_NOT_AVAILABLE = "-1"  # horizon not observed for this cohort

CIP2_TITLES = {
    "01": "Agriculture and related sciences",
    "03": "Natural resources and conservation",
    "04": "Architecture",
    "05": "Area, ethnic, cultural and gender studies",
    "09": "Communication and journalism",
    "10": "Communications technologies",
    "11": "Computer and information sciences",
    "13": "Education",
    "14": "Engineering",
    "15": "Engineering technologies",
    "16": "Foreign languages and linguistics",
    "19": "Family and consumer sciences",
    "22": "Legal professions and studies",
    "23": "English language and literature",
    "24": "Liberal arts and general studies",
    "25": "Library science",
    "26": "Biological and biomedical sciences",
    "27": "Mathematics and statistics",
    "29": "Military technologies",
    "30": "Multi/interdisciplinary studies",
    "31": "Parks, recreation, fitness, kinesiology",
    "38": "Philosophy and religious studies",
    "39": "Theology and religious vocations",
    "40": "Physical sciences",
    "42": "Psychology",
    "43": "Homeland security, law enforcement, fire",
    "44": "Public administration and social services",
    "45": "Social sciences",
    "47": "Mechanic and repair technologies",
    "49": "Transportation and materials moving",
    "50": "Visual and performing arts",
    "51": "Health professions",
    "52": "Business, management and marketing",
    "54": "History",
}


def cip2_title(code: str) -> str:
    """Return the CIP 2020 series title for a 2-digit code, or 'CIP <code>' if unknown."""
    return CIP2_TITLES.get(code, f"CIP {code}")
