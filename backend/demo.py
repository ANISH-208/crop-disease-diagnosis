"""Run real inference on a fixed, attributed sample, not visitor uploads."""

import logging
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from backend import model

router = APIRouter(prefix="/demo", tags=["portfolio demo"])
logger = logging.getLogger(__name__)
SAMPLE = Path(__file__).with_name("demo_assets") / "tomato-leaf.jpg"


@router.get("/image")
def sample_image():
    if not SAMPLE.is_file():
        raise HTTPException(status_code=503, detail="The portfolio sample is not installed.")
    return FileResponse(SAMPLE, media_type="image/jpeg")


@lru_cache(maxsize=1)
def predict_sample():
    prediction = model.predict_disease(SAMPLE)
    return {
        "status": "sample_result",
        "expected_label": "Tomato: healthy",
        "predicted_label": prediction["class"].replace("___", ": ").replace("_", " "),
        "model_version": prediction["model_version"],
    }


@router.get("/sample")
def sample_result():
    if not SAMPLE.is_file():
        raise HTTPException(status_code=503, detail="The portfolio sample is not installed.")
    try:
        return predict_sample()
    except (RuntimeError, OSError) as exc:
        logger.exception("Portfolio sample inference failed")
        raise HTTPException(status_code=503, detail="The sample classifier is unavailable.") from exc
