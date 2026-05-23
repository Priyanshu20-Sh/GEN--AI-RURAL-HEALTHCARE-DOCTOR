import logging

logger = logging.getLogger(__name__)

STAGES = ["intake", "triage", "diagnosis", "emergency", "report", "done"]

state = {
    "current_stage": "intake"
}

def get_stage() -> str:
    return state["current_stage"]

def set_stage(stage: str) -> None:
    if stage in STAGES:
        state["current_stage"] = stage
        logger.info(f"State changed to: {stage}")
    else:
        logger.error(f"Invalid stage requested: {stage}")

def reset() -> None:
    state["current_stage"] = "intake"
    logger.info("State reset to intake")
