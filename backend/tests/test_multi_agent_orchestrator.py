import sys
import os
import pytest

# Include ai-services directories in python path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ai-services", "services", "agent-orchestrator-service"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ai-services", "packages", "geo-utils"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ai-services", "packages", "severity-utils"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ai-services", "packages", "cost-utils"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ai-services", "packages", "budget-utils"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ai-services", "packages", "ticket-utils"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ai-services", "packages", "dispatch-utils"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ai-services", "packages", "notification-utils"))

from orchestrator import MasterMultiAgentOrchestrator, OrchestratorPipelineInput


def test_master_multi_agent_orchestrator_end_to_end():
    orchestrator = MasterMultiAgentOrchestrator()
    input_data = OrchestratorPipelineInput(
        report_id="REP-CHEN-99412",
        hazard_title="Deep Pothole near Bus Stop",
        latitude=13.0827,
        longitude=80.2707,
        hazard_type="Pothole",
        hazard_size_sq_m=2.5,
        contact_email="citizen@example.com",
    )

    result = orchestrator.run_end_to_end_pipeline(input_data)

    assert result.pipeline_id.startswith("ORCH-")
    assert result.overall_status in ["SUCCESS", "PARTIAL_SUCCESS"]
    assert len(result.traces) == 8
    assert result.total_execution_time_ms > 0

    # Verify agent outputs in final payload
    assert "vision" in result.final_output
    assert "geo" in result.final_output
    assert "severity" in result.final_output
    assert "cost" in result.final_output
    assert "budget" in result.final_output
    assert "repair_ticket" in result.final_output
    assert "dispatch" in result.final_output
    assert "notification" in result.final_output


def test_orchestrator_retry_and_monitoring_metrics():
    orchestrator = MasterMultiAgentOrchestrator(max_retries=2)
    input_data = OrchestratorPipelineInput(
        report_id="REP-TEST-100",
        hazard_title="Waterlogging near Signal",
    )

    result = orchestrator.run_end_to_end_pipeline(input_data)
    metrics = orchestrator.get_monitoring_metrics()

    assert metrics["total_pipelines_run"] >= 1
    assert metrics["successful_pipelines"] >= 1
    assert metrics["orchestrator_status"] == "OPERATIONAL"
