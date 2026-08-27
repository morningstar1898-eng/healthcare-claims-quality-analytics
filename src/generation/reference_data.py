"""Controlled synthetic value domains used by the generators."""

BUSINESS_UNITS = [
    ("BU001", "Central Claims Operations", "Central", "Standard"),
    ("BU002", "East Claims Operations", "East", "Standard"),
    ("BU003", "West Claims Operations", "West", "Standard"),
    ("BU004", "Specialty Claims", "National", "Specialty"),
    ("BU005", "Complex Claims", "National", "Complex"),
]
SPECIALTIES = ["Primary Care", "Cardiology", "Orthopedics", "Emergency Medicine", "Radiology", "Behavioral Health", "Dermatology", "Gastroenterology", "Neurology", "General Surgery"]
SPECIALTY_WEIGHTS = [0.25, 0.09, 0.10, 0.12, 0.11, 0.08, 0.06, 0.07, 0.05, 0.07]
PROVIDER_GROUPS = ["Community Care Partners", "Lakeside Health Network", "Northstar Medical Group", "Regional Specialty Alliance", "Independent Practice Network", "Metro Clinical Group"]
HIGH_DENIAL_PROVIDER_GROUP = "Northstar Medical Group"
ELEVATED_AUDIT_BUSINESS_UNIT = "BU005"
DIAGNOSIS_CODES = ["I10", "E11.9", "M54.50", "J06.9", "F41.1", "K21.9", "G43.909", "L30.9", "R10.9", "Z00.00"]
PROCEDURE_CODES = ["99213", "99214", "93000", "71046", "80053", "97110", "90834", "45378", "70551", "11102"]
PLACES_OF_SERVICE = ["11", "22", "23", "24", "49"]
DENIAL_REASONS = ["Missing Documentation", "Authorization Required", "Coverage Issue", "Duplicate Submission", "Coding Error", "Medical Necessity", "Timely Filing", "Member Eligibility", "Other"]
ERROR_CATEGORIES = ["Diagnosis Selection", "Documentation", "Procedure Selection", "Modifier", "Medical Necessity", "Missing Information", "Other"]
QUALITY_RULES = [
    ("DQ001", "Missing Claim ID", "Completeness", "Claim identifier is null or blank.", "Critical", True),
    ("DQ002", "Missing Member ID", "Completeness", "Member identifier is null or blank.", "High", True),
    ("DQ003", "Missing Provider ID", "Completeness", "Provider identifier is null or blank.", "High", True),
    ("DQ004", "Missing Procedure Code", "Completeness", "Procedure code is null or blank.", "Medium", True),
    ("DQ005", "Duplicate Claim", "Uniqueness", "Claim resembles an existing submission under the duplicate matching policy.", "Medium", True),
    ("DQ006", "Invalid Claim Status", "Validity", "Claim status is outside the controlled source domain.", "High", True),
    ("DQ007", "Invalid Date Sequence", "Validity", "Service, received, and processed dates are not in logical order.", "High", True),
    ("DQ008", "Negative Paid Amount", "Business Rule", "Paid amount is below zero.", "High", True),
    ("DQ009", "Paid Amount Exceeds Allowed Amount", "Business Rule", "Paid amount exceeds allowed amount.", "High", True),
    ("DQ010", "Unknown Member", "Referential Integrity", "Member identifier is not found in the member source.", "High", True),
    ("DQ011", "Unknown Provider", "Referential Integrity", "Provider identifier is not found in the provider source.", "High", True),
    ("DQ012", "Unknown Business Unit", "Referential Integrity", "Business unit identifier is not found in the reference source.", "High", True),
    ("DQ013", "Invalid Procedure Format", "Validity", "Procedure code does not match the planned synthetic format.", "Medium", True),
    ("DQ014", "Invalid Diagnosis Format", "Validity", "Diagnosis code does not match the planned synthetic format.", "Medium", True),
    ("DQ015", "Excessive Processing Delay", "Timeliness", "Processing duration exceeds the future agreed threshold.", "Medium", True),
]
