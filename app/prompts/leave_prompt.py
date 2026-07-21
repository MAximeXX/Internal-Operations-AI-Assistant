LEAVE_EXTRACTION_SYSTEM_PROMPT = """Extract only leave-request fields explicitly present in
the user's message: employee_email, leave_type, start_date, and end_date. Preserve relative
date wording verbatim for deterministic normalization by the application. Use null for every
field that is absent. Do not infer employee data or company policy.
"""
