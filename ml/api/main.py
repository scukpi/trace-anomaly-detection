"""FastAPI 推理服务（AIOps 真实数据集模型）。"""

from __future__ import annotations

import json
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

ML_DIR = Path(__file__).parent.parent
ROOT_DIR = ML_DIR.parent
DATA_DIR = ROOT_DIR / "data"
if str(ML_DIR) not in sys.path:
    sys.path.insert(0, str(ML_DIR))

from inference import TraceDetector

detector: TraceDetector | None = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    global detector
    detector = _load_aiops()
    yield
    detector = None


app = FastAPI(
    title="Trace Anomaly Detection API",
    description="基于 GNN 的微服务调用链异常检测（AIOps）",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SpanInput(BaseModel):
    spanId: str
    parentSpanId: str | None = None
    service: str
    duration: float
    status: str = "OK"
    startTime: float = 0


class DetectRequest(BaseModel):
    traceId: str
    spans: list[SpanInput]


class DetectResponse(BaseModel):
    traceId: str
    result: str
    traceScore: float
    rootCause: str | None = None
    rootCauseScore: float = 0.0
    nodeScores: dict[str, float] = Field(default_factory=dict)
    propagationPath: list[str] = Field(default_factory=list)
    graph: dict[str, Any] = Field(default_factory=dict)
    modelProfile: str = "aiops"


def _load_aiops() -> TraceDetector | None:
    gat = DATA_DIR / "processed" / "gat_aiops_model.pt"
    gcn = DATA_DIR / "processed" / "gcn_aiops_model.pt"
    vocab = DATA_DIR / "vocab" / "aiops_services.json"
    if gat.exists() and vocab.exists():
        path, name = gat, "gat"
    elif gcn.exists() and vocab.exists():
        path, name = gcn, "gcn"
    else:
        print(f"[ERROR] AIOps 模型或词表不存在: {gat} / {vocab}")
        return None
    try:
        det = TraceDetector(model_path=path, vocab_path=vocab, model_name=name)
        print(f"[OK] Loaded AIOps model from {path}")
        return det
    except Exception as e:
        print(f"[ERROR] load AIOps model: {e}")
        return None


def require_detector() -> TraceDetector:
    if detector is None or not getattr(detector, "weights_loaded", False):
        raise HTTPException(status_code=503, detail="AIOps 模型未加载")
    return detector


@app.get("/")
def root():
    return {
        "message": "TraceGuard AI API (AIOps)",
        "docs": "/docs",
        "health": "/health",
        "profile": "aiops",
        "loaded": detector is not None and getattr(detector, "weights_loaded", False),
    }


@app.post("/validate")
def validate_trace(request: DetectRequest):
    from graph_builder import build_service_graph
    from trace_parser import parse_trace

    trace_data = {
        "traceId": request.traceId,
        "spans": [s.model_dump() for s in request.spans],
    }
    errors = []
    warnings = []
    parsed = parse_trace(trace_data)
    if parsed is None:
        errors.append("Trace 解析失败：请检查 spans 结构与父子关系")
    else:
        graph = build_service_graph(parsed)
        if graph is None:
            errors.append("调用图构建失败：节点数不足")
        else:
            if graph.trace_label == 0:
                warnings.append("规则预判为正常 Trace，模型可能有不同判断")
            if graph.root_cause:
                warnings.append(f"规则预判根因服务: {graph.root_cause}")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "spanCount": len(request.spans),
        "services": list({s.service for s in request.spans}),
    }


@app.get("/health")
def health():
    loaded = detector is not None and getattr(detector, "weights_loaded", False)
    return {
        "status": "ok" if loaded else "degraded",
        "model_loaded": loaded,
        "profiles": ["aiops"] if loaded else [],
        "active": "aiops" if loaded else None,
    }


@app.get("/model")
def model_info():
    det = detector
    metrics_path = DATA_DIR / "processed" / "gat_aiops_metrics.json"
    comparison_path = DATA_DIR / "processed" / "aiops_comparison_results.json"
    vocab_path = DATA_DIR / "vocab" / "aiops_services.json"

    info: dict[str, Any] = {
        "name": "GAT Trace Anomaly Detector (AIOps)",
        "version": "GAT-AIOps-v1",
        "architecture": "Graph Attention Network (GAT)",
        "profile": "aiops",
        "profiles": ["aiops"],
        "tasks": ["Trace 异常分类", "节点级根因定位"],
        "loaded": det is not None and getattr(det, "weights_loaded", False),
        "modelPath": str(getattr(det, "model_path", "")),
        "dataset": "AIOps Challenge 2020 Trace",
    }

    if vocab_path.exists():
        with open(vocab_path, encoding="utf-8") as f:
            vocab = json.load(f)
        info["services"] = list(vocab.keys())
        info["numServices"] = len(vocab)

    if metrics_path.exists():
        with open(metrics_path, encoding="utf-8") as f:
            info["metrics"] = json.load(f)

    if comparison_path.exists():
        with open(comparison_path, encoding="utf-8") as f:
            info["comparison"] = json.load(f)

    return info


@app.post("/detect", response_model=DetectResponse)
def detect(request: DetectRequest, profile: str = Query(default="aiops")):
    det = require_detector()
    trace_data = {
        "traceId": request.traceId,
        "spans": [s.model_dump() for s in request.spans],
    }
    result = det.detect(trace_data)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    result["modelProfile"] = "aiops"
    return DetectResponse(**result)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
