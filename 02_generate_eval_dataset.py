# Databricks notebook source
# MAGIC %md
# MAGIC # 2. Generate Evaluation Dataset
# MAGIC Creates question/context/expected-answer triples across all knowledge categories.
# MAGIC
# MAGIC **Run after:** Notebook 01

# COMMAND ----------

CATALOG = "serverless_stable_1dpktm_catalog"
SCHEMA = "field_service_agent"

# COMMAND ----------

eval_questions = [
    # --- Restoration Protocols ---
    {
        "question_id": "Q-001",
        "category": "Restoration Protocols",
        "question": "What is the proper drying equipment ratio for a water-damaged room?",
        "relevant_doc_ids": "RP-001,EM-001",
        "expected_facts": "1 air mover per 10-16 sq ft; LGR dehumidifiers at 1 per 1,000-1,200 sq ft; maintain RH below 40%; target 30+ grains depression",
    },
    {
        "question_id": "Q-002",
        "category": "Restoration Protocols",
        "question": "What materials must be removed in a Category 3 water loss?",
        "relevant_doc_ids": "RP-002",
        "expected_facts": "All porous materials: drywall cut 24 inches above flood line, carpet, pad, insulation; non-porous surfaces cleaned with EPA-registered antimicrobial",
    },
    {
        "question_id": "Q-003",
        "category": "Restoration Protocols",
        "question": "How do you determine if mold remediation requires full containment?",
        "relevant_doc_ids": "RP-004",
        "expected_facts": "IICRC S520 standard; Condition 3 (active growth) requires full containment with negative air pressure; 6-mil poly sheeting; negative air at 500 CFM minimum",
    },
    {
        "question_id": "Q-004",
        "category": "Restoration Protocols",
        "question": "What is the cleaning sequence for smoke and soot damage?",
        "relevant_doc_ids": "RP-003",
        "expected_facts": "HEPA vacuum; dry sponge with chemical sponges; wet clean with detergent; apply sealant primer; HVAC ductwork must be professionally cleaned",
    },
    {
        "question_id": "Q-005",
        "category": "Restoration Protocols",
        "question": "What are the protocols for emergency roof tarping after storm damage?",
        "relevant_doc_ids": "RP-005",
        "expected_facts": "6-mil poly or heavy-duty woven tarp; extend 4 feet past damage; secure with 2x4 furring strips and screws (never nails); photograph and document",
    },
    {
        "question_id": "Q-006",
        "category": "Restoration Protocols",
        "question": "When should field crews stop work due to suspected asbestos?",
        "relevant_doc_ids": "RP-006",
        "expected_facts": "Pre-1985 structures must be assumed to contain ACMs; stop work immediately if suspect materials discovered; notify PM; cordon area; engage IH consultant",
    },
    {
        "question_id": "Q-007",
        "category": "Restoration Protocols",
        "question": "What is the preferred method for salvaging large volumes of water-damaged documents?",
        "relevant_doc_ids": "RP-007",
        "expected_facts": "Freeze-drying (lyophilization); freeze at -20F within 6 hours; interleave with freezer paper; all contents inventoried with photographs",
    },
    {
        "question_id": "Q-008",
        "category": "Restoration Protocols",
        "question": "What PPE and clearance testing is required for biohazard cleanup?",
        "relevant_doc_ids": "RP-008",
        "expected_facts": "Double nitrile gloves, Tyvek suit with hood, full-face P100 respirator, boot covers; ATP bioluminescence testing below 250 RLU for clearance",
    },
    # --- Safety & Compliance ---
    {
        "question_id": "Q-009",
        "category": "Safety & Compliance",
        "question": "What are the minimum PPE requirements for every job site?",
        "relevant_doc_ids": "SC-001",
        "expected_facts": "Hard hat (ANSI Z89.1), safety glasses (ANSI Z87.1), steel-toe boots (ASTM F2413), high-vis vest (Class 2), cut-resistant gloves",
    },
    {
        "question_id": "Q-010",
        "category": "Safety & Compliance",
        "question": "What atmospheric testing is required before confined space entry?",
        "relevant_doc_ids": "SC-002",
        "expected_facts": "4-gas monitor: O2 (19.5-23.5%), LEL (<10%), CO (<25 ppm), H2S (<10 ppm); continuous ventilation; attendant required",
    },
    {
        "question_id": "Q-011",
        "category": "Safety & Compliance",
        "question": "At what height is fall protection required and what are the options?",
        "relevant_doc_ids": "SC-003",
        "expected_facts": "6 feet or more; guardrail systems (42 inch top rail), PFAS with 5,000 lb anchorage, or safety nets; annual training required",
    },
    {
        "question_id": "Q-012",
        "category": "Safety & Compliance",
        "question": "What is the lockout/tagout procedure for electrical isolation?",
        "relevant_doc_ids": "SC-004",
        "expected_facts": "Notify employees; shut down; isolate energy; apply lock and tag; verify zero energy with voltage tester; each worker applies own lock",
    },
    {
        "question_id": "Q-013",
        "category": "Safety & Compliance",
        "question": "What must be included in a daily Job Hazard Analysis?",
        "relevant_doc_ids": "SC-006",
        "expected_facts": "Job tasks, hazards, control measures; PPE requirements; emergency procedures; location of first aid/fire extinguisher/AED; all attendees sign",
    },
    {
        "question_id": "Q-014",
        "category": "Safety & Compliance",
        "question": "What are the SDS requirements for chemicals used on restoration job sites?",
        "relevant_doc_ids": "SC-005",
        "expected_facts": "SDS binder or digital access available at all times; all containers labeled; mixing chemicals prohibited unless directed by SDS; spill kits required",
    },
    # --- Insurance & Claims ---
    {
        "question_id": "Q-015",
        "category": "Insurance & Claims",
        "question": "What photography standards are required for scope of loss documentation?",
        "relevant_doc_ids": "IC-001",
        "expected_facts": "Minimum 4 angles per room (each wall) plus ceiling and floor; wide-angle for full room; close-ups for damage; moisture readings on floor plan",
    },
    {
        "question_id": "Q-016",
        "category": "Insurance & Claims",
        "question": "When can emergency mitigation proceed without adjuster pre-approval?",
        "relevant_doc_ids": "IC-002",
        "expected_facts": "Water extraction, tarping, board-up qualify as emergency mitigation under most policies; adjuster must be notified within 24 hours",
    },
    {
        "question_id": "Q-017",
        "category": "Insurance & Claims",
        "question": "What are the Xactimate estimating requirements for line item descriptions?",
        "relevant_doc_ids": "IC-003",
        "expected_facts": "Specific descriptions required; correct category codes (WTR, FIRE, MOLD, GENL); include O&P at 10% each; every line item must trace to a photo or measurement",
    },
    {
        "question_id": "Q-018",
        "category": "Insurance & Claims",
        "question": "What evidence must be preserved for potential subrogation claims?",
        "relevant_doc_ids": "IC-004",
        "expected_facts": "Photograph source of loss before repair; retain failed components in labeled sealed bags; document chain of custody; witness statements; serial/model numbers",
    },
    {
        "question_id": "Q-019",
        "category": "Insurance & Claims",
        "question": "What is required during a final walkthrough before project closeout?",
        "relevant_doc_ids": "IC-005",
        "expected_facts": "All work complete to specification; areas cleaned; equipment removed; moisture at dry standard; Certificate of Completion signed by property owner",
    },
    # --- Project Management ---
    {
        "question_id": "Q-020",
        "category": "Project Management",
        "question": "What must happen within 4 hours of a new job assignment?",
        "relevant_doc_ids": "PM-001",
        "expected_facts": "Formal kickoff; review work authorization; verify carrier requirements; assign crew; create job in management system; schedule initial site visit",
    },
    {
        "question_id": "Q-021",
        "category": "Project Management",
        "question": "What are the daily progress report requirements?",
        "relevant_doc_ids": "PM-002",
        "expected_facts": "Submit by 6 PM; include date, crew members, work performed, moisture readings, equipment status, materials, minimum 5 photos; three missing DPRs triggers performance review",
    },
    {
        "question_id": "Q-022",
        "category": "Project Management",
        "question": "What insurance coverage must subcontractors carry?",
        "relevant_doc_ids": "PM-003",
        "expected_facts": "$1M general liability, $1M auto, workers compensation per statutory requirements; COI on file before work begins",
    },
    {
        "question_id": "Q-023",
        "category": "Project Management",
        "question": "What is the change order process when additional work is discovered?",
        "relevant_doc_ids": "PM-004",
        "expected_facts": "Document with photos/measurements; prepare Xactimate supplement; internal PM review; submit to adjuster; no work until written carrier approval (except emergency)",
    },
    {
        "question_id": "Q-024",
        "category": "Project Management",
        "question": "What coordination is required for large loss events over $500K?",
        "relevant_doc_ids": "PM-005",
        "expected_facts": "Dedicated Large Loss Manager within 2 hours; multi-crew mobilization in 4 hours; on-site command post; daily carrier calls; weekly Gantt chart updates",
    },
    # --- Equipment & Materials ---
    {
        "question_id": "Q-025",
        "category": "Equipment & Materials",
        "question": "How should air movers be positioned for optimal drying?",
        "relevant_doc_ids": "EM-001",
        "expected_facts": "45-degree angle to wall; spaced 10-16 feet apart; aim along longest wall for vortex pattern; minimum 3,200 CFM centrifugal type",
    },
    {
        "question_id": "Q-026",
        "category": "Equipment & Materials",
        "question": "How do you calculate the number of air scrubbers needed for mold containment?",
        "relevant_doc_ids": "EM-002",
        "expected_facts": "Calculate ACH (air changes per hour); mold requires minimum 4 ACH; formula: ACH = (CFM x 60) / Room Volume; exhaust ducting routed outside containment",
    },
    {
        "question_id": "Q-027",
        "category": "Equipment & Materials",
        "question": "What are the different types of moisture meters and when to use each?",
        "relevant_doc_ids": "EM-003",
        "expected_facts": "Pin-type for wood MC% (dry standard 12-15%); pinless for finished surfaces; thermo-hygrometers for RH (target below 40%); IR cameras for behind-wall detection",
    },
    {
        "question_id": "Q-028",
        "category": "Equipment & Materials",
        "question": "Which antimicrobial product types are appropriate for occupied spaces?",
        "relevant_doc_ids": "EM-004",
        "expected_facts": "Botanical-based (thymol): EPA-registered, low VOC, suitable for occupied spaces; hydrogen peroxide-based also effective; never mix chemicals",
    },
    {
        "question_id": "Q-029",
        "category": "Equipment & Materials",
        "question": "What are the specifications for building a containment barrier?",
        "relevant_doc_ids": "EM-005",
        "expected_facts": "6-mil fire-retardant poly; 12-inch seam overlap sealed with tape; negative air verified with manometer at -0.02 inches water column; Zipwall or 2x4 framing",
    },
    {
        "question_id": "Q-030",
        "category": "Equipment & Materials",
        "question": "When should desiccant dehumidifiers be used instead of LGR units?",
        "relevant_doc_ids": "EM-001",
        "expected_facts": "Large commercial losses or when temperatures fall below 65F; LGR units require warmer temperatures for optimal performance",
    },
]

# COMMAND ----------

from pyspark.sql.types import StructType, StructField, StringType

schema = StructType([
    StructField("question_id", StringType(), False),
    StructField("category", StringType(), False),
    StructField("question", StringType(), False),
    StructField("relevant_doc_ids", StringType(), False),
    StructField("expected_facts", StringType(), False),
])

df = spark.createDataFrame(eval_questions, schema=schema)
df.write.mode("overwrite").saveAsTable(f"{CATALOG}.{SCHEMA}.eval_questions")

print(f"Wrote {df.count()} evaluation questions to {CATALOG}.{SCHEMA}.eval_questions")
display(df.groupBy("category").count().orderBy("category"))
