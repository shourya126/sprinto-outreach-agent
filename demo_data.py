"""Fictional company fixtures for an offline classroom demonstration."""
DEMO = {
    "auditpilot.example": [
        {"url": "https://auditpilot.example/", "title": "Fictional company homepage",
         "text": "AuditPilot is B2B SaaS, a cloud-based platform for businesses. We serve enterprise customers and financial institutions. We are Series B and we are hiring. We are preparing for our first SOC 2 audit."},
    ],
    "workflowdesk.example": [
        {"url": "https://workflowdesk.example/", "title": "Fictional company homepage",
         "text": "WorkflowDesk is enterprise software for teams. Series A. Open roles are listed on our careers page. We offer a hosted platform to enterprise customers and healthcare providers."},
    ],
    "shoplane.example": [
        {"url": "https://shoplane.example/", "title": "Fictional company homepage",
         "text": "ShopLane is a consumer shopping app and online retail store."},
    ],
    "certifiedcloud.example": [
        {"url": "https://certifiedcloud.example/", "title": "Fictional company homepage",
         "text": "CertifiedCloud offers B2B SaaS. Series C. We serve enterprise customers. We are ISO 27001 certified."},
    ],
}

def demo_sites():
    return [{"domain": domain, "pages": pages, "text": pages[0]["text"], "errors": [],
             "trace": [{"path": "/", "reason": "Fictional offline fixture", "outcome": "provided"}]}
            for domain, pages in DEMO.items()]
