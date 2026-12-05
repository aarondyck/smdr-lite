"""Column names for an SMDR record, in the order IP Office sends them.

The names and positions follow the SMDR field reference kept in the SMDR
Sleuth project (docs/smdr-field-versions.json). Records from older systems
can have fewer fields; the CSV still uses this full header.
"""

FIELD_NAMES = (
    "Call Start Time",
    "Connected Time",
    "Ring Time",
    "Caller",
    "Direction",
    "Called Number",
    "Dialed Number",
    "Account Code",
    "Is Internal",
    "Call ID",
    "Continuation",
    "Party1 Device",
    "Party1 Name",
    "Party2 Device",
    "Party2 Name",
    "Hold Time",
    "Park Time",
    "Authorization Valid",
    "Authorization Code",
    "User Charged",
    "Call Charge",
    "Currency",
    "Amount at Last User Change",
    "Call Units",
    "Units at Last User Change",
    "Cost per Unit",
    "Mark Up",
    "External Targeting Cause",
    "External Targeter ID",
    "External Targeted Number",
    "Calling Party Server IP Address",
    "Unique Call ID for the Caller Extension",
    "Called Party Server IP Address",
    "Unique Call ID for the Called Extension",
    "SMDR Record Time",
    "Caller Consent Directive",
    "Calling Number Verification",
)
