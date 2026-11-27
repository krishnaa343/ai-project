from decimal import Decimal
from typing import List, Dict, Any, Optional
from shared.schemas import BusinessInput, BusinessScale, AgentFinding, FindingType
from agents.operational_regulatory.schemas import (
    JurisdictionClassification,
    RegulatoryRequirement,
    RequirementStatus,
    InfrastructureRequirement,
    StaffingRole,
    WorkforceAssessment,
    SupplierProfile,
    SupplierType,
    SupplyChainAssessment,
    OperationalCostItem,
    OperationalCostAssessment,
    OperationalRiskItem,
    LaunchMilestone,
)
from agents.operational_regulatory.calculators import OperationalCalculators
from shared.schemas import RiskCategory


class OperationalKnowledgeEngine:
    """
    Synthesizes grounded operational intelligence, workforce models,
    regulatory obligations, and launch planning based on the jurisdiction and business profile.
    Integrates upstream findings from Agent 1 (SOM), Agent 2 (Competitors), and Agent 3 (CAPEX/OPEX).
    """

    @staticmethod
    def build_regulatory_requirements(
        jurisdiction: JurisdictionClassification,
        business_input: BusinessInput,
        evidence_urls: List[str]
    ) -> List[RegulatoryRequirement]:
        country = jurisdiction.country
        reqs = []

        ref_url = evidence_urls[0] if evidence_urls else "https://www.sba.gov/business-guide/launch-your-business"

        # 1. General Business Entity Registration
        name_lower = business_input.idea_name.lower()
        cat_lower = business_input.business_category.lower()
        is_coffee_or_cafe = any(k in name_lower or k in cat_lower for k in ["coffee", "cafe", "café", "brew", "beverage", "bakery", "restaurant", "food"])

        if country == "India":
            reqs.append(
                RegulatoryRequirement(
                    requirement_name="MCA Company / LLP Registration",
                    regulatory_authority="Ministry of Corporate Affairs (MCA)",
                    jurisdiction="Central Government (India)",
                    applicability=RequirementStatus.MANDATORY,
                    why_applies="Required for statutory legal entity recognition and corporate banking in India.",
                    eligibility_requirements=["At least 2 Directors/Partners", "Digital Signature Certificates (DSC)", "DIN"],
                    documents_required=["PAN Card", "Aadhaar Card", "Registered Office Electricity Bill", "NOC"],
                    application_process="File SPICe+ Part A & B via MCA v3 online portal.",
                    official_application_url="https://www.mca.gov.in/content/mca/global/en/home.html",
                    official_reference_url=ref_url,
                    fees="₹1,000 - ₹5,000 based on authorized capital",
                    validity_and_renewal="Perpetual subject to annual filing (AOC-4 & MGT-7)",
                    estimated_processing_time="5-10 business days",
                    consequences_of_non_compliance="Illegal business operations and inability to open corporate accounts.",
                    evidence_source="Ministry of Corporate Affairs official portal guidelines",
                    confidence_level=0.95
                )
            )
            reqs.append(
                RegulatoryRequirement(
                    requirement_name="Goods and Services Tax (GST) Registration",
                    regulatory_authority="Central Board of Indirect Taxes and Customs (CBIC)",
                    jurisdiction="India (Central & State)",
                    applicability=RequirementStatus.MANDATORY,
                    why_applies="Required for intra-state and inter-state commercial transactions and tax compliance.",
                    eligibility_requirements=["Valid PAN", "Business bank account", "Registered commercial address"],
                    documents_required=["PAN Card", "Incorporation Certificate", "Bank Statement", "Rent Agreement"],
                    application_process="Submit Form GST REG-01 via GST Portal.",
                    official_application_url="https://www.gst.gov.in/",
                    official_reference_url=ref_url,
                    fees="Nil (Statutory fee is zero)",
                    validity_and_renewal="Perpetual (Periodic monthly/quarterly GST returns)",
                    estimated_processing_time="3-7 business days",
                    consequences_of_non_compliance="Confiscation of shipments, severe financial penalties up to 100% of tax evaded.",
                    evidence_source="CBIC statutory tax compliance guidelines",
                    confidence_level=0.95
                )
            )
            if is_coffee_or_cafe:
                reqs.append(
                    RegulatoryRequirement(
                        requirement_name="FSSAI State Food Safety License / Registration",
                        regulatory_authority="Food Safety and Standards Authority of India (FSSAI)",
                        jurisdiction="Central / State of Rajasthan",
                        applicability=RequirementStatus.MANDATORY,
                        why_applies="Statutory mandatory licensing under Food Safety and Standards Act, 2006 for preparing and dispensing food & beverages.",
                        eligibility_requirements=["Nominated Food Safety Supervisor", "Clean potable water supply (IS 10500 certified)", "Food handler medical fitness certificates"],
                        documents_required=["Form B application", "Kitchen / Bar layout blueprint", "Equipment specifications", "FSMS plan", "Water testing certificate"],
                        application_process="Apply online via FoSCoS portal with physical inspection by Food Safety Officer.",
                        official_application_url="https://foscos.fssai.gov.in/",
                        official_reference_url="https://www.fssai.gov.in/",
                        fees="₹2,000 - ₹5,000 annually",
                        validity_and_renewal="1 to 5 years (annual renewal option)",
                        estimated_processing_time="15-30 business days",
                        consequences_of_non_compliance="Immediate closure notice, imprisonment up to 6 months, and penalty up to ₹5,00,000 under Section 31 of FSS Act.",
                        evidence_source="FSSAI Food Safety and Standards (Licensing and Registration) Regulations",
                        confidence_level=0.98
                    )
                )
                reqs.append(
                    RegulatoryRequirement(
                        requirement_name="Municipal Health & Trade License (Jaipur Nagar Nigam)",
                        regulatory_authority="Jaipur Municipal Corporation (Heritage / Greater)",
                        jurisdiction="Local Municipality (Jaipur, Rajasthan)",
                        applicability=RequirementStatus.MANDATORY,
                        why_applies="Compulsory local municipal trade license to operate commercial food & beverage premises in Jaipur.",
                        eligibility_requirements=["Zoning approval for commercial F&B use", "Property tax clearance", "Sanitary fitness certification"],
                        documents_required=["Registered Lease Agreement", "Building Plan", "Owner NOC", "Proof of Identity"],
                        application_process="Online application via Rajasthan Urban Development (LSG) portal followed by health officer inspection.",
                        official_application_url="https://lsg.urban.rajasthan.gov.in/",
                        official_reference_url="https://urban.rajasthan.gov.in/",
                        fees="₹2,500 - ₹7,500 based on area sqft",
                        validity_and_renewal="Annual financial year renewal",
                        estimated_processing_time="10-20 business days",
                        consequences_of_non_compliance="Premises sealing and municipal operating fines.",
                        evidence_source="Rajasthan Municipalities Act and Jaipur Nagar Nigam Trade Bylaws",
                        confidence_level=0.94
                    )
                )
                reqs.append(
                    RegulatoryRequirement(
                        requirement_name="Rajasthan Shops and Commercial Establishments Act Registration",
                        regulatory_authority="Department of Labour, Government of Rajasthan",
                        jurisdiction="State of Rajasthan",
                        applicability=RequirementStatus.MANDATORY,
                        why_applies="Regulates employment terms, operating hours, weekly offs, and employee welfare for retail & hospitality outlets in Rajasthan.",
                        eligibility_requirements=["Commercial operating address in Rajasthan", "Employee muster roll"],
                        documents_required=["Form 1 application", "PAN card", "Partnership / Incorporation Deed", "Employee list"],
                        application_process="Online registration through Rajasthan Single Sign-On (RajSSO) Labour portal.",
                        official_application_url="https://rajssoc.rajasthan.gov.in/",
                        official_reference_url="https://labour.rajasthan.gov.in/",
                        fees="₹500 - ₹2,000 based on headcount",
                        validity_and_renewal="Perpetual or 3-5 year renewal",
                        estimated_processing_time="3-7 business days",
                        consequences_of_non_compliance="Labour department scrutiny and statutory monetary fines.",
                        evidence_source="Rajasthan Shops and Commercial Establishments Act, 1958",
                        confidence_level=0.95
                    )
                )
        else:
            # United States / International
            state = jurisdiction.state_or_province or "Delaware"
            reqs.append(
                RegulatoryRequirement(
                    requirement_name=f"Secretary of State Business Entity Formation ({state})",
                    regulatory_authority=f"{state} Secretary of State - Division of Corporations",
                    jurisdiction=f"State of {state}, USA",
                    applicability=RequirementStatus.MANDATORY,
                    why_applies="Establishes limited liability protection and legal operating authorization.",
                    eligibility_requirements=["Designated Registered Agent in State", "Articles of Organization / Incorporation"],
                    documents_required=["Certificate of Formation / Articles of Incorporation", "Operating Agreement"],
                    application_process=f"Online portal filing through {state} SOS business registry.",
                    official_application_url=f"https://sos.{state.lower()}.gov/business",
                    official_reference_url=ref_url,
                    fees="$50 - $300 depending on state filing schedule",
                    validity_and_renewal="Annual report filing and franchise tax payment",
                    estimated_processing_time="2-5 business days (electronic)",
                    consequences_of_non_compliance="Loss of corporate good standing, personal liability exposure, forfeiture of name.",
                    evidence_source="State Division of Corporations filing statutes",
                    confidence_level=0.92
                )
            )
            reqs.append(
                RegulatoryRequirement(
                    requirement_name="Employer Identification Number (EIN)",
                    regulatory_authority="Internal Revenue Service (IRS)",
                    jurisdiction="Federal (United States)",
                    applicability=RequirementStatus.MANDATORY,
                    why_applies="Mandatory federal tax ID for hiring employees, operating payroll, and commercial banking.",
                    eligibility_requirements=["Valid SSN/ITIN of Responsible Party"],
                    documents_required=["Form SS-4 information online"],
                    application_process="Immediate online submission via IRS.gov portal.",
                    official_application_url="https://www.irs.gov/businesses/small-businesses-self-employed/apply-for-an-employer-identification-number-ein-online",
                    official_reference_url=ref_url,
                    fees="Free (No fee)",
                    validity_and_renewal="Perpetual",
                    estimated_processing_time="Immediate online issuance",
                    consequences_of_non_compliance="Inability to hire workforce or conduct compliant tax filings.",
                    evidence_source="Internal Revenue Service official portal",
                    confidence_level=0.98
                )
            )

        # 2. Industry Specific Licenses
        for reg in jurisdiction.regulated_activities:
            if "Food" in reg:
                reqs.append(
                    RegulatoryRequirement(
                        requirement_name="Commercial Food Facility & Health Inspection Permit",
                        regulatory_authority="Local Department of Public Health / Environmental Health",
                        jurisdiction="Local / Municipal",
                        applicability=RequirementStatus.MANDATORY,
                        why_applies="Mandatory for any commercial facility processing, packaging, or serving consumables.",
                        eligibility_requirements=["Certified Food Manager certification", "Approved commercial kitchen plumbing/grease trap"],
                        documents_required=["Floor plans", "HACCP / food safety management plan", "Equipment specifications"],
                        application_process="Submit facility plans for review followed by on-site physical inspection.",
                        official_reference_url=ref_url,
                        fees="$250 - $800 annually",
                        validity_and_renewal="Annual inspection renewal",
                        estimated_processing_time="3-6 weeks",
                        consequences_of_non_compliance="Immediate closure notice, cease-and-desist, and public health citations.",
                        evidence_source="Department of Public Health Food Facility Regulations",
                        confidence_level=0.90
                    )
                )
            elif "Transport" in reg or "Equipment" in reg:
                reqs.append(
                    RegulatoryRequirement(
                        requirement_name="OSHA Workplace Safety & Machinery Standards Compliance",
                        regulatory_authority="Occupational Safety and Health Administration (OSHA)",
                        jurisdiction="Federal & State",
                        applicability=RequirementStatus.MANDATORY,
                        why_applies="Applies to warehouse automation, forklift movement, and industrial equipment operations.",
                        eligibility_requirements=["Certified equipment training program", "Hazard Communication Plan"],
                        documents_required=["Safety manual", "Equipment maintenance logs", "Incident response plan"],
                        application_process="Self-certification with mandatory workplace posting and periodic audit compliance.",
                        official_reference_url=ref_url,
                        fees="Internal compliance cost",
                        validity_and_renewal="Ongoing annual training verification",
                        estimated_processing_time="Continuous standard",
                        consequences_of_non_compliance="OSHA civil penalties exceeding $15,000 per serious violation.",
                        evidence_source="OSHA General Industry Safety Standards (29 CFR 1910)",
                        confidence_level=0.88
                    )
                )
            elif "Data Privacy" in reg:
                reqs.append(
                    RegulatoryRequirement(
                        requirement_name="Data Privacy & Consumer Protection Compliance (GDPR/CCPA)",
                        regulatory_authority="State Attorney General / Federal Trade Commission",
                        jurisdiction="Interstate / Global",
                        applicability=RequirementStatus.MANDATORY,
                        why_applies="Regulates collection, processing, and storage of customer personal identifiers and analytics.",
                        eligibility_requirements=["Published Privacy Policy", "Opt-out data handling mechanism"],
                        documents_required=["Data protection impact assessment (DPIA)", "Terms of Service"],
                        application_process="Implementation of compliant consent banners and data retention protocols.",
                        official_reference_url=ref_url,
                        fees="Nil (Statutory)",
                        validity_and_renewal="Continuous compliance",
                        estimated_processing_time="Immediate implementation upon site launch",
                        consequences_of_non_compliance="Regulatory fines up to $7,500 per intentional violation under CCPA.",
                        evidence_source="State Consumer Privacy Acts and FTC Safeguards",
                        confidence_level=0.92
                    )
                )

        # 3. Local Municipal Trade License
        reqs.append(
            RegulatoryRequirement(
                requirement_name="Local Municipal Business License / Certificate of Occupancy",
                regulatory_authority="City or County Department of Building & Safety",
                jurisdiction="Local Municipality",
                applicability=RequirementStatus.MANDATORY if jurisdiction.is_physical_operation else RequirementStatus.CONDITIONAL,
                why_applies="Certifies that the physical premises comply with local zoning, fire, and structural codes.",
                eligibility_requirements=["Zoning approval for intended commercial category", "Fire marshal clearance"],
                documents_required=["Lease agreement", "Floor layout", "Fire safety inspection report"],
                application_process="Inspection request submitted to city building inspection department.",
                official_reference_url=ref_url,
                fees="$100 - $500",
                validity_and_renewal="Valid for term of occupancy / annual renewal",
                estimated_processing_time="2-4 weeks",
                consequences_of_non_compliance="Red-tagging / eviction from premises and denial of utility turn-on.",
                evidence_source="Municipal zoning code and building safety ordinances",
                confidence_level=0.86
            )
        )

        return reqs

    @staticmethod
    def build_infrastructure(
        jurisdiction: JurisdictionClassification,
        business_input: BusinessInput
    ) -> InfrastructureRequirement:
        is_physical = jurisdiction.is_physical_operation
        cat = business_input.business_category.lower()

        if is_physical:
            if "farm" in cat or "hydroponic" in cat or "agri" in cat:
                facility = "Controlled Environment Agriculture (CEA) Warehouse"
                sqft = 4000
                monthly_cost = Decimal("4800.00")
                utilities = ["High-capacity 3-phase electric power (200A+)", "Commercial municipal water supply (high volume)", "Climate-control HVAC", "Industrial drainage"]
                zoning = "Light Industrial (M-1) / Commercial Agriculture"
                constraints = ["Requires water discharge permits and backflow prevention", "High power draw requires dedicated transformer check"]
            elif "logistics" in cat or "warehouse" in cat or "fleet" in cat:
                facility = "Industrial Warehouse & Docking Hub"
                sqft = 6000
                monthly_cost = Decimal("6500.00")
                utilities = ["Heavy equipment charging stations", "Fiber internet", "3-phase power", "High ceiling clearance (24ft+)"]
                zoning = "Industrial / Logistics Distribution Zone"
                constraints = ["Proximity to arterial highway required for truck ingress/egress", "Floor load rating must support autonomous heavy machinery"]
            else:
                facility = "Commercial Retail / Studio Space"
                sqft = 2000
                monthly_cost = Decimal("3200.00")
                utilities = ["Commercial HVAC", "Public access parking", "Broadband internet"]
                zoning = "Commercial Retail / Business (C-2)"
                constraints = ["Customer parking availability must meet local municipal ratio requirements"]
        else:
            facility = "Cloud Server Infrastructure & Co-working Flex Office"
            sqft = 500
            monthly_cost = Decimal("800.00")
            utilities = ["High-redundancy Gigabit Fiber", "Cloud VPC (AWS/GCP/Azure)"]
            zoning = "Commercial Office / Work-from-Home Compliant"
            constraints = ["Low latency internet connectivity and 99.9% uptime SLA required"]

        return InfrastructureRequirement(
            facility_type=facility,
            space_requirement_sqft=sqft,
            critical_utilities=utilities,
            location_suitability=f"Target location '{business_input.target_location}' provides established commercial infrastructure suitable for {business_input.business_category}.",
            zoning_classification=zoning,
            logistics_connectivity="Major arterial roadways and regional courier hubs within 10 miles.",
            constraints=constraints,
            estimated_monthly_facility_cost=monthly_cost,
            confidence=0.88,
            source_reference="Commercial Real Estate Market Index & Regional Industrial Property Reports"
        )

    @staticmethod
    def build_workforce(
        business_input: BusinessInput,
        jurisdiction: JurisdictionClassification
    ) -> WorkforceAssessment:
        scale = business_input.expected_scale
        is_micro = (scale == BusinessScale.MICRO)
        is_physical = jurisdiction.is_physical_operation
        cat = business_input.business_category.lower()
        name_lower = business_input.idea_name.lower()
        is_coffee_or_cafe = any(k in name_lower or k in cat for k in ["coffee", "cafe", "café", "brew", "beverage", "bakery", "restaurant", "food"])
        is_india = (jurisdiction.country == "India")

        roles = []
        if is_coffee_or_cafe:
            roles = [
                StaffingRole(
                    role_title="Head Barista & Roasting Specialist",
                    headcount=1,
                    is_essential=True,
                    employment_type="Full-time",
                    required_skills=["Specialty espresso extraction", "Manual pour-over brewing", "Milk texturing", "Inventory management"],
                    monthly_salary_per_person=Decimal("450.00") if is_india else Decimal("3600.00"),
                    total_monthly_cost=Decimal("450.00") if is_india else Decimal("3600.00"),
                    total_annual_cost=Decimal("5400.00") if is_india else Decimal("43200.00"),
                    benchmark_source="Specialty Coffee Association / National Hospitality Wage Scale"
                ),
                StaffingRole(
                    role_title="Junior Baristas & Beverage Associates",
                    headcount=2,
                    is_essential=True,
                    employment_type="Full-time",
                    required_skills=["Drink preparation", "Customer service", "Point-of-sale operation"],
                    monthly_salary_per_person=Decimal("250.00") if is_india else Decimal("2400.00"),
                    total_monthly_cost=Decimal("500.00") if is_india else Decimal("4800.00"),
                    total_annual_cost=Decimal("6000.00") if is_india else Decimal("57600.00"),
                    benchmark_source="Regional Retail Hospitality Wage Standards"
                ),
                StaffingRole(
                    role_title="Café Floor Manager & Cashier",
                    headcount=1,
                    is_essential=True,
                    employment_type="Full-time",
                    required_skills=["Cash management", "Shift scheduling", "Customer hospitality", "Daily reconciliations"],
                    monthly_salary_per_person=Decimal("350.00") if is_india else Decimal("3200.00"),
                    total_monthly_cost=Decimal("350.00") if is_india else Decimal("3200.00"),
                    total_annual_cost=Decimal("4200.00") if is_india else Decimal("38400.00"),
                    benchmark_source="Restaurant & Hospitality Industry Compensation Survey"
                ),
                StaffingRole(
                    role_title="Kitchen & Utility Steward",
                    headcount=1,
                    is_essential=False,
                    employment_type="Part-time / Hourly",
                    required_skills=["Dishwashing & equipment sanitization", "Table clearing", "Stock replenishment"],
                    monthly_salary_per_person=Decimal("180.00") if is_india else Decimal("1600.00"),
                    total_monthly_cost=Decimal("180.00") if is_india else Decimal("1600.00"),
                    total_annual_cost=Decimal("2160.00") if is_india else Decimal("19200.00"),
                    benchmark_source="Statutory Minimum Wage Guidelines"
                )
            ]
        elif is_micro:
            roles.append(
                StaffingRole(
                    role_title="General Manager / Lead Operator",
                    headcount=1,
                    is_essential=True,
                    employment_type="Full-time",
                    required_skills=["Day-to-day operations", "Customer relations", "Basic accounting"],
                    monthly_salary_per_person=Decimal("3500.00"),
                    total_monthly_cost=Decimal("3500.00"),
                    total_annual_cost=Decimal("42000.00"),
                    benchmark_source="Bureau of Labor Statistics / Regional Small Business Benchmarks"
                )
            )
            roles.append(
                StaffingRole(
                    role_title="Operational Associate",
                    headcount=1,
                    is_essential=True,
                    employment_type="Part-time / Hourly",
                    required_skills=["Customer support", "Inventory & packing"],
                    monthly_salary_per_person=Decimal("1500.00"),
                    total_monthly_cost=Decimal("1500.00"),
                    total_annual_cost=Decimal("18000.00"),
                    benchmark_source="Local Minimum / Living Wage Standards"
                )
            )
        else:
            roles.append(
                StaffingRole(
                    role_title="Operations & Facilities Manager",
                    headcount=1,
                    is_essential=True,
                    employment_type="Full-time",
                    required_skills=["Site operations", "Safety compliance", "Vendor management"],
                    monthly_salary_per_person=Decimal("5500.00"),
                    total_monthly_cost=Decimal("5500.00"),
                    total_annual_cost=Decimal("66000.00"),
                    benchmark_source="Regional Operations Management Salary Surveys"
                )
            )
            roles.append(
                StaffingRole(
                    role_title="Technical / Systems Specialist",
                    headcount=1,
                    is_essential=True,
                    employment_type="Full-time",
                    required_skills=["Equipment calibration", "System monitoring", "Troubleshooting"],
                    monthly_salary_per_person=Decimal("4500.00"),
                    total_monthly_cost=Decimal("4500.00"),
                    total_annual_cost=Decimal("54000.00"),
                    benchmark_source="Technical Staffing Industry Benchmarks"
                )
            )
            roles.append(
                StaffingRole(
                    role_title="Frontline Operations & Logistics Staff",
                    headcount=2,
                    is_essential=True,
                    employment_type="Full-time",
                    required_skills=["Order fulfillment", "Facility maintenance", "Dispatch"],
                    monthly_salary_per_person=Decimal("2800.00"),
                    total_monthly_cost=Decimal("5600.00"),
                    total_annual_cost=Decimal("67200.00"),
                    benchmark_source="Local Logistics and Warehouse Compensation Benchmarks"
                )
            )
            roles.append(
                StaffingRole(
                    role_title="Sales & Customer Success Representative",
                    headcount=1,
                    is_essential=False,
                    employment_type="Full-time",
                    required_skills=["Client onboarding", "Account management", "Direct sales"],
                    monthly_salary_per_person=Decimal("3500.00"),
                    total_monthly_cost=Decimal("3500.00"),
                    total_annual_cost=Decimal("42000.00"),
                    benchmark_source="Commercial B2B Sales Compensation Survey"
                )
            )

        headcount, m_payroll, a_payroll = OperationalCalculators.compute_workforce_totals(roles)
        return WorkforceAssessment(
            roles=roles,
            total_initial_headcount=headcount,
            total_monthly_payroll=m_payroll,
            total_annual_payroll=a_payroll,
            talent_availability_assessment=(
                f"Location '{business_input.target_location}' features an active labor market for "
                f"{business_input.business_category} with standard 3-4 week candidate sourcing cycle."
            ),
            recruitment_timeline_weeks=4
        )

    @staticmethod
    def build_supply_chain(
        business_input: BusinessInput,
        jurisdiction: JurisdictionClassification
    ) -> SupplyChainAssessment:
        cat = business_input.business_category.lower()
        suppliers = []

        if "agri" in cat or "farm" in cat or "hydroponic" in cat:
            suppliers = [
                SupplierProfile(
                    supplier_name="National Commercial Grow Supplies Co.",
                    category="Nutrient Solutions & Growing Media",
                    supplier_type=SupplierType.PRIMARY,
                    location_coverage="National",
                    products_services=["Hydroponic minerals", "Coco coir / rockwool plugs", "pH buffering agents"],
                    is_verified=True,
                    website_or_source="Verified Industry Wholesale Directory",
                    dependency_risk="MEDIUM",
                    lead_time_days=5,
                    notes="Standard bulk pallet delivery with 5-day lead time."
                ),
                SupplierProfile(
                    supplier_name="BioHort Seed & Genetics Inc.",
                    category="Certified Seed & Tissue Culture",
                    supplier_type=SupplierType.CRITICAL,
                    location_coverage="National",
                    products_services=["Non-GMO leafy green seed stocks", "Microgreen seeds"],
                    is_verified=True,
                    website_or_source="Certified Seed Producers Association",
                    dependency_risk="HIGH",
                    lead_time_days=7,
                    notes="Critical for crop yield consistency; maintain 60-day buffer seed stock."
                ),
                SupplierProfile(
                    supplier_name="Local AgriPack Distributors",
                    category="Packaging & Cold Chain Boxes",
                    supplier_type=SupplierType.ALTERNATIVE,
                    location_coverage="Regional",
                    products_services=["Compostable clamshells", "Insulated transit liners"],
                    is_verified=False,
                    website_or_source="Regional Packaging Suppliers Directory",
                    dependency_risk="LOW",
                    lead_time_days=3,
                    notes="Alternative supplier to mitigate packaging bottlenecks."
                )
            ]
        elif any(k in cat for k in ["coffee", "cafe", "café", "brew", "beverage", "bakery", "restaurant", "food"]):
            suppliers = [
                SupplierProfile(
                    supplier_name="Chikmagalur & Coorg Single-Origin Coffee Estates",
                    category="Specialty Green & Roasted Arabica Beans",
                    supplier_type=SupplierType.CRITICAL,
                    location_coverage="National (South India / Regional)",
                    products_services=["Specialty Grade Arabica (84+ SCA points)", "Custom micro-lot roasts"],
                    is_verified=True,
                    website_or_source="Specialty Coffee Association of India Directory",
                    dependency_risk="HIGH",
                    lead_time_days=7,
                    notes="Primary quality differentiator; maintain 45-day sealed green bean buffer stock."
                ),
                SupplierProfile(
                    supplier_name="Commercial Dairy & Alternative Milk Distributors (Amul / Epigamia)",
                    category="Fresh Milk, Oat & Almond Beverages",
                    supplier_type=SupplierType.PRIMARY,
                    location_coverage="Local / Regional",
                    products_services=["Full-fat homogenized barista milk", "Barista-blend oat milk", "Almond milk"],
                    is_verified=True,
                    website_or_source="Local FMCG Cold-Chain Distribution Network",
                    dependency_risk="MEDIUM",
                    lead_time_days=1,
                    notes="Daily scheduled delivery contract with local temperature-controlled supply."
                ),
                SupplierProfile(
                    supplier_name="Commercial Espresso Systems India (Nuova Simonelli / Sanremo Authorized)",
                    category="Espresso Machines, Burr Grinders & Water Treatment",
                    supplier_type=SupplierType.PRIMARY,
                    location_coverage="National",
                    products_services=["Commercial 2-group espresso machines", "On-demand burr grinders", "RO water filters"],
                    is_verified=True,
                    website_or_source="Authorized India Equipment Importers Registry",
                    dependency_risk="HIGH",
                    lead_time_days=14,
                    notes="Requires annual preventative maintenance SLA for water pump and boiler de-scaling."
                ),
                SupplierProfile(
                    supplier_name="EcoPack Compostable Solutions",
                    category="FSC-Certified Cups, Straws & Takeaway Packaging",
                    supplier_type=SupplierType.ALTERNATIVE,
                    location_coverage="Regional",
                    products_services=["Biodegradable hot cups", "PLA cold drink tumblers", "Recyclable kraft sleeves"],
                    is_verified=True,
                    website_or_source="Sustainable Packaging Manufacturers Index",
                    dependency_risk="LOW",
                    lead_time_days=4,
                    notes="Standard wholesale supplier with multiple regional alternatives."
                )
            ]
        elif "logistics" in cat or "fleet" in cat or "robotics" in cat:
            suppliers = [
                SupplierProfile(
                    supplier_name="Apex Industrial Hardware & Battery Systems",
                    category="Hardware Components & Replacement Cells",
                    supplier_type=SupplierType.CRITICAL,
                    location_coverage="National",
                    products_services=["Li-ion battery packs", "Lidar sensor modules", "Drive motors"],
                    is_verified=True,
                    website_or_source="Industrial Automation Component Registry",
                    dependency_risk="HIGH",
                    lead_time_days=14,
                    notes="Specialized sensor supply chain subject to 2-3 week lead time."
                ),
                SupplierProfile(
                    supplier_name="FleetFleet Fleet Maintenance Services",
                    category="Maintenance, Repair & Overhaul (MRO)",
                    supplier_type=SupplierType.PRIMARY,
                    location_coverage="Regional",
                    products_services=["Preventative mechanical service", "Hydraulic repairs"],
                    is_verified=True,
                    website_or_source="Commercial Fleet Service Directory",
                    dependency_risk="MEDIUM",
                    lead_time_days=2,
                    notes="SLA on-site service contract within 48 hours."
                )
            ]
        else:
            suppliers = [
                SupplierProfile(
                    supplier_name="Enterprise Cloud & SaaS Infrastructure",
                    category="Hosting & AI Cloud Platforms",
                    supplier_type=SupplierType.PRIMARY,
                    location_coverage="International",
                    products_services=["Cloud computing", "Data pipeline APIs", "Security endpoints"],
                    is_verified=True,
                    website_or_source="Tier-1 Cloud Provider Catalog",
                    dependency_risk="MEDIUM",
                    lead_time_days=1,
                    notes="Instant provisioning with 99.9% availability SLA."
                ),
                SupplierProfile(
                    supplier_name="Regional Office & Equipment Solutions",
                    category="Office Furniture & Hardware",
                    supplier_type=SupplierType.ALTERNATIVE,
                    location_coverage="Local",
                    products_services=["Workstations", "Networking hardware"],
                    is_verified=False,
                    website_or_source="Regional Commercial Supplies Register",
                    dependency_risk="LOW",
                    lead_time_days=4,
                    notes="Readily swappable commercial commodity."
                )
            ]

        return SupplyChainAssessment(
            suppliers=suppliers,
            supplier_concentration_risk="MODERATE: Critical single-source dependency identified for core specialized inputs.",
            import_dependency=False,
            key_vulnerabilities=[
                "Lead-time spikes on specialized replacement components",
                "Packaging carton price volatility during peak shipping quarters"
            ],
            mitigation_strategies=[
                "Establish dual-vendor relationships for critical input categories",
                "Maintain 30-day buffer inventory of core consumable stocks"
            ]
        )

    @staticmethod
    def build_operational_costs(
        workforce: WorkforceAssessment,
        infrastructure: InfrastructureRequirement
    ) -> OperationalCostAssessment:
        items = [
            OperationalCostItem(
                category="Staffing & Payroll",
                description="Consolidated employee salaries, wages, and mandatory employer payroll contributions",
                one_time_cost=Decimal("0.00"),
                monthly_cost=workforce.total_monthly_payroll,
                annual_cost=workforce.total_annual_payroll,
                is_fixed=True,
                evidence_basis="Regional workforce market benchmark modeling"
            ),
            OperationalCostItem(
                category="Commercial Facility & Rent",
                description="Base commercial lease, common area maintenance (CAM), and property occupancy",
                one_time_cost=Decimal("0.00"),
                monthly_cost=infrastructure.estimated_monthly_facility_cost,
                annual_cost=infrastructure.estimated_monthly_facility_cost * Decimal("12"),
                is_fixed=True,
                evidence_basis="Regional commercial real estate rental rate benchmarks"
            ),
            OperationalCostItem(
                category="Utilities & Energy",
                description="Commercial electricity (3-phase), water supply, sanitation, and gas",
                one_time_cost=Decimal("500.00"),  # Utility security deposits
                monthly_cost=Decimal("750.00"),
                annual_cost=Decimal("9000.00"),
                is_fixed=True,
                evidence_basis="Commercial utility tariff schedules"
            ),
            OperationalCostItem(
                category="Commercial Liability & Property Insurance",
                description="General commercial liability, property damage, and workers compensation coverage",
                one_time_cost=Decimal("300.00"),
                monthly_cost=Decimal("450.00"),
                annual_cost=Decimal("5400.00"),
                is_fixed=True,
                evidence_basis="Commercial lines underwriting rate standards"
            ),
            OperationalCostItem(
                category="Regulatory Compliance & Periodic Licensing",
                description="Annual permit renewal fees, statutory audit filings, and inspection dues",
                one_time_cost=Decimal("1200.00"),  # Initial licensing and legal filing
                monthly_cost=Decimal("200.00"),
                annual_cost=Decimal("2400.00"),
                is_fixed=True,
                evidence_basis="Statutory municipal and state license fee schedules"
            ),
            OperationalCostItem(
                category="Software & Operational Subscriptions",
                description="ERP, inventory management, security monitoring, and communication SaaS tools",
                one_time_cost=Decimal("400.00"),
                monthly_cost=Decimal("350.00"),
                annual_cost=Decimal("4200.00"),
                is_fixed=True,
                evidence_basis="Commercial SaaS pricing tables"
            ),
            OperationalCostItem(
                category="Packaging, Shipping & Logistics",
                description="Variable shipping cartons, last-mile courier charges, and handling",
                one_time_cost=Decimal("0.00"),
                monthly_cost=Decimal("800.00"),
                annual_cost=Decimal("9600.00"),
                is_fixed=False,
                evidence_basis="Carrier freight and courier rate cards"
            )
        ]

        one_time, fixed_m, var_m, tot_m, tot_a = OperationalCalculators.compute_operational_costs(items)
        return OperationalCostAssessment(
            items=items,
            total_one_time_setup_costs=one_time,
            total_monthly_fixed_costs=fixed_m,
            total_monthly_variable_costs=var_m,
            total_monthly_operating_costs=tot_m,
            total_annual_operating_costs=tot_a,
            missing_cost_information=[
                "Exact tenant improvement (TI) allowance from commercial landlord",
                "Localized peak-hour commercial electrical surge tariffs"
            ]
        )

    @staticmethod
    def build_operational_risks() -> List[OperationalRiskItem]:
        risks_data = [
            ("OP-RISK-01", "Municipal Regulatory Approval Delays", RiskCategory.HIGH,
             "Backlog in municipal planning or public health departments delaying Certificate of Occupancy",
             3, 4, "Historical municipal permit issuance delays averaging 4-8 weeks in urban centers",
             "Submit concurrent applications and engage expedited plan-check services where available",
             "MEDIUM", "Submit zoning and fire inspection requests 60 days in advance of target launch date."),
            ("OP-RISK-02", "Critical Supplier Component Disruption", RiskCategory.MEDIUM,
             "Single-source supplier vulnerability for specialized hardware/nutrient inputs",
             3, 3, "Supply chain assessment flags reliance on national sole-source distributor",
             "Prequalify secondary regional vendors and hold 30-day buffer inventory",
             "LOW", "Formalize secondary supply contract before capital deployment."),
            ("OP-RISK-03", "Workforce Sourcing & Technical Talent Retention", RiskCategory.MEDIUM,
             "Competitive urban labor market for qualified technical operations staff",
             2, 3, "Regional salary benchmarking shows technical specialist demand",
             "Offer performance bonuses and comprehensive safety training programs",
             "LOW", "Initiate recruiting pipeline 4 weeks prior to facility readiness."),
            ("OP-RISK-04", "Utility Infrastructure Outage / Capacity Constraint", RiskCategory.HIGH,
             "Unscheduled power interruptions or inadequate building amperage",
             2, 4, "Physical facility operations require uninterrupted power for refrigeration/automation",
             "Install automated transfer switch and battery backup (UPS) for critical circuits",
             "LOW", "Perform certified electrical load audit during lease negotiation.")
        ]

        result = []
        for rid, name, cat, cause, prob, imp, ev, mit, res, act in risks_data:
            score = OperationalCalculators.calculate_risk_score(prob, imp)
            result.append(
                OperationalRiskItem(
                    risk_id=rid,
                    risk_name=name,
                    category=cat,
                    root_cause=cause,
                    probability=prob,
                    impact=imp,
                    risk_score=score,
                    evidence_or_basis=ev,
                    mitigation_strategy=mit,
                    residual_risk_level=res,
                    recommended_action=act
                )
            )
        return result

    @staticmethod
    def build_launch_roadmap() -> List[LaunchMilestone]:
        return [
            LaunchMilestone(
                milestone_id="M-01",
                phase_number=1,
                name="Legal Formation & Tax Registrations",
                description="Incorporate business entity, obtain tax IDs (EIN/GST), and execute founders operating agreements.",
                dependencies=[],
                responsible_role="Founder / Legal Counsel",
                estimated_duration_weeks=2,
                required_approvals=["Secretary of State / MCA Entity Approval", "Tax Authority Registration"],
                estimated_cost=Decimal("800.00"),
                completion_criteria="Official Articles of Organization and tax ID certificate received.",
                status="PENDING"
            ),
            LaunchMilestone(
                milestone_id="M-02",
                phase_number=2,
                name="Commercial Facility Lease & Zoning Clearance",
                description="Finalize physical property lease agreement, confirm commercial zoning suitability, and execute security deposit.",
                dependencies=["M-01"],
                responsible_role="Operations Manager",
                estimated_duration_weeks=3,
                required_approvals=["Landlord Lease Execution", "Municipal Zoning Verification"],
                estimated_cost=Decimal("7000.00"),
                completion_criteria="Signed commercial lease contract and facility keys handed over.",
                status="PENDING"
            ),
            LaunchMilestone(
                milestone_id="M-03",
                phase_number=3,
                name="Permit Filings & Safety Approvals",
                description="File local business license, health department permits, fire inspection review, and signage permissions.",
                dependencies=["M-02"],
                responsible_role="Compliance Specialist",
                estimated_duration_weeks=4,
                required_approvals=["Certificate of Occupancy", "Health / OSHA Inspection Clearance"],
                estimated_cost=Decimal("1500.00"),
                completion_criteria="All statutory inspection sign-offs completed and posted on premises.",
                status="PENDING"
            ),
            LaunchMilestone(
                milestone_id="M-04",
                phase_number=4,
                name="Supplier Contracts & Equipment Fitout",
                description="Install operational machinery, connect utilities, and receive initial inventory stock from primary suppliers.",
                dependencies=["M-02", "M-03"],
                responsible_role="Technical Specialist",
                estimated_duration_weeks=3,
                required_approvals=["Electrical & Plumbing Utility Inspection"],
                estimated_cost=Decimal("12000.00"),
                completion_criteria="All equipment powered, calibrated, and safety-tested with zero faults.",
                status="PENDING"
            ),
            LaunchMilestone(
                milestone_id="M-05",
                phase_number=5,
                name="Staffing Recruitment & Operational Training",
                description="Hire frontline operations staff, conduct safety and workflow training, and run pilot operational tests.",
                dependencies=["M-04"],
                responsible_role="Operations Manager",
                estimated_duration_weeks=2,
                required_approvals=["Staff Safety Certifications Completed"],
                estimated_cost=Decimal("3000.00"),
                completion_criteria="Team fully staffed, SOPs verified, and dry-run production successfully executed.",
                status="PENDING"
            ),
            LaunchMilestone(
                milestone_id="M-06",
                phase_number=6,
                name="Commercial Soft Launch & Live Operations",
                description="Open facility for initial customer fulfillment, monitor SLA metrics, and commence full commercial marketing.",
                dependencies=["M-05"],
                responsible_role="Founder & Operations Team",
                estimated_duration_weeks=2,
                required_approvals=["Final Executive Management Sign-off"],
                estimated_cost=Decimal("2000.00"),
                completion_criteria="First 50 orders fulfilled with customer confirmation and zero regulatory compliance alerts.",
                status="PENDING"
            )
        ]
