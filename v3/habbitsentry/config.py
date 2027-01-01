"""Study settings shown to participants. Edit these before building the app."""

APP_NAME = "HabbitSentry"
ENGINE_VERSION = "3.2.0"

# Shown on the consent screen and the final "send your file" screen.
RESEARCHER_NAME = "Anton Aliaksandrau"
RESEARCHER_CONTACT = "a.aliaksandrau@stud.vilniustech.lt"
INSTITUTION = "Vilnius Gediminas Technical University (VILNIUS TECH)"
STUDY_TITLE = (
    "Automated Cybersecurity Competency Portfolio and Upskilling Plan Building, "
    "Based on Personal Computer Security Scanning Results"
)
CONSENT_VERSION = "1.2"

# Export schema version for the anonymous participant data file.
EXPORT_SCHEMA = "habbitsentry.participant.v3"

# Optional content check: the detectors (names from detectors.py) that the user can choose from, and
# the longest time each may take. The thorough one needs a download (gliner_detector.py).
CONTENT_DETECTOR = "d5c-trained-v1"
THOROUGH_DETECTOR = "gliner-q8w-v1"
CONTENT_TIME_LIMIT_SECONDS = {CONTENT_DETECTOR: 120, THOROUGH_DETECTOR: 600}
