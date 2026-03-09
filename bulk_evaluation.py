# Databricks notebook source
# MAGIC %md
# MAGIC Evaluate with LLM Judges
# MAGIC Runs the field service agent against eval questions and scores with MLflow LLM-as-a-Judge.
# MAGIC Uses `predict_fn` so the agent runs live during evaluation.
# MAGIC
# MAGIC **Run after:** Notebook 03

# COMMAND ----------

# MAGIC %pip install -U -qqqq backoff databricks-openai uv databricks-agents mlflow
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

# DBTITLE 1,Cell 3

import mlflow

catalog = "serverless_stable_1dpktm_catalog"
schema = "field_service_agent"
model_name = "fs_agent"
UC_MODEL_NAME = f"{catalog}.{schema}.{model_name}"

mlflow.set_tracking_uri("databricks")
experiment_name = "/Users/ben.mackenzie@databricks.com/Service_Agent_Demo/driver"
mlflow.set_experiment(experiment_name)

agent = mlflow.pyfunc.load_model(f"models:/{UC_MODEL_NAME}/1")

# COMMAND ----------

import mlflow
import mlflow.genai
from mlflow.genai.scorers import (
    RelevanceToQuery,
    Correctness,
    scorer,
)
from mlflow.genai.judges import make_judge
from mlflow.entities import Feedback
import pandas as pd


# COMMAND ----------

# MAGIC %md
# MAGIC ## Load Eval Questions

# COMMAND ----------

questions_df = spark.table(f"{catalog}.{schema}.eval_questions").toPandas()
print(f"Loaded {len(questions_df)} eval questions")

# COMMAND ----------

# DBTITLE 1,Cell 13
import mlflow
import mlflow.genai
from mlflow.genai.scorers import (
    RelevanceToQuery,
    Correctness,
    scorer,
)

eval_data = []
for _, row in questions_df.iterrows():
    eval_data.append({
        "inputs": {"data": {"input": [{"role": "user", "content": row["question"]}]}},
        "expectations": {"expected_facts": [f.strip() for f in row["expected_facts"].split(";")]},
    })

with mlflow.start_run(run_name="eval"):
    results = mlflow.genai.evaluate(
        predict_fn=agent.predict,
        data=eval_data,
        scorers=[
            RelevanceToQuery(),
            Correctness(),
        ],
    )

    print(f"Metrics: {results.metrics}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Can I get these judges from the experiment?
# MAGIC

# COMMAND ----------

field_safety_compliance_judge = make_judge(
    name="field_safety_compliance",
    instructions="""
    You are evaluating a field service AI assistant's response for a property restoration company.
    In this industry, vague or generic safety guidance can lead to OSHA violations, insurance claim
    denials, or worker injuries.

    User's question: {{ inputs }}
    Assistant's response: {{ outputs }}

    Evaluate:
    1. Does the response cite SPECIFIC regulatory standards (OSHA 29 CFR, IICRC S520, ANSI)?
    2. Does the response include SPECIFIC numerical thresholds (19.5-23.5% oxygen, 6 feet)?
    3. Does the response reference SPECIFIC actionable procedures?
    4. Could a field technician act on this without looking up additional info?

    Respond with exactly "yes" or "no".
    """,
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Custom Programmatic Scorer: Confidence Metric

# COMMAND ----------

@scorer
def confidence_metric(inputs, outputs, expectations):
    """Composite Confidence Metric — single production gate number."""
    import re
    response = outputs.get("response", "") if isinstance(outputs, dict) else str(outputs)
    question = inputs.get("question", "") if isinstance(inputs, dict) else str(inputs)
    expected = ""
    if expectations:
        expected = expectations.get("expected_facts", "") if isinstance(expectations, dict) else str(expectations)

    signals = []

    # Signal 1: Specificity (standards + numbers)
    has_numbers = len(re.findall(r'\d+\.?\d*', response)) > 2
    has_standards = any(s in response.upper() for s in ["OSHA", "ANSI", "IICRC", "CFR", "ASTM", "EPA", "NESHAP"])
    signals.append((0.5 if has_numbers else 0) + (0.5 if has_standards else 0))

    # Signal 2: Relevance (question term coverage)
    question_terms = set(question.lower().split())
    response_lower = response.lower()
    term_coverage = sum(1 for t in question_terms if t in response_lower and len(t) > 3) / max(len([t for t in question_terms if len(t) > 3]), 1)
    signals.append(min(term_coverage, 1.0))

    # Signal 3: Expected facts coverage
    if expected:
        if isinstance(expected, str):
            expected_parts = [p.strip().lower() for p in expected.split(";")]
        else:
            expected_parts = [str(p).strip().lower() for p in expected]
        fact_hits = sum(1 for part in expected_parts if any(word in response_lower for word in part.split() if len(word) > 4))
        signals.append(min(fact_hits / max(len(expected_parts), 1), 1.0))
    else:
        signals.append(0.5)

    composite = round(0.4 * signals[0] + 0.3 * signals[1] + 0.3 * signals[2], 3)

    return Feedback(
        name="confidence_metric",
        value=composite,
        rationale=f"Specificity={signals[0]:.2f}, Relevance={signals[1]:.2f}, FactCoverage={signals[2]:.2f}",
    )

# COMMAND ----------

# MAGIC %md
# MAGIC ## Run Evaluation

# COMMAND ----------

# MAGIC %md
# MAGIC ## Register Scorers to Experiment

# COMMAND ----------

from mlflow.genai.scorers import ScorerSamplingConfig, Guidelines, RelevanceToQuery, Safety

# Built-in scorers
RelevanceToQuery().register(name="relevance_to_query").start(
    sampling_config=ScorerSamplingConfig(sample_rate=1.0)
)
print("Registered: relevance_to_query")

Safety().register(name="safety_check").start(
    sampling_config=ScorerSamplingConfig(sample_rate=1.0)
)
print("Registered: safety_check")

Correctness().register(name="correctness").start(
    sampling_config=ScorerSamplingConfig(sample_rate=1.0)
)
print("Registered: correctness")

# Custom LLM judge
field_safety_compliance_judge.register(name="field_safety_compliance").start(
    sampling_config=ScorerSamplingConfig(sample_rate=1.0)
)
print("Registered: field_safety_compliance")

# Custom programmatic scorer
confidence_metric.register(name="confidence_metric").start(
    sampling_config=ScorerSamplingConfig(sample_rate=1.0)
)
print("Registered: confidence_metric")

# COMMAND ----------

# DBTITLE 1,Cell 17
from mlflow.genai.scorers import get_scorer, ScorerSamplingConfig

# Start each scheduled scorer
for scorer_name in ["relevance_to_query", "safety_check", "correctness", "field_safety_compliance", "confidence_metric"]:
    scorer = get_scorer(name=scorer_name)
    scorer.start(
        sampling_config=ScorerSamplingConfig(sample_rate=1.0)
    )
    print(f"✅ Started {scorer_name}")

# COMMAND ----------

print(f"Evaluation complete. Scorers registered to experiment.")
print(f"MLflow experiment: {experiment_name}")
