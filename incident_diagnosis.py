from dataclasses import dataclass, field
from typing import Callable, Dict, List, Any

@dataclass
class Fact:
    name: str
    value: Any

@dataclass
class InferenceResult:
    rule_name: str
    diagnosis: str
    severity: str
    priority: str
    confidence: float
    recommendation: str
    explanation: str

@dataclass
class Rule:
    name: str
    description: str
    condition: Callable[[Dict[str, Any]], bool]
    diagnosis: str
    severity: str
    priority: str
    confidence: float
    recommendation: str
    explanation_builder: Callable[[Dict[str, Any]], str]

    def evaluate(self, facts: Dict[str, Any]) -> InferenceResult | None:
        if self.condition(facts):
            return InferenceResult(
                rule_name=self.name,
                diagnosis=self.diagnosis,
                severity=self.severity,
                priority=self.priority,
                confidence=self.confidence,
                recommendation=self.recommendation,
                explanation=self.explanation_builder(facts),
            )
        return None

# CORE
class ExpertSystem:
    def __init__(self):
        self.rules: List[Rule] = []
        self.priority_order = {"P1": 4, "P2": 3, "P3": 2, "P4": 1}
        self.severity_order = {"critical": 4, "high": 3, "medium": 2, "low": 1}

    def add_rule(self, rule: Rule):
        self.rules.append(rule)

    def infer(self, facts: Dict[str, Any]) -> List[InferenceResult]:
        results = []
        for rule in self.rules:
            result = rule.evaluate(facts)
            if result:
                results.append(result)

        results.sort(
            key=lambda r: (
                self.priority_order.get(r.priority, 0),
                self.severity_order.get(r.severity, 0),
                r.confidence
            ),
            reverse=True
        )
        return results

    def explain(self, results: List[InferenceResult]) -> str:
        if not results:
            return "No expert rule was triggered. The incident could not be classified with the current knowledge base."

        lines = []
        lines.append("=== EXPERT SYSTEM DIAGNOSIS ===")
        top = results[0]

        lines.append(f"Main diagnosis: {top.diagnosis}")
        lines.append(f"Severity: {top.severity}")
        lines.append(f"Priority: {top.priority}")
        lines.append(f"Confidence: {top.confidence:.2f}")
        lines.append(f"Recommended action: {top.recommendation}")
        lines.append(f"Why: {top.explanation}")
        lines.append("")

        if len(results) > 1:
            lines.append("Other plausible hypotheses:")
            for idx, res in enumerate(results[1:], start=2):
                lines.append(
                    f"{idx}. {res.diagnosis} | Severity={res.severity} | "
                    f"Priority={res.priority} | Confidence={res.confidence:.2f}"
                )
                lines.append(f"   Explanation: {res.explanation}")

        return "\n".join(lines)


# UTILITY
def yes_no_to_bool(value: str) -> bool:
    return value.strip().lower() in {"yes", "y", "true", "1", "sim", "s"}


def ask_bool(question: str) -> bool:
    answer = input(question + " (yes/no): ")
    return yes_no_to_bool(answer)


def build_facts_interactively() -> Dict[str, Any]:
    print("\nEnter observed evidence for the incident.\n")

    facts = {
        "accuracy_drop": ask_bool("Did model accuracy drop?"),
        "latency_increase": ask_bool("Did latency increase significantly?"),
        "drift_detected": ask_bool("Was data drift detected?"),
        "input_error_rate_high": ask_bool("Is input data error rate high?"),
        "feature_store_failure": ask_bool("Was there a feature store failure?"),
        "recent_deploy": ask_bool("Was there a recent deployment?"),
        "cpu_saturation": ask_bool("Is CPU saturation high?"),
        "memory_pressure": ask_bool("Is memory pressure high?"),
        "external_api_failure": ask_bool("Is an external dependency failing?"),
        "class_imbalance_shift": ask_bool("Was a class distribution shift detected?"),
        "traffic_spike": ask_bool("Was there a traffic spike?"),
        "timeout_rate_high": ask_bool("Is timeout rate high?"),
    }
    return facts

# KNOWLEDGE BASE
def create_expert_system() -> ExpertSystem:
    system = ExpertSystem()

    system.add_rule(Rule(
        name="R1_Data_Drift",
        description="Accuracy drop together with drift is strong evidence of data drift.",
        condition=lambda f: f["accuracy_drop"] and f["drift_detected"] and not f["feature_store_failure"],
        diagnosis="Data drift affecting model performance",
        severity="high",
        priority="P1",
        confidence=0.93,
        recommendation=(
            "Inspect feature distributions, compare training and production data, "
            "evaluate retraining or recalibration."
        ),
        explanation_builder=lambda f: (
            "The system detected both accuracy degradation and drift signals, "
            "which strongly suggests the production data distribution moved away "
            "from the training distribution."
        )
    ))

    system.add_rule(Rule(
        name="R2_Deploy_Regression",
        description="Recent deploy plus degradation suggests deployment regression.",
        condition=lambda f: f["recent_deploy"] and (f["accuracy_drop"] or f["latency_increase"]),
        diagnosis="Regression introduced by recent deployment",
        severity="high",
        priority="P1",
        confidence=0.91,
        recommendation=(
            "Compare current and previous versions, inspect configuration and artifacts, "
            "and consider rollback if impact is confirmed."
        ),
        explanation_builder=lambda f: (
            "A recent deployment occurred close to the observed degradation, "
            "which is a classic pattern for release-induced regressions."
        )
    ))

    system.add_rule(Rule(
        name="R3_Infrastructure_Degradation",
        description="High latency, CPU and memory pressure indicate infra degradation.",
        condition=lambda f: f["latency_increase"] and f["cpu_saturation"] and f["memory_pressure"],
        diagnosis="Infrastructure degradation impacting inference service",
        severity="critical",
        priority="P1",
        confidence=0.95,
        recommendation=(
            "Scale compute resources, inspect autoscaling, check bottlenecks, "
            "review queue pressure and resource allocation."
        ),
        explanation_builder=lambda f: (
            "Latency increase combined with CPU saturation and memory pressure "
            "is highly consistent with infrastructure bottlenecks."
        )
    ))

    system.add_rule(Rule(
        name="R4_Feature_Pipeline_Failure",
        description="Feature store failure plus performance drop indicates feature pipeline issue.",
        condition=lambda f: f["feature_store_failure"] and (f["accuracy_drop"] or f["input_error_rate_high"]),
        diagnosis="Feature pipeline or feature store failure",
        severity="critical",
        priority="P1",
        confidence=0.97,
        recommendation=(
            "Validate feature store health, inspect feature freshness, verify schema consistency, "
            "and restore feature pipeline integrity."
        ),
        explanation_builder=lambda f: (
            "The presence of feature store failure together with performance degradation "
            "suggests the model may be receiving stale, missing, or corrupted features."
        )
    ))

    system.add_rule(Rule(
        name="R5_External_Dependency_Instability",
        description="External API failure with timeouts and latency suggests dependency instability.",
        condition=lambda f: f["external_api_failure"] and (f["latency_increase"] or f["timeout_rate_high"]),
        diagnosis="External dependency instability",
        severity="high",
        priority="P1",
        confidence=0.90,
        recommendation=(
            "Enable fallback strategies, cache responses where possible, "
            "monitor upstream SLA and isolate dependency impact."
        ),
        explanation_builder=lambda f: (
            "The system observed signs of failure in an external service along with "
            "latency or timeout symptoms, indicating upstream dependency instability."
        )
    ))

    system.add_rule(Rule(
        name="R6_Class_Distribution_Shift",
        description="Accuracy drop plus class imbalance change may indicate label distribution shift.",
        condition=lambda f: f["accuracy_drop"] and f["class_imbalance_shift"],
        diagnosis="Class distribution shift affecting decision thresholds",
        severity="medium",
        priority="P2",
        confidence=0.84,
        recommendation=(
            "Review label distribution, inspect threshold calibration, "
            "reassess evaluation metrics and retraining dataset composition."
        ),
        explanation_builder=lambda f: (
            "A shift in class distribution together with performance degradation "
            "suggests that the model may no longer be calibrated for the current population."
        )
    ))

    system.add_rule(Rule(
        name="R7_Traffic_Overload",
        description="Traffic spike plus latency and timeout suggests overload.",
        condition=lambda f: f["traffic_spike"] and f["latency_increase"] and f["timeout_rate_high"],
        diagnosis="Traffic overload causing service instability",
        severity="high",
        priority="P1",
        confidence=0.89,
        recommendation=(
            "Review rate limiting, scaling policies, queue behavior, and load balancing configuration."
        ),
        explanation_builder=lambda f: (
            "Traffic spike combined with latency and timeout increase is a strong indicator "
            "that the service is overloaded."
        )
    ))

    system.add_rule(Rule(
        name="R8_Input_Data_Quality_Issue",
        description="High input error rate and accuracy drop suggest data quality issue.",
        condition=lambda f: f["input_error_rate_high"] and f["accuracy_drop"],
        diagnosis="Input data quality issue",
        severity="high",
        priority="P2",
        confidence=0.88,
        recommendation=(
            "Inspect upstream data validation, schema checks, missing values, "
            "type mismatches, and malformed payload frequency."
        ),
        explanation_builder=lambda f: (
            "Poor input quality can directly degrade model performance, "
            "especially when malformed or inconsistent records reach inference."
        )
    ))

    system.add_rule(Rule(
        name="R9_Observability_Gap",
        description="No strong rule but symptoms exist, indicating observability gap.",
        condition=lambda f: (
            (f["accuracy_drop"] or f["latency_increase"] or f["timeout_rate_high"]) and
            not (
                (f["accuracy_drop"] and f["drift_detected"]) or
                (f["recent_deploy"] and (f["accuracy_drop"] or f["latency_increase"])) or
                (f["latency_increase"] and f["cpu_saturation"] and f["memory_pressure"]) or
                (f["feature_store_failure"] and (f["accuracy_drop"] or f["input_error_rate_high"])) or
                (f["external_api_failure"] and (f["latency_increase"] or f["timeout_rate_high"])) or
                (f["accuracy_drop"] and f["class_imbalance_shift"]) or
                (f["traffic_spike"] and f["latency_increase"] and f["timeout_rate_high"]) or
                (f["input_error_rate_high"] and f["accuracy_drop"])
            )
        ),
        diagnosis="Insufficient observability / ambiguous incident",
        severity="medium",
        priority="P3",
        confidence=0.65,
        recommendation=(
            "Increase monitoring coverage, add tracing, inspect logs and feature metrics, "
            "and collect additional evidence before action."
        ),
        explanation_builder=lambda f: (
            "Symptoms were detected, but the current evidence does not strongly support "
            "a more specific expert rule."
        )
    ))

    return system

# SCENARIOS
def run_test_cases(system: ExpertSystem):
    scenarios = {
        "Scenario 1 - Data Drift": {
            "accuracy_drop": True,
            "latency_increase": False,
            "drift_detected": True,
            "input_error_rate_high": False,
            "feature_store_failure": False,
            "recent_deploy": False,
            "cpu_saturation": False,
            "memory_pressure": False,
            "external_api_failure": False,
            "class_imbalance_shift": False,
            "traffic_spike": False,
            "timeout_rate_high": False,
        },
        "Scenario 2 - Deploy Regression": {
            "accuracy_drop": True,
            "latency_increase": True,
            "drift_detected": False,
            "input_error_rate_high": False,
            "feature_store_failure": False,
            "recent_deploy": True,
            "cpu_saturation": False,
            "memory_pressure": False,
            "external_api_failure": False,
            "class_imbalance_shift": False,
            "traffic_spike": False,
            "timeout_rate_high": False,
        },
        "Scenario 3 - Infrastructure Degradation": {
            "accuracy_drop": False,
            "latency_increase": True,
            "drift_detected": False,
            "input_error_rate_high": False,
            "feature_store_failure": False,
            "recent_deploy": False,
            "cpu_saturation": True,
            "memory_pressure": True,
            "external_api_failure": False,
            "class_imbalance_shift": False,
            "traffic_spike": False,
            "timeout_rate_high": True,
        },
        "Scenario 4 - External Dependency Failure": {
            "accuracy_drop": False,
            "latency_increase": True,
            "drift_detected": False,
            "input_error_rate_high": False,
            "feature_store_failure": False,
            "recent_deploy": False,
            "cpu_saturation": False,
            "memory_pressure": False,
            "external_api_failure": True,
            "class_imbalance_shift": False,
            "traffic_spike": False,
            "timeout_rate_high": True,
        },
        "Scenario 5 - Feature Pipeline Failure": {
            "accuracy_drop": True,
            "latency_increase": False,
            "drift_detected": False,
            "input_error_rate_high": True,
            "feature_store_failure": True,
            "recent_deploy": False,
            "cpu_saturation": False,
            "memory_pressure": False,
            "external_api_failure": False,
            "class_imbalance_shift": False,
            "traffic_spike": False,
            "timeout_rate_high": False,
        }
    }

    print("\n=== RUNNING PREDEFINED TEST CASES ===\n")
    for name, facts in scenarios.items():
        print(f"--- {name} ---")
        results = system.infer(facts)
        print(system.explain(results))
        print("\n" + "=" * 70 + "\n")

# MAIN
def main():
    system = create_expert_system()

    while True:
        print("===================================================")
        print(" Expert System - ML Production Incident Diagnosis")
        print("===================================================")
        print("1. Run interactive diagnosis")
        print("2. Run predefined test cases")
        print("3. Exit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            facts = build_facts_interactively()
            results = system.infer(facts)
            print()
            print(system.explain(results))
            print()

        elif choice == "2":
            run_test_cases(system)

        elif choice == "3":
            print("Exiting...")
            break

        else:
            print("Invalid option. Try again.\n")


if __name__ == "__main__":
    main()
