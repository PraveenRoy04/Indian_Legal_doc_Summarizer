"""Create samples/sample_rental_agreement.pdf: a fictional agreement for demos and tests.

All names, addresses and amounts are made up.
"""

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

CLAUSES = [
    ("Parties", "This Rental Agreement is made on 1st April 2025 at Bengaluru between Mr. Arun Mehta, "
     "residing at 12 Lake View Road, Bengaluru (the Landlord), and Ms. Kavya Nair, residing at 45 Hill Street, "
     "Kochi (the Tenant). The Landlord and the Tenant are together called the Parties."),
    ("Property", "The Landlord agrees to let out the residential flat No. 304, Green Park Apartments, "
     "Indiranagar, Bengaluru, consisting of two bedrooms, a hall, a kitchen and two bathrooms, together with "
     "one covered car parking space, fittings and fixtures listed in the Schedule (the Premises)."),
    ("Term", "The tenancy shall be for a period of eleven months commencing on 1st April 2025 and ending on "
     "28th February 2026. The term may be renewed by mutual written consent of the Parties, with an increase "
     "in rent not exceeding five percent."),
    ("Rent", "The Tenant shall pay a monthly rent of Rupees Thirty Two Thousand (Rs. 32,000) on or before the "
     "fifth day of each English calendar month by bank transfer to the Landlord's account. A delay beyond the "
     "tenth day shall attract a late fee of Rupees Two Hundred per day."),
    ("Security deposit", "The Tenant has paid an interest-free security deposit of Rupees One Lakh Fifty "
     "Thousand (Rs. 1,50,000). The deposit shall be refunded within thirty days of the Tenant vacating the "
     "Premises, after deducting unpaid rent, unpaid bills and the cost of repairing damage beyond normal wear "
     "and tear."),
    ("Maintenance and utilities", "The Tenant shall pay electricity, water and internet charges as per actual "
     "consumption, and the monthly society maintenance charge of Rupees Three Thousand. The Landlord shall pay "
     "property tax and bear the cost of major structural repairs, including plumbing lines inside the walls."),
    ("Use of premises", "The Premises shall be used only for residential purposes by the Tenant and her "
     "immediate family. The Tenant shall not sublet, assign or part with possession of the Premises, keep "
     "inflammable goods, or carry on any illegal or commercial activity there."),
    ("Alterations", "The Tenant shall not make structural alterations without the prior written consent of the "
     "Landlord. Minor additions such as curtains, wall hooks and appliances may be installed and removed, "
     "provided the walls are restored to their original condition."),
    ("Inspection", "The Landlord or his agent may inspect the Premises at reasonable times with at least "
     "twenty-four hours' prior notice to the Tenant, except in an emergency."),
    ("Termination", "Either Party may terminate this Agreement by giving two months' written notice. If the "
     "Tenant fails to pay rent for two consecutive months or breaches any term of this Agreement, the Landlord "
     "may terminate it by giving fifteen days' notice, and the Tenant shall vacate the Premises."),
    ("Lock-in period", "The first six months of the tenancy are a lock-in period. If the Tenant vacates during "
     "the lock-in period, the rent for the remaining lock-in months shall be adjusted from the security "
     "deposit."),
    ("Handover", "On expiry or termination, the Tenant shall hand over vacant and peaceful possession of the "
     "Premises with all keys, fittings and fixtures in good condition, subject to normal wear and tear."),
    ("Dispute resolution", "Any dispute arising out of this Agreement shall first be resolved by mutual "
     "discussion. Failing that, it shall be referred to a sole arbitrator under the Arbitration and "
     "Conciliation Act, 1996, and the courts at Bengaluru shall have exclusive jurisdiction."),
    ("Registration and stamp duty", "This Agreement shall be executed on stamp paper of appropriate value. The "
     "stamp duty and registration charges shall be shared equally by the Landlord and the Tenant."),
]

if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "samples" / "sample_rental_agreement.pdf"
    styles = getSampleStyleSheet()
    story = [Paragraph("RESIDENTIAL RENTAL AGREEMENT (SAMPLE, FICTIONAL)", styles["Title"]), Spacer(1, 12)]
    for number, (title, body) in enumerate(CLAUSES, start=1):
        story += [Paragraph(f"{number}. {title}", styles["Heading3"]), Paragraph(body, styles["BodyText"]),
                  Spacer(1, 6)]
    story += [Spacer(1, 18), Paragraph("Signed by the Landlord and the Tenant in the presence of two witnesses.",
                                       styles["BodyText"])]
    SimpleDocTemplate(str(out), pagesize=A4).build(story)
    print(f"Wrote {out}")
