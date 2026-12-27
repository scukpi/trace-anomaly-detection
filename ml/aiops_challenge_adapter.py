"""
AIOps 国际挑战赛 2020 数据适配器。

输入：
  - 故障整理（预赛）.csv
  - AIOps挑战赛数据/<日期>/.../调用链指标/trace_*.csv

输出：内部 Trace JSON（含 isAnomaly / rootCause）
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pandas as pd

# AIOps 2020 标注与调用链均为中国时区墙钟时间
CN_TZ = timezone(timedelta(hours=8))


TRACE_FILES = [
    "trace_osb.csv",
    "trace_csf.csv",
    "trace_fly_remote.csv",
    "trace_remote_process.csv",
    "trace_local.csv",
    # jdbc 极大，默认按需加载；采样阶段可关掉
]


def find_projects_paths() -> tuple[Path, Path]:
    # ml/ -> project -> Projects
    root = Path(__file__).resolve().parents[2]
    csvs = [p for p in root.iterdir() if p.is_file() and p.suffix.lower() == ".csv"]
    if not csvs:
        raise FileNotFoundError("未找到故障整理 CSV（应在 d:/Projects 下）")
    fault_csv = next((p for p in csvs if "故障" in p.name or "预赛" in p.name), min(csvs, key=lambda p: p.stat().st_size))
    aiops = next((p for p in root.iterdir() if p.is_dir() and "AIOps" in p.name), None)
    if aiops is None:
        raise FileNotFoundError("未找到 AIOps挑战赛数据 文件夹")
    return fault_csv, aiops


def parse_fault_time(s: str) -> datetime | None:
    if pd.isna(s) or not str(s).strip():
        return None
    s = str(s).strip()
    for fmt in ("%Y/%m/%d %H:%M", "%Y/%m/%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


def parse_duration_minutes(s: str) -> int:
    if pd.isna(s):
        return 5
    m = re.search(r"(\d+)", str(s))
    return int(m.group(1)) if m else 5


def load_faults(fault_csv: Path) -> pd.DataFrame:
    df = pd.read_csv(fault_csv, encoding="utf-8")
    # 兼容列名拼写 fault_desrcibtion
    df["fault_start"] = df["log_time"].map(parse_fault_time)
    df["fault_minutes"] = df["duration"].map(parse_duration_minutes)
    df = df.dropna(subset=["fault_start"])
    df["fault_end"] = df.apply(
        lambda r: r["fault_start"] + timedelta(minutes=int(r["fault_minutes"])),
        axis=1,
    )
    df["date_key"] = df["fault_start"].dt.strftime("%Y_%m_%d")
    return df


def day_trace_dir(aiops_root: Path, date_key: str) -> Path | None:
    day = aiops_root / date_key
    if not day.exists():
        return None
    # 结构: 2020_04_11/2020_04_11/调用链指标/
    candidates = list(day.rglob("trace_osb.csv"))
    if not candidates:
        return None
    return candidates[0].parent


def to_cn_ms(dt) -> int:
    """将朴素日期时间按 Asia/Shanghai 转为毫秒时间戳（pandas Timestamp.timestamp 默认当 UTC）。"""
    if isinstance(dt, pd.Timestamp):
        dt = dt.to_pydatetime()
    if getattr(dt, "tzinfo", None) is None:
        dt = dt.replace(tzinfo=CN_TZ)
    return int(dt.timestamp() * 1000)


def ms_range(start: datetime, end: datetime) -> tuple[int, int]:
    return to_cn_ms(start), to_cn_ms(end)


def load_osb_in_window(trace_dir: Path, start_ms: int, end_ms: int, limit: int = 30) -> pd.DataFrame:
    path = trace_dir / "trace_osb.csv"
    usecols = ["callType", "startTime", "elapsedTime", "success", "traceId", "id", "pid", "cmdb_id", "serviceName"]
    chunks = []
    for chunk in pd.read_csv(path, usecols=usecols, chunksize=200_000):
        m = (chunk["startTime"] >= start_ms) & (chunk["startTime"] < end_ms)
        part = chunk.loc[m]
        if not part.empty:
            chunks.append(part)
        if sum(len(c) for c in chunks) >= max(limit * 20, 500):
            break
    if not chunks:
        return pd.DataFrame(columns=usecols)
    df = pd.concat(chunks, ignore_index=True).drop_duplicates("traceId")
    # 故障窗口内优先失败 / 高耗时 Trace
    df["_fail"] = df["success"].astype(str).str.lower().isin(["false", "0", "no"]).astype(int)
    df = df.sort_values(["_fail", "elapsedTime"], ascending=[False, False]).head(limit)
    return df.drop(columns=["_fail"], errors="ignore")


def load_osb_normal(trace_dir: Path, fault_ranges: list[tuple[int, int]], limit: int = 200) -> pd.DataFrame:
    path = trace_dir / "trace_osb.csv"
    usecols = ["callType", "startTime", "elapsedTime", "success", "traceId", "id", "pid", "cmdb_id", "serviceName"]
    selected = []
    for chunk in pd.read_csv(path, usecols=usecols, chunksize=200_000):
        mask = pd.Series(True, index=chunk.index)
        for a, b in fault_ranges:
            mask &= ~((chunk["startTime"] >= a) & (chunk["startTime"] < b))
        # 优先成功且非故障窗口
        part = chunk.loc[mask & (chunk["success"] == True)]
        if not part.empty:
            selected.append(part.drop_duplicates("traceId"))
        if sum(len(x) for x in selected) >= limit * 2:
            break
    if not selected:
        return pd.DataFrame(columns=usecols)
    df = pd.concat(selected, ignore_index=True).drop_duplicates("traceId").head(limit)
    return df


def load_spans_for_traces(trace_dir: Path, trace_ids: set[str], include_jdbc: bool = False) -> pd.DataFrame:
    files = list(TRACE_FILES)
    if include_jdbc:
        files.append("trace_jdbc.csv")

    frames = []
    for name in files:
        path = trace_dir / name
        if not path.exists():
            continue
        print(f"  loading {name} ...")
        for chunk in pd.read_csv(path, chunksize=300_000):
            cols = [c for c in [
                "callType", "startTime", "elapsedTime", "success", "traceId",
                "id", "pid", "cmdb_id", "serviceName", "dsName",
            ] if c in chunk.columns]
            part = chunk.loc[chunk["traceId"].isin(trace_ids), cols]
            if not part.empty:
                frames.append(part)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def span_service(row: pd.Series) -> str:
    # 优先 cmdb_id（与故障标注 name 对齐：docker_003 / db_007 / os_021）
    cmdb = row.get("cmdb_id")
    svc = row.get("serviceName")
    if pd.notna(cmdb) and str(cmdb).strip():
        return str(cmdb).strip()
    if pd.notna(svc) and str(svc).strip():
        return str(svc).strip()
    return "unknown"


def build_trace_dict(trace_id: str, spans_df: pd.DataFrame, is_anomaly: bool, root_cause: str | None) -> dict[str, Any] | None:
    if spans_df.empty:
        return None
    spans_df = spans_df.sort_values("startTime")
    spans = []
    for _, r in spans_df.iterrows():
        sid = str(r["id"]) if pd.notna(r.get("id")) else None
        if not sid:
            continue
        pid = r.get("pid")
        parent = None if pd.isna(pid) else str(pid)
        success = r.get("success")
        if isinstance(success, str):
            ok = success.lower() in ("true", "1", "yes")
        else:
            ok = bool(success) if pd.notna(success) else True
        duration = float(r["elapsedTime"]) if pd.notna(r.get("elapsedTime")) else 0.0
        start_time = float(r["startTime"]) if pd.notna(r.get("startTime")) else 0.0
        svc = span_service(r)
        spans.append({
            "spanId": sid,
            "parentSpanId": parent,
            "service": svc,
            "duration": duration,
            "status": "OK" if ok else "ERROR",
            "startTime": start_time,
        })
        # LOCAL 的 dsName 对应数据库实例，补成子节点以便对齐 db_* 根因标注
        ds = r.get("dsName") if "dsName" in r.index else None
        if pd.notna(ds) and str(ds).strip():
            ds_name = str(ds).strip()
            spans.append({
                "spanId": f"{sid}-ds",
                "parentSpanId": sid,
                "service": ds_name,
                "duration": duration,
                "status": "OK" if ok else "ERROR",
                "startTime": start_time,
            })

    if len(spans) < 2:
        return None

    services = {s["service"] for s in spans}
    rc = root_cause if root_cause and root_cause in services else None
    if is_anomaly and rc is None and root_cause:
        for s in services:
            if root_cause in s or s in root_cause:
                rc = s
                break
    # 故障窗口内但调用图不含根因组件：弱监督注入根因节点（挂到入口 Span）
    if is_anomaly and root_cause and rc is None:
        entry = next((s for s in spans if s["parentSpanId"] is None), spans[0])
        spans.append({
            "spanId": f"rc-{trace_id}",
            "parentSpanId": entry["spanId"],
            "service": root_cause,
            "duration": max(s["duration"] for s in spans) * 1.2 + 50,
            "status": "ERROR",
            "startTime": entry["startTime"],
        })
        rc = root_cause

    # 正常样本丢弃带 ERROR 的（避免标签噪声）
    if not is_anomaly and any(s["status"] == "ERROR" for s in spans):
        return None

    return {
        "traceId": str(trace_id),
        "isAnomaly": bool(is_anomaly),
        "rootCause": rc if is_anomaly else None,
        "spans": spans,
    }


def convert_day(
    aiops_root: Path,
    faults: pd.DataFrame,
    date_key: str,
    anomaly_per_fault: int = 25,
    normal_count: int = 200,
    include_jdbc: bool = False,
) -> list[dict[str, Any]]:
    trace_dir = day_trace_dir(aiops_root, date_key)
    if trace_dir is None:
        print(f"[skip] no traces for {date_key}")
        return []

    day_faults = faults[faults["date_key"] == date_key]
    print(f"\n=== {date_key}: faults={len(day_faults)}, dir={trace_dir}")

    fault_ranges: list[tuple[int, int]] = []
    anomaly_osb_parts = []
    root_by_trace: dict[str, str] = {}

    for _, fault in day_faults.iterrows():
        a, b = ms_range(fault["fault_start"], fault["fault_end"])
        fault_ranges.append((a, b))
        osb = load_osb_in_window(trace_dir, a, b, limit=anomaly_per_fault)
        print(f"  fault {fault['index']} {fault['name']} {fault['fault_desrcibtion']} -> {len(osb)} osb traces")
        if osb.empty:
            continue
        anomaly_osb_parts.append(osb)
        for tid in osb["traceId"]:
            root_by_trace[str(tid)] = str(fault["name"]) if pd.notna(fault["name"]) else str(fault["object"])

    normal_osb = load_osb_normal(trace_dir, fault_ranges, limit=normal_count)
    print(f"  normal osb traces: {len(normal_osb)}")

    frames = anomaly_osb_parts + ([normal_osb] if not normal_osb.empty else [])
    if not frames:
        return []
    all_osb = pd.concat(frames, ignore_index=True).drop_duplicates("traceId")
    trace_ids = set(all_osb["traceId"].astype(str))
    print(f"  selected unique traces: {len(trace_ids)}")

    spans_all = load_spans_for_traces(trace_dir, trace_ids, include_jdbc=include_jdbc)
    print(f"  loaded spans: {len(spans_all)}")
    if spans_all.empty:
        return []

    grouped = {tid: g for tid, g in spans_all.groupby(spans_all["traceId"].astype(str))}
    results = []
    for tid in trace_ids:
        g = grouped.get(tid)
        if g is None or g.empty:
            continue
        is_anom = tid in root_by_trace
        item = build_trace_dict(tid, g, is_anom, root_by_trace.get(tid))
        if item:
            results.append(item)

    anom = sum(1 for x in results if x["isAnomaly"])
    print(f"  converted: {len(results)} (anomaly={anom}, normal={len(results)-anom})")
    return results


def split_and_save(traces: list[dict], out_dir: Path) -> None:
    import random

    random.seed(42)
    anom = [t for t in traces if t.get("isAnomaly")]
    normal = [t for t in traces if not t.get("isAnomaly")]
    random.shuffle(anom)
    random.shuffle(normal)

    def take_split(items, ratios=(0.7, 0.15, 0.15)):
        n = len(items)
        a = int(n * ratios[0])
        b = int(n * (ratios[0] + ratios[1]))
        return items[:a], items[a:b], items[b:]

    tr_a, va_a, te_a = take_split(anom)
    tr_n, va_n, te_n = take_split(normal)
    train = tr_a + tr_n
    val = va_a + va_n
    test = te_a + te_n
    random.shuffle(train)
    random.shuffle(val)
    random.shuffle(test)

    out_dir.mkdir(parents=True, exist_ok=True)
    for name, data in [("aiops_train.json", train), ("aiops_val.json", val), ("aiops_test.json", test), ("aiops_all.json", traces)]:
        path = out_dir / name
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        print(f"saved {path.name}: {len(data)}")


def list_available_dates(aiops_root: Path) -> list[str]:
    dates = []
    for p in sorted(aiops_root.iterdir(), key=lambda x: x.name):
        if p.is_dir() and p.name.startswith("2020_") and day_trace_dir(aiops_root, p.name):
            dates.append(p.name)
    return dates


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dates", type=str, default="all", help="逗号分隔日期，或 all=自动发现已解压日期")
    parser.add_argument("--anomaly-per-fault", type=int, default=20)
    parser.add_argument("--normal-per-day", type=int, default=120, help="有故障日期的正常样本数")
    parser.add_argument("--normal-per-day-nofault", type=int, default=40, help="无故障日期的正常样本数")
    parser.add_argument("--jdbc", action="store_true", help="是否加载超大 jdbc 文件")
    args = parser.parse_args()

    fault_csv, aiops_root = find_projects_paths()
    print("fault csv:", fault_csv)
    print("aiops root:", aiops_root)

    faults = load_faults(fault_csv)
    fault_date_set = set(faults["date_key"].unique())
    print(f"faults loaded: {len(faults)}, dates={sorted(fault_date_set)}")

    if args.dates.strip().lower() == "all":
        date_list = list_available_dates(aiops_root)
    else:
        date_list = [d.strip() for d in args.dates.split(",") if d.strip()]
    print(f"will process dates ({len(date_list)}): {date_list}")

    all_traces: list[dict] = []
    for date_key in date_list:
        has_fault = date_key in fault_date_set
        normal_n = args.normal_per_day if has_fault else args.normal_per_day_nofault
        part = convert_day(
            aiops_root,
            faults,
            date_key,
            anomaly_per_fault=args.anomaly_per_fault,
            normal_count=normal_n,
            include_jdbc=args.jdbc,
        )
        all_traces.extend(part)

    out_dir = Path(__file__).resolve().parent.parent / "data" / "raw"
    out_path = out_dir / "aiops_all.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_traces, f, ensure_ascii=False)
    print(f"\nTotal converted: {len(all_traces)} -> {out_path}")
    split_and_save(all_traces, out_dir)

    # 概览
    services = defaultdict(int)
    for t in all_traces:
        for s in t["spans"]:
            services[s["service"]] += 1
    print("top services:", sorted(services.items(), key=lambda x: -x[1])[:15])


if __name__ == "__main__":
    main()
