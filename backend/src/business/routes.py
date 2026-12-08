from fastapi import APIRouter, HTTPException

from src.config.settings import Session
from src.constants.workflow import Stage
from src.services.runs import require

router = APIRouter()


@router.get("/domain/nozzle-collection-plan/{run_id}", summary="读取下一轮台架采集提案及留出护栏")
def read_collection_plan(run_id: str):
    with Session() as db:
        run = require(db, run_id)
        if run.status != Stage.SUCCEEDED.value or run.result is None:
            raise HTTPException(409, "计算完成后才能读取台架采集提案。")
        return {"run_id": run.id, **run.result["collection_plan"]}
