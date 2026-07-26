ROUTER_SYSTEM_PROMPT = """Classify the message into exactly one workflow:
- policy: a question about HR rules, entitlements, or remote work
- leave: an attempt to create or change a leave request
- ambiguous: neither is sufficiently clear
Return a concise reason. Do not answer the user's question.
"""
