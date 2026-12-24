"""山海 —— 全域台账算子 v1

道统出处：《山海经》为上古地理博物之志，山川草木，
一目不遗；刘歆《上山海经表》称「著其不疑」。

工程映射：体系全域台账层。只增不覆盖（append-only），
逐条哈希链环环相扣，篡改一环则全链现形。

铭文：山川草木，一目不遗。
"""

from __future__ import annotations

import copy
import hashlib
import json
from typing import Any, Dict, List, Optional


class ShanhaiError(Exception):
    """山海算子业务异常。"""


class ShanhaiLedger:
    """山海经：全域 append-only 台账。

    - append：追加一条记录（不可空），得序号与链上哈希。
    - entry：按序号取记录。
    - verify：重算全链核验完整性，任何篡改皆现形。
    """

    def __init__(self) -> None:
        self.entries: List[Dict[str, Any]] = []
        self.events: List[Dict[str, Any]] = []

    def _log(self, kind: str, detail: Dict[str, Any]) -> None:
        self.events.append({"kind": kind, "detail": detail})

    def _chain_hash(self, seq: int, record: Dict[str, Any],
                    prev_hash: str) -> str:
        payload = json.dumps({"seq": seq, "record": record,
                              "prev": prev_hash}, ensure_ascii=False,
                             sort_keys=True)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def append(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """追加记录。记录不可空，只增不覆盖。"""
        if not isinstance(record, dict) or not record:
            raise ShanhaiError("台账记录不可为空")
        seq = len(self.entries)
        prev_hash = self.entries[-1]["hash"] if self.entries else "GENESIS"
        entry = {"seq": seq, "record": copy.deepcopy(record),
                 "prev": prev_hash,
                 "hash": self._chain_hash(seq, record, prev_hash)}
        self.entries.append(entry)
        self._log("appended", {"seq": seq})
        return copy.deepcopy(entry)

    def entry(self, seq: int) -> Dict[str, Any]:
        """按序号取记录。越界即拒。"""
        if not 0 <= seq < len(self.entries):
            raise ShanhaiError(f"序号 {seq} 不在台账之内")
        return copy.deepcopy(self.entries[seq])

    def verify(self) -> bool:
        """重算全链核验。一环被改，全链现形。"""
        prev = "GENESIS"
        for i, entry in enumerate(self.entries):
            expect = self._chain_hash(i, entry["record"], prev)
            if entry["hash"] != expect or entry["prev"] != prev:
                return False
            prev = entry["hash"]
        return True

    def ledger(self) -> List[Dict[str, Any]]:
        """导出事件留痕（只读深拷贝）。"""
        return copy.deepcopy(self.events)
