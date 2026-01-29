"""
Seed Apex Commercial Capital lender policies
Extracted from Equipment Finance and Medical Pricing PDFs
"""
from sqlalchemy.orm import Session
from app.models.lender import Lender
from app.models.program import LenderProgram
from app.models.rule import PolicyRule, RuleType, RuleSeverity


def seed_apex_commercial(db: Session):
    """Seed Apex Commercial Capital - Equipment Finance & Medical Programs"""
    
    lender = Lender(
        name="Apex Commercial Capital",
        description="Equipment Finance - Broker Rate Table (Equipment & Medical)",
        contact_info="Stephanie Costa (267-470-3118, scosta@apexcommercial.com), Donald Wampler (267-341-5593, donald@apexcommercial.com)",
        is_active=True
    )
    db.add(lender)
    db.flush()
    
    # EQUIPMENT FINANCE PROGRAMS
    
    # A Rates - Equipment
    program_a_equipment = LenderProgram(
        lender_id=lender.id,
        name="Equipment Finance - A Rates",
        tier_level=1,
        description="Best rates for equipment finance, 24-60 months",
        min_amount=10000,
        max_amount=500000,
        is_active=True
    )
    db.add(program_a_equipment)
    db.flush()
    
    rules_a_equipment = [
        PolicyRule(
            program_id=program_a_equipment.id,
            rule_type=RuleType.MIN_YEARS_IN_BUSINESS,
            severity=RuleSeverity.REQUIRED,
            value_numeric=5,
            operator=">=",
            message_template="Minimum 5 years time in business required",
            weight=2.0
        ),
        PolicyRule(
            program_id=program_a_equipment.id,
            rule_type=RuleType.MIN_PAYNET,
            severity=RuleSeverity.REQUIRED,
            value_numeric=700,
            operator=">=",
            message_template="Minimum 680+ PayNet, 700+ FICO required, 50% revolving available",
            weight=3.0
        ),
        PolicyRule(
            program_id=program_a_equipment.id,
            rule_type=RuleType.LOAN_AMOUNT_RANGE,
            severity=RuleSeverity.REQUIRED,
            value_list=[10000, 49999],
            operator="BETWEEN",
            message_template="$10,000 - $49,999 at 7.75% rate",
            weight=1.0
        ),
        PolicyRule(
            program_id=program_a_equipment.id,
            rule_type=RuleType.TERM_RANGE,
            severity=RuleSeverity.REQUIRED,
            value_list=[24, 60],
            operator="BETWEEN",
            message_template="24-60 months term required",
            weight=1.0
        ),
    ]
    
    for rule in rules_a_equipment:
        db.add(rule)
    
    # B Rates - Equipment
    program_b_equipment = LenderProgram(
        lender_id=lender.id,
        name="Equipment Finance - B Rates",
        tier_level=2,
        description="Good rates for equipment finance",
        min_amount=10000,
        max_amount=250000,
        is_active=True
    )
    db.add(program_b_equipment)
    db.flush()
    
    rules_b_equipment = [
        PolicyRule(
            program_id=program_b_equipment.id,
            rule_type=RuleType.MIN_YEARS_IN_BUSINESS,
            severity=RuleSeverity.REQUIRED,
            value_numeric=5,
            operator=">=",
            message_template="Minimum 5 years time in business required",
            weight=2.0
        ),
        PolicyRule(
            program_id=program_b_equipment.id,
            rule_type=RuleType.MIN_PAYNET,
            severity=RuleSeverity.REQUIRED,
            value_numeric=670,
            operator=">=",
            message_template="Minimum 650+ PayNet, 670+ FICO required, 50% revolving available",
            weight=3.0
        ),
        PolicyRule(
            program_id=program_b_equipment.id,
            rule_type=RuleType.LOAN_AMOUNT_RANGE,
            severity=RuleSeverity.REQUIRED,
            value_list=[10000, 49999],
            operator="BETWEEN",
            message_template="$10,000 - $49,999 at 8.75% rate",
            weight=1.0
        ),
    ]
    
    for rule in rules_b_equipment:
        db.add(rule)
    
    # C Rates - Equipment
    program_c_equipment = LenderProgram(
        lender_id=lender.id,
        name="Equipment Finance - C Rates",
        tier_level=3,
        description="Fair rates for equipment finance",
        min_amount=10000,
        max_amount=100000,
        is_active=True
    )
    db.add(program_c_equipment)
    db.flush()
    
    rules_c_equipment = [
        PolicyRule(
            program_id=program_c_equipment.id,
            rule_type=RuleType.MIN_YEARS_IN_BUSINESS,
            severity=RuleSeverity.REQUIRED,
            value_numeric=2,
            operator=">=",
            message_template="Minimum 2 years time in business required",
            weight=2.0
        ),
        PolicyRule(
            program_id=program_c_equipment.id,
            rule_type=RuleType.MIN_PAYNET,
            severity=RuleSeverity.REQUIRED,
            value_numeric=640,
            operator=">=",
            message_template="Minimum PayNet 640+ FICO required",
            weight=3.0
        ),
        PolicyRule(
            program_id=program_c_equipment.id,
            rule_type=RuleType.LOAN_AMOUNT_RANGE,
            severity=RuleSeverity.REQUIRED,
            value_list=[10000, 49999],
            operator="BETWEEN",
            message_template="$10,000 - $49,999 at 12.00% rate",
            weight=1.0
        ),
    ]
    
    for rule in rules_c_equipment:
        db.add(rule)
    
    # MEDICAL PROGRAMS
    
    # A Rates - Medical
    program_a_medical = LenderProgram(
        lender_id=lender.id,
        name="Medical Finance - A Rates",
        tier_level=1,
        description="Best rates for medical equipment, 5 years licensed",
        min_amount=10000,
        max_amount=500000,
        is_active=True
    )
    db.add(program_a_medical)
    db.flush()
    
    rules_a_medical = [
        PolicyRule(
            program_id=program_a_medical.id,
            rule_type=RuleType.MIN_YEARS_IN_BUSINESS,
            severity=RuleSeverity.REQUIRED,
            value_numeric=5,
            operator=">=",
            message_template="Minimum 5 years time licensed required",
            weight=2.0
        ),
        PolicyRule(
            program_id=program_a_medical.id,
            rule_type=RuleType.MIN_PAYNET,
            severity=RuleSeverity.REQUIRED,
            value_numeric=700,
            operator=">=",
            message_template="Minimum 700+ FICO, 56% revolving available",
            weight=3.0
        ),
        PolicyRule(
            program_id=program_a_medical.id,
            rule_type=RuleType.EQUIPMENT_TYPE_ALLOWED,
            severity=RuleSeverity.REQUIRED,
            value_list=["Medical Equipment", "Dental Equipment", "Veterinarian Equipment"],
            operator="IN",
            message_template="Medical/Dental/Veterinarian equipment only",
            weight=1.5
        ),
        PolicyRule(
            program_id=program_a_medical.id,
            rule_type=RuleType.LOAN_AMOUNT_RANGE,
            severity=RuleSeverity.REQUIRED,
            value_list=[10000, 49999],
            operator="BETWEEN",
            message_template="$10,000 - $49,999 at 7.25% rate",
            weight=1.0
        ),
    ]
    
    for rule in rules_a_medical:
        db.add(rule)
    
    # B Rates - Medical
    program_b_medical = LenderProgram(
        lender_id=lender.id,
        name="Medical Finance - B Rates",
        tier_level=2,
        description="Good rates for medical equipment, 2 years licensed",
        min_amount=10000,
        max_amount=250000,
        is_active=True
    )
    db.add(program_b_medical)
    db.flush()
    
    rules_b_medical = [
        PolicyRule(
            program_id=program_b_medical.id,
            rule_type=RuleType.MIN_YEARS_IN_BUSINESS,
            severity=RuleSeverity.REQUIRED,
            value_numeric=2,
            operator=">=",
            message_template="Minimum 2 years time licensed required",
            weight=2.0
        ),
        PolicyRule(
            program_id=program_b_medical.id,
            rule_type=RuleType.MIN_PAYNET,
            severity=RuleSeverity.REQUIRED,
            value_numeric=670,
            operator=">=",
            message_template="Minimum 670+ FICO, 50% revolving available",
            weight=3.0
        ),
        PolicyRule(
            program_id=program_b_medical.id,
            rule_type=RuleType.EQUIPMENT_TYPE_ALLOWED,
            severity=RuleSeverity.REQUIRED,
            value_list=["Medical Equipment", "Dental Equipment", "Veterinarian Equipment"],
            operator="IN",
            message_template="Medical/Dental/Veterinarian equipment only",
            weight=1.5
        ),
    ]
    
    for rule in rules_b_medical:
        db.add(rule)
    
    # A+ Rates - Medical (Max Age 5 years)
    program_aplus_medical = LenderProgram(
        lender_id=lender.id,
        name="Medical Finance - A+ Rates",
        tier_level=1,
        description="Premium rates for established medical practices",
        min_amount=10000,
        max_amount=500000,
        is_active=True
    )
    db.add(program_aplus_medical)
    db.flush()
    
    rules_aplus_medical = [
        PolicyRule(
            program_id=program_aplus_medical.id,
            rule_type=RuleType.MIN_YEARS_IN_BUSINESS,
            severity=RuleSeverity.REQUIRED,
            value_numeric=5,
            operator=">=",
            message_template="Max Age of Collateral = 5 years",
            weight=2.0
        ),
        PolicyRule(
            program_id=program_aplus_medical.id,
            rule_type=RuleType.MIN_PAYNET,
            severity=RuleSeverity.REQUIRED,
            value_numeric=720,
            operator=">=",
            message_template="Minimum 670+ PayNet, 720+ FICO, 50% revolving available",
            weight=3.0
        ),
        PolicyRule(
            program_id=program_aplus_medical.id,
            rule_type=RuleType.EQUIPMENT_TYPE_ALLOWED,
            severity=RuleSeverity.REQUIRED,
            value_list=["Medical Equipment", "Dental Equipment", "Veterinarian Equipment", "Industrial Machinery", "Machine Tools"],
            operator="IN",
            message_template="Eligible industries: Medical, Industrial, Automotive, Construction, etc.",
            weight=1.5
        ),
        PolicyRule(
            program_id=program_aplus_medical.id,
            rule_type=RuleType.INDUSTRY_EXCLUDED,
            severity=RuleSeverity.REQUIRED,
            value_list=["Private Party Sales"],
            operator="NOT_IN",
            message_template="No Private Party Sales",
            weight=1.0
        ),
    ]
    
    for rule in rules_aplus_medical:
        db.add(rule)
    
    # Industry exclusions for all programs
    excluded_industries = [
        "Aircraft/Boats", "ATMs", "Audio/Visual", "Cannabis", "Casino/Gambling",
        "Churches/Non-profits", "Copiers", "Electric Vehicles", "Equipment over 15 years old",
        "Fire Medical", "Furniture", "Kiosks", "Leasehold Improvements", "Logging Equipment",
        "Nail Salons", "Petroleum Industry (Oil/Gas)", "Private Party Sales", "Restaurants/Foodtrucks",
        "Signage", "Tanning Beds", "Trucking (Local & Long Haul)"
    ]
    
    print(f"Seeded Apex Commercial Capital with 7 programs (Equipment & Medical)")


if __name__ == "__main__":
    from app.db.session import SessionLocal
    
    db = SessionLocal()
    try:
        seed_apex_commercial(db)
        db.commit()
        print("\n Apex Commercial Capital seeded successfully!\n")
    finally:
        db.close()
