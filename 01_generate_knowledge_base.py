# Databricks notebook source
# MAGIC %md
# MAGIC # 1. Generate Knowledge Base
# MAGIC Creates a chunked knowledge base of field service/restoration documents for the agent's RAG retrieval.
# MAGIC
# MAGIC **Run this first.** No dependencies.

# COMMAND ----------

# MAGIC %pip install databricks-vectorsearch
# MAGIC %restart_python

# COMMAND ----------

CATALOG = "serverless_stable_1dpktm_catalog"
SCHEMA = "field_service_agent"

spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{SCHEMA}")

# COMMAND ----------

knowledge_base = [
    # --- Restoration Protocols ---
    {
        "doc_id": "RP-001", "category": "Restoration Protocols",
        "title": "Water Damage Mitigation — Category 1 (Clean Water)",
        "content": (
            "Category 1 water damage involves water from a clean source such as a broken supply line or overflowing sink. "
            "Mitigation must begin within 24 hours to prevent microbial amplification. The protocol requires: (1) Identify and stop the water source. "
            "(2) Extract standing water using truck-mounted or portable extractors. (3) Deploy air movers at a ratio of 1 per 10-16 sq ft of affected area. "
            "(4) Place LGR dehumidifiers to maintain relative humidity below 40%. (5) Document moisture readings with a pin-type or pinless moisture meter "
            "at 12-hour intervals. Drying is considered complete when materials reach their dry standard — typically 12-15% for wood framing and <1% for concrete. "
            "All readings must be recorded in the project's daily drying log and uploaded to the job management system within 4 hours of collection."
        ),
    },
    {
        "doc_id": "RP-002", "category": "Restoration Protocols",
        "title": "Water Damage Mitigation — Category 3 (Black Water)",
        "content": (
            "Category 3 water damage involves grossly contaminated water from sewage, rising flood water, or ground surface water. "
            "All porous materials contacted by Category 3 water must be removed and disposed of, including drywall (cut 24 inches above the flood line), "
            "carpet, pad, and insulation. Non-porous surfaces must be cleaned and treated with an EPA-registered antimicrobial. "
            "Workers must wear full PPE including Tyvek suits, N95 respirators, nitrile gloves, and rubber boots. "
            "Air scrubbers with HEPA filtration must run continuously during the remediation process. "
            "Containment barriers (6-mil poly sheeting) must be erected to isolate affected areas from unaffected spaces. "
            "Post-remediation clearance testing by a third-party IEP is required before reconstruction can begin."
        ),
    },
    {
        "doc_id": "RP-003", "category": "Restoration Protocols",
        "title": "Fire Restoration — Smoke and Soot Removal",
        "content": (
            "Fire restoration begins with a thorough assessment of smoke and soot damage. Protein-based residues from kitchen fires require "
            "alkaline cleaning agents, while synthetic soot from plastics requires solvent-based cleaners. The cleaning sequence is: "
            "(1) HEPA-vacuum all surfaces to remove loose soot. (2) Dry-sponge walls and ceilings with chemical sponges. "
            "(3) Wet-clean with appropriate detergent solution. (4) Apply odor counteractant or sealant primer (e.g., Kilz or BIN shellac-based). "
            "For heavy smoke, thermal fogging or ozone treatment may be necessary, but ozone generators must never operate in occupied spaces. "
            "All HVAC ductwork must be professionally cleaned and filters replaced. Contents cleaning follows the same assess-clean-verify cycle. "
            "Pack-out documentation must include itemized inventory with pre-loss condition and photographs."
        ),
    },
    {
        "doc_id": "RP-004", "category": "Restoration Protocols",
        "title": "Mold Remediation — IICRC S520 Protocol",
        "content": (
            "Mold remediation follows the IICRC S520 standard. Condition 1 (normal ecology) requires no remediation. "
            "Condition 2 (settled spores, no active growth) requires HEPA vacuuming and damp wiping. "
            "Condition 3 (active growth) requires full containment, negative air pressure, and removal of affected materials. "
            "Containment specifications: 6-mil poly sheeting with taped seams, negative air machine exhausting outside the containment at 500 CFM minimum. "
            "Workers must wear a minimum of N95 respirators (P100 for Stachybotrys exposure), Tyvek suits, and nitrile gloves. "
            "Post-remediation verification requires visual inspection (no visible mold), moisture readings below normal thresholds, "
            "and clearance air sampling by a qualified IEP showing spore counts at or below outdoor baseline levels."
        ),
    },
    {
        "doc_id": "RP-005", "category": "Restoration Protocols",
        "title": "Storm Damage Assessment and Tarping",
        "content": (
            "Storm damage response begins with a safety assessment of structural integrity. Do not enter structures with visible roof collapse, "
            "leaning walls, or active electrical hazards. Emergency tarping uses a minimum of 6-mil poly sheeting or heavy-duty woven tarps. "
            "Tarps must extend at least 4 feet past the damaged area on all sides and be secured with 2x4 furring strips screwed through the tarp "
            "into the roof deck — never use nails as they create additional penetration points. "
            "Board-up specifications: 1/2-inch or thicker plywood cut to overlap window/door frames by 4 inches on each side, "
            "secured with 3-inch tapcon screws at 12-inch intervals. All board-up and tarp installations must be photographed and documented "
            "with dimensions in the scope of work. Trees resting on structures must not be cut without structural engineering assessment."
        ),
    },
    {
        "doc_id": "RP-006", "category": "Restoration Protocols",
        "title": "Asbestos Awareness in Pre-1985 Structures",
        "content": (
            "Any structure built before 1985 must be assumed to contain asbestos-containing materials (ACMs) until testing proves otherwise. "
            "Common ACMs include popcorn ceilings, vinyl floor tiles (9x9 inch), pipe insulation, transite siding, and vermiculite insulation. "
            "NESHAP regulations require that suspect materials be sampled and tested by an accredited lab before any disturbance. "
            "If ACMs are confirmed, only licensed abatement contractors may perform removal. First Onsite field crews must stop work immediately "
            "if suspect materials are discovered during demolition and notify the project manager. "
            "The area must be cordoned off and an IH consultant engaged for sampling. Violation of NESHAP can result in fines up to $75,000 per day."
        ),
    },
    {
        "doc_id": "RP-007", "category": "Restoration Protocols",
        "title": "Document Drying and Contents Recovery",
        "content": (
            "Water-damaged documents require immediate stabilization. Wet paper begins microbial growth within 48 hours. "
            "For small volumes (under 1 cubic foot), air drying on non-stick drying racks in a dehumidified environment is effective. "
            "For large volumes, freeze-drying (lyophilization) is the preferred method — documents are frozen at -20F within 6 hours of loss "
            "and sent to a vacuum freeze-dry facility. Documents must be interleaved with freezer paper before boxing. "
            "Electronics with water exposure require specialized cleaning by a certified electronics restoration technician. "
            "All contents must be inventoried on a pack-out form with item description, pre-loss condition (1-4 scale), "
            "and photograph before removal from the property. The customer must sign the pack-out authorization form before any contents leave the site."
        ),
    },
    {
        "doc_id": "RP-008", "category": "Restoration Protocols",
        "title": "Biohazard and Trauma Scene Cleanup",
        "content": (
            "Biohazard cleanup (OSHA Bloodborne Pathogen Standard 29 CFR 1910.1030) requires specialized protocols. "
            "All technicians must have current BBP training and Hepatitis B vaccination. "
            "PPE requirements: double nitrile gloves, Tyvek suit with hood, full-face respirator with P100 cartridges, boot covers. "
            "Contaminated porous materials (carpet, pad, drywall, wood) must be removed and disposed of as regulated medical waste. "
            "Non-porous surfaces are cleaned with hospital-grade disinfectant (minimum tuberculocidal), followed by application of "
            "an enzyme-based cleaner to break down proteins. All waste must be placed in red biohazard bags, double-bagged, "
            "and transported by a licensed medical waste hauler. Clearance is achieved by ATP bioluminescence testing — "
            "readings must be below 250 RLU on all treated surfaces."
        ),
    },
    # --- Safety & Compliance ---
    {
        "doc_id": "SC-001", "category": "Safety & Compliance",
        "title": "Personal Protective Equipment (PPE) Requirements",
        "content": (
            "All field personnel must wear minimum PPE on every job site: hard hat (ANSI Z89.1 Type I), "
            "safety glasses (ANSI Z87.1), steel-toe boots (ASTM F2413), high-visibility vest (ANSI/ISEA 107 Class 2), and cut-resistant gloves. "
            "Additional PPE is required based on hazard assessment: N95 respirators for dust/mold exposure, "
            "P100 respirators for lead/asbestos, full-face supplied-air for confined spaces, "
            "chemical-resistant suits for sewage/biohazard, fall protection harness for work above 6 feet. "
            "PPE must be inspected before each use and replaced if damaged. "
            "Respiratory protection requires medical clearance and annual fit testing per OSHA 29 CFR 1910.134. "
            "PPE violations result in immediate removal from the job site and mandatory retraining."
        ),
    },
    {
        "doc_id": "SC-002", "category": "Safety & Compliance",
        "title": "Confined Space Entry Procedures",
        "content": (
            "Confined space entry follows OSHA 29 CFR 1910.146. A confined space has limited entry/egress, is not designed for continuous occupancy, "
            "and has potential for hazardous atmosphere. Before entry: (1) Complete the Confined Space Entry Permit. "
            "(2) Test atmosphere with a 4-gas monitor for O2 (19.5-23.5%), LEL (<10%), CO (<25 ppm), and H2S (<10 ppm). "
            "(3) Continuous ventilation must be established using a mechanical blower. (4) Assign an attendant who maintains visual/voice contact. "
            "(5) Rescue plan must be in place — either non-entry rescue (tripod/retrieval system) or entry rescue with trained team. "
            "The entry permit must list all entrants, the attendant, the entry supervisor, and the atmospheric readings. "
            "If any atmospheric reading goes out of range, all entrants must immediately exit."
        ),
    },
    {
        "doc_id": "SC-003", "category": "Safety & Compliance",
        "title": "Fall Protection Standards",
        "content": (
            "Fall protection is required for all work at heights of 6 feet or more per OSHA 29 CFR 1926.501. "
            "Primary methods: guardrail systems (42 inches top rail, 21 inches mid rail), personal fall arrest systems (PFAS), or safety nets. "
            "PFAS components: full-body harness (ANSI Z359.11), self-retracting lifeline or shock-absorbing lanyard, and anchorage point rated for 5,000 lbs per worker. "
            "Ladder safety: maintain 3-point contact at all times, extend ladder 3 feet above landing, 4:1 ratio for angle. "
            "Roof work requires a written fall protection plan when conventional systems are infeasible. "
            "All personnel working at heights must complete fall protection training annually and demonstrate competency in harness inspection and donning."
        ),
    },
    {
        "doc_id": "SC-004", "category": "Safety & Compliance",
        "title": "Electrical Safety and Lockout/Tagout",
        "content": (
            "Electrical hazards are assessed before work begins on any water-damaged or fire-damaged structure. "
            "Only qualified electricians may work on energized circuits. The building's main disconnect must be identified during the initial walkthrough. "
            "Lockout/Tagout (LOTO) per OSHA 29 CFR 1910.147: (1) Notify affected employees. (2) Shut down equipment. "
            "(3) Isolate energy sources. (4) Apply lock and tag. (5) Verify zero energy state with a voltage tester. "
            "Each worker applies their own lock — no one may remove another person's lock. "
            "GFCIs (Ground Fault Circuit Interrupters) are required on all temporary power sources and extension cords used in wet environments. "
            "Damaged cords must be removed from service immediately. Arc flash PPE is required for work on panels rated above 240V."
        ),
    },
    {
        "doc_id": "SC-005", "category": "Safety & Compliance",
        "title": "Hazardous Materials Communication (HazCom)",
        "content": (
            "OSHA's Hazard Communication Standard (29 CFR 1910.1200) requires all chemical products on-site to have current Safety Data Sheets (SDS). "
            "The SDS binder (or digital access via mobile app) must be available at all times. "
            "All containers must be labeled with product identity, hazard warnings, and manufacturer information. "
            "Chemicals commonly used in restoration: antimicrobials (quaternary ammonium, hydrogen peroxide-based), "
            "sealant primers (solvent-based — ventilation required), odor counteractants (hydroxyl generators, thermal fog solutions). "
            "Mixing chemicals is prohibited unless specifically directed by the SDS. "
            "Spill response kits must be on-site when using hazardous materials. Disposal follows local and federal EPA guidelines."
        ),
    },
    {
        "doc_id": "SC-006", "category": "Safety & Compliance",
        "title": "Daily Job Site Safety Briefings",
        "content": (
            "A Job Hazard Analysis (JHA) and tailgate safety briefing must be conducted at the start of every work day and whenever conditions change. "
            "The JHA documents: job tasks, associated hazards, and control measures. Topics must include: "
            "today's scope of work, specific hazards (electrical, fall, chemical, biological), PPE requirements, emergency procedures, "
            "and location of first aid kit, fire extinguisher, and AED. "
            "All attendees must sign the JHA form. Subcontractors must participate and comply with First Onsite safety requirements. "
            "Near-miss incidents must be reported within 2 hours using the company's safety reporting app. "
            "Any injury, no matter how minor, requires immediate reporting and completion of an incident report."
        ),
    },
    # --- Insurance & Claims ---
    {
        "doc_id": "IC-001", "category": "Insurance & Claims",
        "title": "Scope of Loss Documentation Standards",
        "content": (
            "Accurate scope of loss documentation is critical for insurance claim approval. Every affected room must be photographed "
            "from at least 4 angles (each wall) plus ceiling and floor. Use a wide-angle lens for full-room shots and close-ups for specific damage. "
            "Moisture readings must be documented on a floor plan/sketch with readings at each measurement point. "
            "The scope of loss must include: property address, date of loss, cause of loss, affected areas with dimensions (LxWxH), "
            "materials affected (type, quantity), equipment deployed (type, quantity, duration), and labor hours. "
            "All line items must follow Xactimate pricing standards. Supplements must be submitted within 5 business days of discovery "
            "with supporting photographs and justification narrative."
        ),
    },
    {
        "doc_id": "IC-002", "category": "Insurance & Claims",
        "title": "Working with Insurance Adjusters",
        "content": (
            "Field teams must maintain professional, collaborative relationships with insurance adjusters. "
            "Key protocols: (1) Notify the adjuster before beginning any non-emergency work. (2) Provide the adjuster access to the job site "
            "during normal business hours. (3) Document all communications in writing (email preferred). "
            "(4) When disagreements arise on scope, request an on-site meeting rather than email disputes. "
            "(5) Never discuss policy coverage or limits with the insured — that is between the insured and their carrier. "
            "(6) Provide the adjuster with daily progress reports including photos, moisture readings, and equipment logs. "
            "Emergency mitigation (water extraction, tarping, board-up) may proceed without adjuster pre-approval under most policies, "
            "but the adjuster must be notified within 24 hours."
        ),
    },
    {
        "doc_id": "IC-003", "category": "Insurance & Claims",
        "title": "Xactimate Estimating Best Practices",
        "content": (
            "All estimates must be prepared in Xactimate using current price lists for the loss location. "
            "Sketch the floor plan accurately — dimension discrepancies are the most common reason for estimate disputes. "
            "Use the correct category codes: WTR for water damage, FIRE for fire/smoke, MOLD for mold remediation, GENL for general reconstruction. "
            "Line item descriptions must be specific: 'R&R drywall - 1/2 inch - hung, taped, floated, textured, primed, and painted (2 coats)' "
            "not just 'Replace drywall.' Include overhead (10%) and profit (10%) on all contractor-performed work. "
            "Labor minimums and trip charges must be documented per Xactimate guidelines. "
            "The estimate must match the scope of loss documentation — every line item should trace back to a photograph or measurement."
        ),
    },
    {
        "doc_id": "IC-004", "category": "Insurance & Claims",
        "title": "Subrogation Documentation Requirements",
        "content": (
            "When a third party may be responsible for the loss (e.g., upstairs neighbor's pipe burst, manufacturer defect), "
            "subrogation documentation must be collected. Preserve evidence: photograph the source of loss before any repairs, "
            "retain failed components (e.g., burst pipe section, defective appliance) in labeled, sealed bags. "
            "Document the chain of custody for all physical evidence. Witness statements should be collected at the scene if possible. "
            "Note serial numbers and model numbers of any equipment involved. "
            "Do not dispose of or repair the source of loss without written authorization from the insurance carrier's subrogation department. "
            "All subrogation-related documentation must be flagged in the job management system with a 'SUBROGATION' tag."
        ),
    },
    {
        "doc_id": "IC-005", "category": "Insurance & Claims",
        "title": "Certificate of Completion and Final Walkthrough",
        "content": (
            "Upon project completion, a final walkthrough with the property owner is mandatory. "
            "The walkthrough checklist includes: all contracted work completed to specification, all areas cleaned and debris removed, "
            "equipment removed and accounted for, moisture readings confirm dry standard, paint touch-ups complete, "
            "hardware and fixtures reinstalled and functional. "
            "The property owner signs the Certificate of Completion acknowledging satisfaction. "
            "Any punch-list items must be documented with agreed timelines for completion. "
            "Final photographs must capture all completed work from the same angles as the initial damage photos. "
            "The job file must be closed within 5 business days of the Certificate of Completion with all documentation uploaded."
        ),
    },
    # --- Project Management ---
    {
        "doc_id": "PM-001", "category": "Project Management",
        "title": "Job Setup and Kickoff Procedures",
        "content": (
            "Every new job requires a formal kickoff within 4 hours of assignment. The kickoff includes: "
            "(1) Review the work authorization and scope with the project manager. (2) Verify insurance carrier requirements and any program-specific protocols. "
            "(3) Assign crew lead and crew members based on certifications and skill requirements. "
            "(4) Create the job in the management system with correct job type, carrier, and TPA information. "
            "(5) Schedule the initial site visit and communicate ETA to the property owner. "
            "(6) Confirm equipment availability and schedule delivery. "
            "The crew lead is responsible for the initial walkthrough documentation, JHA, and first-day progress report. "
            "Any scope changes discovered during the initial walkthrough must be communicated to the project manager within 2 hours."
        ),
    },
    {
        "doc_id": "PM-002", "category": "Project Management",
        "title": "Daily Progress Reporting Requirements",
        "content": (
            "Daily progress reports (DPRs) must be submitted by 6:00 PM local time for every active job. "
            "The DPR includes: date, job number, crew members on-site (with arrival/departure times), work performed, "
            "moisture readings (if applicable), equipment status, materials used, photographs (minimum 5 per day), "
            "and any issues or delays encountered. "
            "The report must note any conversations with the property owner, adjuster, or other stakeholders. "
            "DPRs are the primary defense against claim disputes — incomplete or missing DPRs put the company at financial risk. "
            "The project manager reviews DPRs daily and flags any deviations from the approved scope. "
            "Three consecutive missing DPRs result in a performance review for the crew lead."
        ),
    },
    {
        "doc_id": "PM-003", "category": "Project Management",
        "title": "Subcontractor Management and Coordination",
        "content": (
            "Subcontractors must be pre-approved and carry minimum insurance coverage: $1M general liability, $1M auto, "
            "and workers compensation per statutory requirements. A current Certificate of Insurance (COI) must be on file before any work begins. "
            "Subcontractors receive a written scope of work and must acknowledge First Onsite safety requirements in writing. "
            "Quality inspections of subcontractor work must be performed at rough-in and final stages. "
            "Payment terms: subcontractors submit invoices upon completion, payment is Net 30 from invoice date. "
            "Back-charges for deficient work must be documented with photographs and communicated within 48 hours. "
            "First Onsite maintains a vendor scorecard for all subcontractors based on quality, timeliness, and safety compliance."
        ),
    },
    {
        "doc_id": "PM-004", "category": "Project Management",
        "title": "Change Order and Supplement Process",
        "content": (
            "Any work beyond the original approved scope requires a Change Order. The process is: "
            "(1) Identify the additional work needed and document with photos and measurements. "
            "(2) Prepare a supplement estimate in Xactimate with clear line items. "
            "(3) Submit to the project manager for internal review. "
            "(4) Once approved internally, submit to the insurance adjuster with supporting documentation. "
            "(5) Do not begin additional work until written approval is received from the carrier, unless it qualifies as emergency mitigation. "
            "Change orders must include: reason for the change, impact on timeline, cost difference, and updated scope narrative. "
            "Verbal approvals from adjusters must be followed up with email confirmation within 24 hours."
        ),
    },
    {
        "doc_id": "PM-005", "category": "Project Management",
        "title": "Large Loss Coordination (Events > $500K)",
        "content": (
            "Large loss events require elevated coordination. A dedicated Large Loss Manager is assigned within 2 hours of qualification. "
            "The response includes: (1) Mobilize a multi-crew response team within 4 hours. (2) Establish an on-site command post with dedicated communication. "
            "(3) Daily coordination calls with the carrier's large loss adjuster. (4) Weekly progress reports with updated timeline and budget tracking. "
            "(5) Dedicated project controls including earned value analysis and resource leveling. "
            "Equipment planning for large losses uses pre-staged disaster response trailers with standardized loadouts. "
            "Staffing may include mutual aid from other First Onsite branches — travel, lodging, and per diem must be pre-approved. "
            "Critical path items must be identified and tracked on a Gantt chart updated weekly."
        ),
    },
    # --- Equipment & Materials ---
    {
        "doc_id": "EM-001", "category": "Equipment & Materials",
        "title": "Drying Equipment Specifications and Placement",
        "content": (
            "Air Movers: Centrifugal fan type, minimum 3,200 CFM. Place at 45-degree angle to the wall, spaced 10-16 feet apart. "
            "Aim along the longest wall to create a vortex drying pattern. Use 1 air mover per 10-16 sq ft of floor area. "
            "LGR Dehumidifiers: Low Grain Refrigerant type, minimum 100 pints/day capacity. Size at 1 dehumidifier per 1,000-1,200 sq ft. "
            "Place centrally with clear airflow path to intake and exhaust. Drain lines should run to a sump, drain, or collection tank. "
            "Monitor grain depression — target is 30+ grains per pound below baseline. "
            "Desiccant dehumidifiers are preferred for large commercial losses or when temperatures fall below 65F. "
            "All equipment must be asset-tagged and tracked in the equipment management system with deployment and return dates."
        ),
    },
    {
        "doc_id": "EM-002", "category": "Equipment & Materials",
        "title": "Air Scrubbers and Negative Air Machines",
        "content": (
            "Air scrubbers use HEPA filtration (99.97% efficiency at 0.3 microns) to remove airborne particulates. "
            "Applications: mold remediation, fire/smoke jobs, lead/asbestos abatement, dust suppression during demolition. "
            "For negative air containment: calculate the required air changes per hour (ACH). Mold remediation requires a minimum of 4 ACH. "
            "ACH = (CFM x 60) / Room Volume (cubic feet). Size machines accordingly. "
            "Exhaust ducting (12-inch flex duct) must be routed outside the containment to a window or exterior wall. "
            "Pre-filters extend HEPA filter life — change pre-filters daily in heavy dust/soot conditions. "
            "HEPA filters should be replaced when the pressure differential gauge indicates 2.0 inches of water column. "
            "Log filter changes and ACH calculations in the containment documentation."
        ),
    },
    {
        "doc_id": "EM-003", "category": "Equipment & Materials",
        "title": "Moisture Measurement Instruments",
        "content": (
            "Pin-type moisture meters (Delmhorst, Tramex): Measure moisture content (MC%) by electrical resistance between two pins. "
            "Accurate for wood (dry standard: 12-15% MC). Must correct for species and temperature using the meter's built-in adjustment. "
            "Pinless (non-invasive) meters: Use electromagnetic wave technology to scan materials without penetration. "
            "Useful for finished surfaces (hardwood floors, painted walls) and for scanning large areas quickly. "
            "Thermo-hygrometers: Measure temperature and relative humidity (RH). Place in affected and unaffected areas to compare. "
            "Target RH for drying: below 40%. "
            "Infrared cameras detect temperature differentials that indicate moisture behind walls. "
            "Calibrate all meters per manufacturer specifications at the start of every job. "
            "Document all readings on the moisture mapping form with specific grid locations and dates."
        ),
    },
    {
        "doc_id": "EM-004", "category": "Equipment & Materials",
        "title": "Antimicrobial and Cleaning Chemical Selection",
        "content": (
            "Antimicrobial selection depends on the application: "
            "Quaternary ammonium compounds (quats): General-purpose antimicrobial for Category 1-2 water damage. Low toxicity, low odor. "
            "Hydrogen peroxide-based (e.g., Concrobium, Benefect): Effective against mold on porous and non-porous surfaces. "
            "Botanical-based (thymol): EPA-registered, low VOC, suitable for occupied spaces and sensitive populations. "
            "Chlorine dioxide: For severe contamination and odor control. Requires ventilation and respiratory protection. "
            "Apply antimicrobials per manufacturer dilution ratios — more concentrated is not more effective and may damage surfaces. "
            "Allow proper dwell time (typically 10 minutes) before wiping or rinsing. "
            "Never mix cleaning chemicals. Document all products used (product name, EPA registration number, dilution ratio) in the job log."
        ),
    },
    {
        "doc_id": "EM-005", "category": "Equipment & Materials",
        "title": "Containment Materials and Construction",
        "content": (
            "Standard containment uses 6-mil fire-retardant poly sheeting. Seams must overlap by 12 inches and be sealed with poly tape. "
            "Layer system: first layer sealed to ceiling/floor/walls with tape, second layer as a flap for entry/exit (zipper door or slit entry). "
            "Support structures: Use spring-loaded poly poles (Zipwall) or 2x4 framing for permanent containment. "
            "Floor containment: 6-mil poly on the floor, sealed to walls, with ram board or Masonite over high-traffic paths. "
            "Critical barriers (between occupied and unoccupied spaces) must have negative air pressure verified with a manometer. "
            "Target pressure differential: -0.02 inches of water column. "
            "Decontamination chamber: Required for Category 3 water and biohazard jobs — consists of a clean room, "
            "a shower/rinse station, and an equipment staging area. All containment materials are treated as waste upon removal."
        ),
    },
]

# COMMAND ----------

from pyspark.sql.types import StructType, StructField, StringType

schema = StructType([
    StructField("doc_id", StringType(), False),
    StructField("category", StringType(), False),
    StructField("title", StringType(), False),
    StructField("content", StringType(), False),
])

df = spark.createDataFrame(knowledge_base, schema=schema)
df.write.mode("overwrite").saveAsTable(f"{CATALOG}.{SCHEMA}.knowledge_base")

print(f"Wrote {df.count()} documents to {CATALOG}.{SCHEMA}.knowledge_base")
display(df.groupBy("category").count().orderBy("category"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Vector Search Index

# COMMAND ----------

from databricks.vector_search.client import VectorSearchClient

vsc = VectorSearchClient()

VS_ENDPOINT = "field-service-vs-endpoint"
INDEX_NAME = f"{CATALOG}.{SCHEMA}.knowledge_base_index"
SOURCE_TABLE = f"{CATALOG}.{SCHEMA}.knowledge_base"

# Enable Change Data Feed on source table (required for Delta Sync)
spark.sql(f"ALTER TABLE {SOURCE_TABLE} SET TBLPROPERTIES (delta.enableChangeDataFeed = true)")

# Create or recreate the index
try:
    vsc.get_index(endpoint_name=VS_ENDPOINT, index_name=INDEX_NAME)
    print(f"Index {INDEX_NAME} already exists — deleting to recreate...")
    vsc.delete_index(endpoint_name=VS_ENDPOINT, index_name=INDEX_NAME)
    import time; time.sleep(5)
except Exception:
    pass

vsc.create_delta_sync_index(
    endpoint_name=VS_ENDPOINT,
    index_name=INDEX_NAME,
    source_table_name=SOURCE_TABLE,
    pipeline_type="TRIGGERED",
    primary_key="doc_id",
    embedding_source_column="content",
    embedding_model_endpoint_name="databricks-gte-large-en",
    columns_to_sync=["doc_id", "category", "title", "content"],
)

print(f"Created vector search index: {INDEX_NAME}")
print(f"Endpoint: {VS_ENDPOINT}")

# COMMAND ----------

# Wait for index to sync
import time

index = vsc.get_index(endpoint_name=VS_ENDPOINT, index_name=INDEX_NAME)
while not index.describe().get("status", {}).get("ready", False):
    print("Index syncing...")
    time.sleep(10)
    index = vsc.get_index(endpoint_name=VS_ENDPOINT, index_name=INDEX_NAME)

print("Index is ready.")
print(index.describe())
