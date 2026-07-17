from __future__ import annotations

import re
from dataclasses import asdict, dataclass


SYSTEM_CODE = re.compile(r"(?<![A-Z0-9])([A-Z]{2}\d{4})(?![A-Z0-9])", re.IGNORECASE)


@dataclass(frozen=True, slots=True)
class NamespaceParseResult:
    namespace: str
    source_system: str | None
    target_system: str | None
    system_codes: tuple[str, ...]
    status: str
    warning: str | None = None

    def to_dict(self) -> dict[str, object]:
        result = asdict(self)
        result["system_codes"] = list(self.system_codes)
        return result


def parse_namespace(namespace: str) -> NamespaceParseResult:
    normalized = (namespace or "").strip()
    codes = tuple(match.upper() for match in SYSTEM_CODE.findall(normalized))
    if len(codes) >= 2:
        warning = "세 개 이상의 시스템 코드가 있어 마지막 두 개를 source/target으로 사용했습니다." if len(codes) > 2 else None
        return NamespaceParseResult(
            namespace=normalized,
            source_system=codes[-2],
            target_system=codes[-1],
            system_codes=codes,
            status="WARNING" if warning else "RESOLVED",
            warning=warning,
        )
    if len(codes) == 1:
        return NamespaceParseResult(
            namespace=normalized,
            source_system=codes[0],
            target_system=None,
            system_codes=codes,
            status="WARNING",
            warning="시스템 코드가 하나뿐이라 target을 확정할 수 없습니다.",
        )
    return NamespaceParseResult(
        namespace=normalized,
        source_system=None,
        target_system=None,
        system_codes=(),
        status="UNRESOLVED",
        warning="AA9999 형식의 시스템 코드를 찾지 못했습니다.",
    )

