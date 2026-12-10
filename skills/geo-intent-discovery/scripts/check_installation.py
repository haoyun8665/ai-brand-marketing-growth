#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 星辰汇智能科技（南京）有限公司
"""Offline installation smoke check. Synthetic fixtures only; no persistent reports."""
from __future__ import annotations
import ast
import contextlib
import io
import json
from pathlib import Path
import re
import socket
import sys
import tempfile
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts"))


def check() -> dict:
    if sys.version_info < (3, 9):
        raise RuntimeError("Python 3.9+ is required")
    needed = ["SKILL.md", "README.md", "LICENSE", "VERSION", "agents/openai.yaml",
              "references/host-agent-clustering.md", "references/offline-capture.md",
              "scripts/common.py", "scripts/collect_signals.py", "scripts/brand_context.py",
              "scripts/cluster_engine.py", "scripts/render_report.py", "scripts/run_pipeline.py"]
    for name in needed:
        if not (ROOT / name).is_file():
            raise AssertionError("Missing resource: " + name)
    for path in (ROOT / "scripts").glob("*.py"):
        ast.parse(path.read_text("utf-8"), filename=str(path))
    for target in re.findall(r"\]\(([^)]+)\)", (ROOT / "SKILL.md").read_text("utf-8")):
        if not target.startswith(("http:", "https:", "#")):
            if not (ROOT / target.split("#", 1)[0]).exists():
                raise AssertionError("Broken SKILL reference: " + target)
    from run_pipeline import run_intent_discovery
    brand = "安装自检示例"
    questions = ["空气净化器怎么选？", "空气净化器滤芯一年多少钱？", "空气净化器和新风系统怎么比较？",
                 "空气净化器滤芯多久更换？", brand + "空气净化器的保修范围是什么？", "空气净化器的CADR是什么意思？",
                 "空气净化器价格预算怎么安排？", "空气净化器适合多大房间？"]
    network_calls = []
    def deny_network(*args, **kwargs):
        network_calls.append(True)
        raise AssertionError("Self-check must never access the network")
    with tempfile.TemporaryDirectory(prefix="geo_intent_selfcheck_") as tmp:
        work = Path(tmp)
        corpus = work / "questions.txt"
        corpus.write_text("\n".join(questions), "utf-8")
        brief = work / "brand.md"
        brief.write_text("本资料为安装自检合成夹具。安装自检示例是虚构空气净化器品牌，所有内容不代表真实客户或产品。", "utf-8")
        out = work / "run"
        kwargs = dict(brand=brand, products=["空气净化器"], company="虚构自检企业", corpus_file=corpus,
                      brand_doc_file=brief, skip_suggest=True, output_dir=out, quiet=True)
        with mock.patch.object(socket.socket, "connect", side_effect=deny_network), mock.patch("socket.create_connection", side_effect=deny_network):
            run_intent_discovery(**kwargs, collect_only=True)
            signals = [json.loads(line) for line in (out / "signals.jsonl").read_text("utf-8").splitlines()]
            if len(signals) < 6:
                raise AssertionError("Synthetic signal collection incomplete")
            buckets = {}
            for signal in signals:
                t = signal["text"]
                key = "brand" if brand in t else "comparison" if "新风" in t else "after" if "更换" in t else "knowledge" if "CADR" in t else "price" if any(x in t for x in ("多少钱", "预算")) else "selection"
                buckets.setdefault(key, []).append(signal["id"])
            meta = {
                "brand": ("品牌保修范围核验", "品牌验证类", "售后保障", True, brand + "空气净化器保修范围是什么？"),
                "comparison": ("净化与新风比较", "竞品对比类", "比较选择", False, "空气净化器和新风系统怎么比较？"),
                "after": ("滤芯更换周期", "交付使用与售后类", "售后保障", False, "空气净化器滤芯多久更换？"),
                "knowledge": ("净化参数含义", "行业认知与科普类", "认识需求", False, "空气净化器的CADR是什么意思？"),
                "price": ("滤芯年度预算", "品类需求类", "价格预算", False, "空气净化器滤芯一年多少钱？"),
                "selection": ("净化产品选择", "品类需求类", "比较选择", False, "空气净化器怎么选？"),
            }
            anchors = []
            for key, ids in buckets.items():
                name, cat, stage, named, prompt = meta[key]
                anchors.append(dict(key=key, name=name, product="空气净化器", geoCategory=cat,
                                    decisionStage=stage, namedBrand=named,
                                    answerType="点名题" if named else "对比型" if cat == "竞品对比类" else "知识型" if cat == "行业认知与科普类" else "推荐型",
                                    task="确认" + name + "需要核验的事实", monitorPrompts=[prompt],
                                    expectedOutcome="回答应说明证据来源、适用条件与未知项，不把虚构测试资料当品牌事实。",
                                    contentAngle="制作相关依据和适用条件说明。",
                                    requiredFacts=[dict(title="对应原始材料", status="missing", matchedFactId="")],
                                    signalIds=ids, generatedQuestions=[]))
            draft = out / "clusters_draft.json"
            draft.write_text(json.dumps(dict(anchors=anchors, noise=[]), ensure_ascii=False), "utf-8")
            base = run_intent_discovery(**kwargs, render_from=draft)["doc"]
            target = next(a for a in anchors if a["key"] == "brand")
            target["generatedQuestions"] = [dict(text=brand + "是否有可核验的滤芯适配型号和售后处理流程？", sourceType="fact_gap")]
            draft.write_text(json.dumps(dict(anchors=anchors, noise=[]), ensure_ascii=False), "utf-8")
            result = run_intent_discovery(**kwargs, render_from=draft)
            doc = result["doc"]
            if not doc["validation"]["ok"] or doc["validation"]["warnings"]:
                raise AssertionError("Draft validation failed: " + str(doc["validation"]))
            if doc["funnel"]["clusteredSignals"] != len(signals) or doc["funnel"]["generatedQuestions"] != 1:
                raise AssertionError("Collected/generated counts inconsistent")
            assigned = [v["signalId"] for c in doc["clusters"] for v in c["variants"] if v["sourceType"] == "customer_corpus"]
            if len(assigned) != len(set(assigned)) or set(assigned) != {s["id"] for s in signals}:
                raise AssertionError("Not all original signal IDs assigned exactly once")
            scores = {c["name"]: c["evidenceScore"] for c in base["clusters"]}
            if any(c["evidenceScore"] != scores[c["name"]] for c in doc["clusters"]):
                raise AssertionError("Generated probes changed evidence scores")
            for name in ["intent_clusters.json", "品牌GEO意图簇报告.html", "品牌GEO意图簇清单.md", "监测题单_可直接导入模型.txt"]:
                path = out / name
                if not path.is_file() or path.stat().st_size == 0:
                    raise AssertionError("Missing output: " + name)
            if network_calls:
                raise AssertionError("Network attempt detected")
            result_summary = dict(ok=True, offline=True, inputSignals=len(signals), clusters=len(doc["clusters"]),
                                  generatedProbes=1, generatedProbeScoreUnchanged=True, outputs=4)
    if work.exists():
        raise AssertionError("Temporary test data was not cleaned")
    result_summary["temporaryFilesCleaned"] = True
    return result_summary


if __name__ == "__main__":
    try:
        print(json.dumps(check(), ensure_ascii=False))
    except Exception as exc:
        print("Installation check failed: " + str(exc), file=sys.stderr)
        sys.exit(1)
