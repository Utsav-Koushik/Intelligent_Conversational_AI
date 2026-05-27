import getpass

def password_check():
    """Simple password check function."""
    correct_password = "voiceassistant123"  # This can be moved to config or environment variable
    for _ in range(3):
        pwd = getpass.getpass("Enter password: ")
        if pwd == correct_password:
            print("Password verified.")
            return True
        else:
            print("Incorrect password. Try again.")
    print("Failed password verification.")
    return False

def evaluate_biometric_status(face_status: str, fingerprint_status: str, retina_status: str) -> str:
    """
    Evaluate the three biometric statuses and return the final authentication outcome.
    Rules:
    - AUTHENTICATION_SUCCESS if all three are MATCHED
    - AUTHENTICATION_DENIED if any one is FAILED
    """
    face_status = face_status.upper()
    fingerprint_status = fingerprint_status.upper()
    retina_status = retina_status.upper()

    if "FAILED" in (face_status, fingerprint_status, retina_status):
        return "AUTHENTICATION_DENIED"
    elif all(status == "MATCHED" for status in (face_status, fingerprint_status, retina_status)):
        return "AUTHENTICATION_SUCCESS"
    else:
        # If statuses are incomplete or ambiguous, deny by default
        return "AUTHENTICATION_DENIED"

def face_lock_check():
    """Simulated face lock check for CLI/testing."""
    return True

def fingerprint_check():
    """Simulated fingerprint check for CLI/testing."""
    return True

def retina_scan_check():
    """Simulated retina scan check for CLI/testing."""
    return True

def perform_security_checks():
    """Perform all security checks in sequence with strict MFA enforcement."""
    if not password_check():
        return False
    
    # Simulated biometric statuses - in real implementation, these would come from APIs
    face_status = "Face_MATCHED"  # or "Face_FAILED"
    fingerprint_status = "Finger_MATCHED"  # or "Finger_FAILED"
    retina_status = "Retina_MATCHED"  # or "Retina_FAILED"

    # Extract status part after underscore
    face_result = face_status.split("_")[-1]
    fingerprint_result = fingerprint_status.split("_")[-1]
    retina_result = retina_status.split("_")[-1]

    final_outcome = evaluate_biometric_status(face_result, fingerprint_result, retina_result)
    print(f"Final Authentication Outcome: {final_outcome}")
    return final_outcome == "AUTHENTICATION_SUCCESS"

