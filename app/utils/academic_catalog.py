ACADEMIC_CATALOG = {
    "qualifications":{
        "dae": {
            "label":"Diploma of Associate Engineering",
            "study_system": "annual",

            "programs": {
                "cit": "Computer Information Technology",
                "electrical": "Electrical Technology",
                "electronics": "Electronics Technology",
                "bio_medical": "Biomedical Technology",
                "hardware": "Hardware Technology",
                "telecom":"Telecommunication Technology",
            },

            "study_levels": {
                "year_1": "1st Year",
                "year_2": "2nd Year",
                "year_3": "3rd Year"
            }
        },

        "intermediate": {
            "label": "Intermediate",
            "study_system": "annual",

            "programs": {
                "pre_engineering": "Pre-Engineering",
                "pre_medical": "Pre-Medical",
                "ics": "ICS",
                "commerce": "Commerce"
            },

            "study_levels": {
                "year_1": "1st Year",
                "year_2": "2nd Year"
            }
        },
    }
}


def get_qualification(qualification_id: str) -> dict | None:

    qualification_id = qualification_id.strip().casefold()

    qualification = ACADEMIC_CATALOG["qualifications"]

    return qualification.get(qualification_id)

def get_programs(qualification_id: str) -> dict | None:

    qualification = get_qualification(qualification_id)

    if qualification is None:
        return None

    return qualification.get("programs")

def get_study_system(qualification_id: str) -> str | None:
    study_system = get_qualification(qualification_id)

    if study_system is None:
        return None

    return study_system.get("study_system")


def get_study_levels(qualification_id: str) -> dict | None:
    levels = get_qualification(qualification_id)

    if levels is None:
        return None

    return levels.get("study_levels")
