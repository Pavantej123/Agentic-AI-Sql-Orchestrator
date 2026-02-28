import os

POLICY_DIR = "data/policies"

policies = {
    "remote_work.md": """
# Remote Work Policy

Employees are eligible for remote work up to 3 days per week.
Approval from direct manager is required.

Remote employees must:
- Maintain secure VPN connection
- Be available during core hours (10 AM – 4 PM)
- Attend mandatory weekly team sync

Failure to comply may result in revocation of remote privileges.
""",

    "travel_policy.md": """
# Travel Policy

Business travel must be pre-approved by department heads.

Reimbursements include:
- Economy class airfare
- Hotel up to $200 per night
- Meals up to $50 per day

International travel requires VP-level approval.
All receipts must be submitted within 7 days.
""",

    "leave_policy.md": """
# Leave Policy

Employees receive:
- 20 paid leave days annually
- 10 sick leave days annually

Unused paid leave can roll over up to 5 days.
Leave requests must be submitted 3 days in advance.
""",

    "security_policy.md": """
# Information Security Policy

All employees must:
- Use multi-factor authentication
- Rotate passwords every 90 days
- Report suspicious emails to IT

Unauthorized data sharing may lead to termination.
""",

    "ethics_policy.md": """
# Code of Ethics

Employees must:
- Avoid conflicts of interest
- Not accept gifts above $100
- Report unethical behavior anonymously

Violations are investigated by HR.
""",
}

os.makedirs(POLICY_DIR, exist_ok=True)

for filename, content in policies.items():
    with open(os.path.join(POLICY_DIR, filename), "w", encoding="utf-8") as f:
        f.write(content.strip())

print("Policies generated successfully!")