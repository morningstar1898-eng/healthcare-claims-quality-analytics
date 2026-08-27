"""Generate varied claim lifecycle histories."""

import pandas as pd

def generate_status_history(claims: pd.DataFrame) -> pd.DataFrame:
    records = []
    number = 1
    for row in claims.itertuples(index=False):
        transitions = [("Received", row.received_date), ("Validated", row.received_date + pd.Timedelta(days=1))]
        if row.manual_review_flag:
            transitions.append(("Manual Review", row.received_date + pd.Timedelta(days=2)))
        transitions.append(("Adjudicating", row.received_date + pd.Timedelta(days=3 if row.manual_review_flag else 2)))
        if row.claim_status != "Pending":
            transitions.append(("Paid" if row.claim_status == "Adjusted" else row.claim_status, row.processed_date))
            if row.claim_status == "Adjusted":
                transitions.append(("Adjusted", row.processed_date + pd.Timedelta(days=1)))
        for sequence, (status, timestamp) in enumerate(transitions, 1):
            records.append({"history_id": f"HST{number:010d}", "claim_id": row.claim_id, "status": status, "status_timestamp": timestamp, "sequence_number": sequence})
            number += 1
    return pd.DataFrame.from_records(records)
