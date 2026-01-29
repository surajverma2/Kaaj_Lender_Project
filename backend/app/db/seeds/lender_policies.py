"""
Seed data for lender policies extracted from PDF documents
"""
from sqlalchemy.orm import Session
from app.models.lender import Lender
from app.models.program import LenderProgram
from app.models.rule import PolicyRule, RuleType, RuleSeverity


def seed_citizens_bank(db: Session):
    """Seed Citizens Bank - Equipment Finance Program 2025"""
    
    # Create lender
    lender = Lender(
        name="Citizens Bank",
        description="Equipment Finance Program 2025",
        contact_info="Joey Walter, Director of Equipment Finance, PH: 501-451-5113, Email: joey.walter@thecitizensbank.net",
        is_active=True
    )
    db.add(lender)
    db.flush()
    
    # Tier 1: $75,000 ALL IN (Total Relationship)
    tier1 = LenderProgram(
        lender_id=lender.id,
        name="Tier 1 - General Program",
        tier_level=1,
        description="$75,000 ALL IN (Total Relationship)",
        min_amount=0,
        max_amount=75000,
        is_active=True
    )
    db.add(tier1)
    db.flush()
    
    # Tier 1 Rules
    tier1_rules = [
        PolicyRule(
            program_id=tier1.id,
            rule_type=RuleType.MIN_YEARS_IN_BUSINESS,
            severity=RuleSeverity.REQUIRED,
            value_numeric=2,
            operator=">=",
            message_template="Minimum 2 years in business required",
            weight=2.0
        ),
        PolicyRule(
            program_id=tier1.id,
            rule_type=RuleType.MIN_TRANSUNION,
            severity=RuleSeverity.REQUIRED,
            value_numeric=700,
            operator=">=",
            message_template="Minimum Transunion credit score of 700 required",
            weight=3.0
        ),
        PolicyRule(
            program_id=tier1.id,
            rule_type=RuleType.HOMEOWNERSHIP_REQUIRED,
            severity=RuleSeverity.REQUIRED,
            message_template="Homeownership required",
            weight=2.0
        ),
        PolicyRule(
            program_id=tier1.id,
            rule_type=RuleType.STATE_EXCLUDED,
            severity=RuleSeverity.REQUIRED,
            value_list=["CA"],
            operator="NOT_IN",
            message_template="California is excluded",
            weight=1.0
        ),
        PolicyRule(
            program_id=tier1.id,
            rule_type=RuleType.EQUIPMENT_TYPE_ALLOWED,
            severity=RuleSeverity.REQUIRED,
            value_list=["Class 8 Truck", "Trailer", "Dump Truck", "Medium Duty Truck", "Light Duty Truck", "Construction Equipment"],
            operator="IN",
            message_template="Equipment type must be allowed",
            weight=1.5
        ),
    ]
    
    for rule in tier1_rules:
        db.add(rule)
    
    # Tier 2: $50,000 ALL IN - Start-up Program
    tier2_startup = LenderProgram(
        lender_id=lender.id,
        name="Tier 2 - Start-up Program",
        tier_level=2,
        description="$50,000 ALL IN - For start-ups",
        min_amount=0,
        max_amount=50000,
        is_active=True
    )
    db.add(tier2_startup)
    db.flush()
    
    # Tier 2 Start-up Rules
    tier2_startup_rules = [
        PolicyRule(
            program_id=tier2_startup.id,
            rule_type=RuleType.MIN_YEARS_IN_BUSINESS,
            severity=RuleSeverity.REQUIRED,
            value_numeric=0,
            operator=">=",
            message_template="Start-up program - no minimum years required",
            weight=1.0
        ),
        PolicyRule(
            program_id=tier2_startup.id,
            rule_type=RuleType.MIN_TRANSUNION,
            severity=RuleSeverity.REQUIRED,
            value_numeric=700,
            operator=">=",
            message_template="Minimum Transunion credit score of 700 required",
            weight=3.0
        ),
        PolicyRule(
            program_id=tier2_startup.id,
            rule_type=RuleType.HOMEOWNERSHIP_REQUIRED,
            severity=RuleSeverity.REQUIRED,
            message_template="Homeownership required",
            weight=2.0
        ),
        PolicyRule(
            program_id=tier2_startup.id,
            rule_type=RuleType.STATE_EXCLUDED,
            severity=RuleSeverity.REQUIRED,
            value_list=["CA"],
            operator="NOT_IN",
            message_template="California is excluded",
            weight=1.0
        ),
    ]
    
    for rule in tier2_startup_rules:
        db.add(rule)
    
    # Tier 2: Non-Homeowner Program
    tier2_nonhomeowner = LenderProgram(
        lender_id=lender.id,
        name="Tier 2 - Non-Homeowner Program",
        tier_level=2,
        description="For non-homeowners",
        min_amount=0,
        max_amount=50000,
        is_active=True
    )
    db.add(tier2_nonhomeowner)
    db.flush()
    
    # Tier 2 Non-Homeowner Rules
    tier2_nonhomeowner_rules = [
        PolicyRule(
            program_id=tier2_nonhomeowner.id,
            rule_type=RuleType.MIN_TRANSUNION,
            severity=RuleSeverity.REQUIRED,
            value_numeric=700,
            operator=">=",
            message_template="Minimum Transunion credit score of 700 required",
            weight=3.0
        ),
        PolicyRule(
            program_id=tier2_nonhomeowner.id,
            rule_type=RuleType.STATE_EXCLUDED,
            severity=RuleSeverity.REQUIRED,
            value_list=["CA"],
            operator="NOT_IN",
            message_template="California is excluded",
            weight=1.0
        ),
    ]
    
    for rule in tier2_nonhomeowner_rules:
        db.add(rule)
    
    print(f"Seeded Citizens Bank with 3 programs")


def seed_advantage_plus(db: Session):
    """Seed Advantage+ Financing - Broker ICP ($75K non-trucking)"""
    
    lender = Lender(
        name="Advantage+ Financing",
        description="Direct Business Lender - Non-Trucking Applications up to $75K",
        contact_info="Send All Credit Applications to Sales Support: AdvantageCredit@advantageplusfinancing.com, Phone: (262) 439-7600",
        is_active=True
    )
    db.add(lender)
    db.flush()
    
    program = LenderProgram(
        lender_id=lender.id,
        name="Non-Trucking Program",
        tier_level=1,
        description="Non-trucking applications up to $75,000",
        min_amount=10000,
        max_amount=75000,
        is_active=True
    )
    db.add(program)
    db.flush()
    
    rules = [
        PolicyRule(
            program_id=program.id,
            rule_type=RuleType.MIN_YEARS_IN_BUSINESS,
            severity=RuleSeverity.REQUIRED,
            value_numeric=3,
            operator=">=",
            message_template="Minimum 3 years industry experience required",
            weight=2.0
        ),
        PolicyRule(
            program_id=program.id,
            rule_type=RuleType.MIN_FICO,
            severity=RuleSeverity.REQUIRED,
            value_numeric=680,
            operator=">=",
            message_template="Minimum FICO score of 680 required (700+ for established businesses)",
            weight=3.0
        ),
        PolicyRule(
            program_id=program.id,
            rule_type=RuleType.MIN_PAYNET,
            severity=RuleSeverity.REQUIRED,
            value_numeric=660,
            operator=">=",
            message_template="Minimum PayNet score of 660 required",
            weight=2.5
        ),
        PolicyRule(
            program_id=program.id,
            rule_type=RuleType.LOAN_AMOUNT_RANGE,
            severity=RuleSeverity.REQUIRED,
            value_list=[10000, 75000],
            operator="BETWEEN",
            message_template="Loan amount must be between $10,000 and $75,000",
            weight=1.0
        ),
        PolicyRule(
            program_id=program.id,
            rule_type=RuleType.TERM_RANGE,
            severity=RuleSeverity.REQUIRED,
            value_list=[12, 60],
            operator="BETWEEN",
            message_template="Maximum loan term is 60 months",
            weight=1.0
        ),
        PolicyRule(
            program_id=program.id,
            rule_type=RuleType.MIN_DOWN_PAYMENT,
            severity=RuleSeverity.REQUIRED,
            value_numeric=10,
            operator=">=",
            message_template="Minimum 10% down payment required (additional 10% security deposit for Start-Ups)",
            weight=1.5
        ),
        PolicyRule(
            program_id=program.id,
            rule_type=RuleType.NO_BANKRUPTCY,
            severity=RuleSeverity.PREFERRED,
            message_template="Prefer no bankruptcies or 7 years trade history with 80% comparable credit",
            weight=2.0
        ),
        PolicyRule(
            program_id=program.id,
            rule_type=RuleType.NO_CHARGEOFF,
            severity=RuleSeverity.PREFERRED,
            message_template="No collections or charge-offs in past 3 years preferred",
            weight=2.0
        ),
    ]
    
    for rule in rules:
        db.add(rule)
    
    print(f"Seeded Advantage+ Financing with 1 program")


def seed_falcon_equipment(db: Session):
    """Seed Falcon Equipment Finance - Rates & Programs"""
    
    lender = Lender(
        name="Falcon Equipment Finance",
        description="A Division of Falcon National Bank - November 2025 Rates & Programs",
        contact_info="EMMA TICKNER, 651.332.6517, ETickner@FalconEquipmentFinance.com",
        is_active=True
    )
    db.add(lender)
    db.flush()
    
    # Credit Rating A
    program_a = LenderProgram(
        lender_id=lender.id,
        name="Credit Rating A",
        tier_level=1,
        description="Best credit tier - 7.75% to 9.00% rates",
        min_amount=15000,
        max_amount=None,
        is_active=True
    )
    db.add(program_a)
    db.flush()
    
    rules_a = [
        PolicyRule(
            program_id=program_a.id,
            rule_type=RuleType.MIN_YEARS_IN_BUSINESS,
            severity=RuleSeverity.REQUIRED,
            value_numeric=3,
            operator=">=",
            message_template="Minimum 3+ years in business with references verified",
            weight=2.0
        ),
        PolicyRule(
            program_id=program_a.id,
            rule_type=RuleType.MIN_FICO,
            severity=RuleSeverity.REQUIRED,
            value_numeric=680,
            operator=">=",
            message_template="Minimum FICO score of 680 required",
            weight=3.0
        ),
        PolicyRule(
            program_id=program_a.id,
            rule_type=RuleType.MIN_PAYNET,
            severity=RuleSeverity.REQUIRED,
            value_numeric=660,
            operator=">=",
            message_template="Minimum PayNet score of 660 required",
            weight=2.5
        ),
        PolicyRule(
            program_id=program_a.id,
            rule_type=RuleType.NO_BANKRUPTCY,
            severity=RuleSeverity.REQUIRED,
            message_template="Bankruptcies must be dismissed or discharged 15+ years ago",
            weight=2.0
        ),
    ]
    
    for rule in rules_a:
        db.add(rule)
    
    # Credit Rating B
    program_b = LenderProgram(
        lender_id=lender.id,
        name="Credit Rating B",
        tier_level=2,
        description="Good credit tier - 8.25% to 9.75% rates",
        min_amount=15000,
        max_amount=None,
        is_active=True
    )
    db.add(program_b)
    db.flush()
    
    rules_b = [
        PolicyRule(
            program_id=program_b.id,
            rule_type=RuleType.MIN_YEARS_IN_BUSINESS,
            severity=RuleSeverity.REQUIRED,
            value_numeric=3,
            operator=">=",
            message_template="Minimum 3+ years in business",
            weight=2.0
        ),
        PolicyRule(
            program_id=program_b.id,
            rule_type=RuleType.MIN_FICO,
            severity=RuleSeverity.REQUIRED,
            value_numeric=660,
            operator=">=",
            message_template="Minimum FICO score of 660 required",
            weight=3.0
        ),
        PolicyRule(
            program_id=program_b.id,
            rule_type=RuleType.MIN_PAYNET,
            severity=RuleSeverity.REQUIRED,
            value_numeric=640,
            operator=">=",
            message_template="Minimum PayNet score of 640 required",
            weight=2.5
        ),
    ]
    
    for rule in rules_b:
        db.add(rule)
    
    # Credit Rating C
    program_c = LenderProgram(
        lender_id=lender.id,
        name="Credit Rating C",
        tier_level=3,
        description="Fair credit tier - 9.00% to 10.50% rates",
        min_amount=15000,
        max_amount=None,
        is_active=True
    )
    db.add(program_c)
    db.flush()
    
    rules_c = [
        PolicyRule(
            program_id=program_c.id,
            rule_type=RuleType.MIN_YEARS_IN_BUSINESS,
            severity=RuleSeverity.REQUIRED,
            value_numeric=2,
            operator=">=",
            message_template="Minimum 2+ years in business",
            weight=2.0
        ),
        PolicyRule(
            program_id=program_c.id,
            rule_type=RuleType.MIN_FICO,
            severity=RuleSeverity.REQUIRED,
            value_numeric=640,
            operator=">=",
            message_template="Minimum FICO score of 640 required",
            weight=3.0
        ),
    ]
    
    for rule in rules_c:
        db.add(rule)
    
    print(f"Seeded Falcon Equipment Finance with 3 programs")


def seed_all_lenders(db: Session):
    """Seed all lender policies"""
    print("\n🌱 Seeding lender policies...")
    
    seed_citizens_bank(db)
    seed_advantage_plus(db)
    seed_falcon_equipment(db)
    
    # Import and seed Apex
    from app.db.seeds.apex_lender import seed_apex_commercial
    seed_apex_commercial(db)
    
    db.commit()
    print("\nAll lender policies seeded successfully! (4 lenders total)\n")


if __name__ == "__main__":
    from app.db.session import SessionLocal
    from app.models import Base
    from app.db.session import engine
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Seed data
    db = SessionLocal()
    try:
        seed_all_lenders(db)
    finally:
        db.close()
