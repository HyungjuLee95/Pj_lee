from __future__ import annotations

import hashlib
import random
from datetime import timedelta

from app.new_integrations_20260716.message_contract import (
    MessagePage,
    NormalizedMessage,
)


DEMO_INTERFACES = (
    ("IF_ERP_GMDM_MATERIAL", "http://company/interfaces/HQ0001/HQ0164", "HQ0001", "HQ0164", "ERP-MM"),
    ("IF_ERP_GMDM_CUSTOMER", "http://company/interfaces/HQ0001/HQ0164", "HQ0001", "HQ0164", "ERP-SD"),
    ("IF_GMDM_ERP_MASTER", "http://company/interfaces/HQ0164/HQ0001", "HQ0164", "HQ0001", "GMDM-MATERIAL"),
    ("IF_POP_ERP_ORDER", "http://company/interfaces/HQ1001/HQ0001", "HQ1001", "HQ0001", "POP"),
    ("IF_PMP_GMDM_STATUS", "http://company/interfaces/HQ1002/HQ0164", "HQ1002", "HQ0164", "PMP"),
    ("IF_PEP_ERP_RESULT", "http://company/interfaces/HQ1003/HQ0001", "HQ1003", "HQ0001", "PEP"),
    ("IF_PDP_GMDM_PLAN", "http://company/interfaces/HQ1004/HQ0164", "HQ1004", "HQ0164", "PDP"),
)


class DemoMessageSource:
    """같은 SID/시간 구간에는 같은 결과를 만드는 무상태 데모 수집기."""

    def fetch_messages(self, *, sid, start, end, limit) -> MessagePage:
        seed_text = f"{sid.upper()}|{start.isoformat()}|{end.isoformat()}"
        seed = int(hashlib.sha256(seed_text.encode()).hexdigest()[:16], 16)
        randomizer = random.Random(seed)
        seconds = max(1, int((end - start).total_seconds()))
        desired = max(12, min(72, seconds // 5))
        count = min(desired, limit)
        rows: list[NormalizedMessage] = []

        for index in range(count):
            interface = DEMO_INTERFACES[index % len(DEMO_INTERFACES)]
            started = start + timedelta(seconds=randomizer.randint(0, max(0, seconds - 1)))
            dice = randomizer.random()
            status = "ERROR" if dice < 0.045 else "PROCESSING" if dice < 0.07 else "SUCCESS"
            duration = randomizer.randint(80, 19_000)
            ended = None if status == "PROCESSING" else started + timedelta(milliseconds=duration)
            # 드물게 장기 처리 중인 메시지를 포함해 incident 경로를 검증한다.
            if status == "PROCESSING" and index == 1:
                started = end - timedelta(minutes=35)
            rows.append(
                NormalizedMessage(
                    sid=sid.upper(),
                    message_id=hashlib.sha1(f"{seed_text}|{index}".encode()).hexdigest(),
                    interface_name=interface[0],
                    namespace=interface[1],
                    source_system=interface[2],
                    target_system=interface[3],
                    module_name=interface[4],
                    status=status,
                    start_time=started,
                    end_time=ended,
                    size_bytes=randomizer.randint(900, 2_400_000),
                    channel_name=f"CC_{interface[0][3:]}",
                    error_text=(
                        f"HTTP 500: target timeout for message {index}"
                        if status == "ERROR"
                        else None
                    ),
                )
            )

        return MessagePage(tuple(rows), capped=desired > limit)

