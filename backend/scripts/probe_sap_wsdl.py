from __future__ import annotations

import argparse
import os

import requests
from requests.auth import HTTPBasicAuth
from zeep import Client
from zeep.transports import Transport


def main() -> None:
    parser = argparse.ArgumentParser(description="SAP PO WSDL의 실제 operation/input/output을 읽기 전용으로 출력")
    parser.add_argument("--wsdl", required=True, help="예: https://po-host:50001/AdapterMessageMonitoring/basic?wsdl")
    parser.add_argument("--user", default=os.getenv("SAP_PO_USER", ""))
    parser.add_argument("--password", default=os.getenv("SAP_PO_PASSWORD", ""))
    parser.add_argument("--insecure", action="store_true", help="사내 테스트 인증서에서만 사용")
    args = parser.parse_args()

    if not args.user or not args.password:
        raise SystemExit("SAP_PO_USER/SAP_PO_PASSWORD 또는 --user/--password가 필요합니다.")
    session = requests.Session()
    session.auth = HTTPBasicAuth(args.user, args.password)
    session.verify = not args.insecure
    client = Client(args.wsdl, transport=Transport(session=session, timeout=20))

    for service in client.wsdl.services.values():
        print(f"SERVICE {service.name}")
        for port in service.ports.values():
            print(f"  PORT {port.name}: {port.binding_options.get('address')}")
            for name, operation in port.binding._operations.items():
                print(f"    OPERATION {name}")
                print(f"      INPUT  {operation.input.signature(as_output=False)}")
                print(f"      OUTPUT {operation.output.signature(as_output=True)}")


if __name__ == "__main__":
    main()

