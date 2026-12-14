from app.utils.academic_catalog import get_qualification

def normalize_data(value: str | None) -> str | None:
    if value is None:
        return None

    normalize_value = " ".join(value.split()).casefold()

    return normalize_value or None


def validate_academic_selection(
        qualification_id: str | None,
        program_id: str | None,
        study_level_id: str |None,
        require_study_level: bool = False) -> None:

    if qualification_id is None:
        raise ValueError("Qualification Required!")

    qualification = get_qualification(qualification_id)

    if qualification is None:
        raise ValueError("Unsupported Qualification!")

    if program_id is None:
        raise ValueError("Program is required!")

    programs = qualification.get("programs")
    if not isinstance(programs, dict):
        raise ValueError("Programs are not configured for this qualification!")

    if program_id not in programs:
        raise ValueError("Unsupported Program!")

    study_level = qualification.get("study_levels")
    if not isinstance(study_level, dict):
        raise ValueError("study levels are not configured for this qualification!")

    if require_study_level and study_level_id is None:
        raise ValueError("Please enter appropriate study level")

    if study_level_id is not None:
        if study_level_id not in study_level:
            raise ValueError("Unsupported study level!")

