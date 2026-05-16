from __future__ import annotations

import logging
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.analysis_service import analyze_telemetry_file
from backend.fuel_strategy import FuelStrategyError
from backend.telemetry_parser import TelemetryParseError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIR = PROJECT_ROOT / "frontend"
SAMPLE_DATA_DIR = PROJECT_ROOT / "sample_data"

app = FastAPI(
    title="AIApexIQ API",
    description="Telemetry, lap-time insight, and fuel strategy API for AIApexIQ.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
app.mount("/sample-data", StaticFiles(directory=SAMPLE_DATA_DIR), name="sample-data")


@app.get("/", response_class=FileResponse)
def dashboard() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze")
async def analyze_telemetry(
    file: UploadFile = File(...),
    target_race_laps: int = Query(20, ge=1, description="Target race distance in laps"),
    safety_margin_liters: float = Query(1.5, ge=0, description="Fuel safety margin in liters"),
) -> dict:
    """
    Analyze telemetry CSV file and generate lap analysis, driving insights, and fuel strategy.
    
    Args:
        file: CSV file containing telemetry data
        target_race_laps: Target race distance (must be greater than completed laps)
        safety_margin_liters: Fuel safety margin (must be non-negative)
    
    Returns:
        Dictionary containing session data, driving insights, and fuel strategy
    
    Raises:
        HTTPException: If file format is invalid or analysis fails
    """
    temp_path = None
    
    try:
        # Validate file
        if not file.filename:
            logger.warning("Upload attempted without filename")
            raise HTTPException(status_code=400, detail="No file provided.")
        
        if not file.filename.lower().endswith(".csv"):
            logger.warning(f"Invalid file type uploaded: {file.filename}")
            raise HTTPException(
                status_code=400,
                detail="Only CSV telemetry files are supported. Please upload a .csv file."
            )
        
        # Check file size
        file_content = await file.read()
        file_size_mb = len(file_content) / (1024 * 1024)
        max_size_mb = 50
        
        if file_size_mb > max_size_mb:
            logger.warning(f"File too large: {file_size_mb:.2f}MB (max: {max_size_mb}MB)")
            raise HTTPException(
                status_code=400,
                detail=f"File size ({file_size_mb:.1f}MB) exceeds maximum allowed size ({max_size_mb}MB)."
            )
        
        # Create temporary file
        suffix = Path(file.filename).suffix
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_path = Path(temp_file.name)
            temp_file.write(file_content)
        
        logger.info(f"Analyzing telemetry file: {file.filename} ({file_size_mb:.2f}MB)")
        
        # Analyze telemetry
        result = analyze_telemetry_file(
            temp_path,
            target_race_laps=target_race_laps,
            safety_margin_liters=safety_margin_liters,
        )
        
        logger.info(
            f"Analysis complete: {result['session']['total_laps']} laps, "
            f"{len(result['driving_insights'])} insights"
        )
        
        return result
        
    except (TelemetryParseError, FuelStrategyError) as exc:
        logger.error(f"Analysis error: {str(exc)}")
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    
    except Exception as exc:
        logger.exception(f"Unexpected error during analysis: {str(exc)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during analysis. Please check your file format and try again."
        ) from exc
    
    finally:
        # Clean up temporary file
        if temp_path and temp_path.exists():
            try:
                temp_path.unlink()
                logger.debug(f"Cleaned up temporary file: {temp_path}")
            except Exception as e:
                logger.warning(f"Failed to delete temporary file {temp_path}: {e}")
