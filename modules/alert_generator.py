"""
alert_generator.py
==================
Purpose: Convert raw fraud findings into user-friendly alert messages.

This module takes the output of the fraud_detector and formats it into
structured alert dictionaries that the Streamlit UI can display clearly.
"""


def generate_alerts(findings: list) -> list:
    """
    Generate formatted alert objects from a list of fraud findings.

    Each alert contains:
        - account      : Accounts involved
        - fraud_type   : Human-readable name of the fraud type
        - risk_score   : Numeric risk score
        - reason       : Plain-English explanation
        - severity     : 'HIGH', 'MEDIUM', or 'LOW' based on risk score

    Parameters
    ----------
    findings : list — Raw findings from fraud_detector.analyze_fraud()

    Returns
    -------
    list of formatted alert dicts, ready for display
    """

    # Store all formatted alerts here
    alerts = []

    for finding in findings:

        # Extract the chain of accounts involved in this finding
        chain = finding.get("chain", [])

        # Build a readable account list string (e.g., "A → B → C")
        account_chain_str = " → ".join(str(acc) for acc in chain)

        # Determine severity level based on the risk score
        risk_score = finding.get("risk_score", 0)
        severity   = get_severity_label(risk_score)

        # Build the formatted alert dictionary
        alert = {
            "fraud_type"   : finding.get("fraud_type", "Unknown"),
            "accounts"     : account_chain_str,
            "risk_score"   : risk_score,
            "reason"       : finding.get("reason", "Suspicious pattern detected."),
            "severity"     : severity,
        }

        alerts.append(alert)

    return alerts


def get_severity_label(risk_score: int) -> str:
    """
    Map a numeric risk score to a human-readable severity label.

    Thresholds:
        score >= 50  →  HIGH
        score >= 30  →  MEDIUM
        score <  30  →  LOW

    Parameters
    ----------
    risk_score : int — The numeric risk score

    Returns
    -------
    str — 'HIGH', 'MEDIUM', or 'LOW'
    """

    if risk_score >= 50:
        return "HIGH"
    elif risk_score >= 30:
        return "MEDIUM"
    else:
        return "LOW"
