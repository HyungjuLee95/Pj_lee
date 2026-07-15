from __future__ import annotations


CHANNELS = [
    {
        "id": 1,
        "component_id": "H00164_P",
        "channel_id": "JDBC_Sender_DIST_HRD00409",
        "sid": "PMP",
        "direction": "Sender",
        "status": "Running",
        "latency_ms": 42,
        "url": "jdbc:oracle:thin:@internal-db",
        "user": "HRD_USER",
        "encrypted_password": "",
    },
    {
        "id": 2,
        "component_id": "H00164_P",
        "channel_id": "REST_Receiver_EMPLOYEE_SYNC",
        "sid": "PMP",
        "direction": "Receiver",
        "status": "Running",
        "latency_ms": 61,
    },
    {
        "id": 3,
        "component_id": "H00218_Q",
        "channel_id": "SOAP_Sender_ORACLE_IFS",
        "sid": "POQ",
        "direction": "Sender",
        "status": "Error",
        "latency_ms": None,
    },
]


HRD_RAW = [
    {
        "if_id": "HRD00409",
        "dist_if_id": "JDBC4_Receiver_DIST_HRD00409",
        "channel_name": "JDBC4_Receiver_DIST_HRD00409",
        "query_statement": "SELECT * FROM MDM_IF_FA WHERE COMPANY_CO IN ('1000','2000','3000')",
        "dist_detail": [
            {"if_id": "HRD20042", "use_yn": "Y"},
            {"if_id": "HRD20043", "use_yn": "Y"},
        ],
        "match_type": "EXTERNAL",
    },
    {
        "if_id": "HRD00510",
        "dist_if_id": "JDBC4_Receiver_DIST_HRD00510",
        "channel_name": "JDBC4_Receiver_DIST_HRD00510",
        "query_statement": "SELECT * FROM EMPLOYEE_IF WHERE COMPANY_CO IN ('1000')",
        "dist_detail": [{"if_id": "HRD20510", "use_yn": "Y"}],
        "match_type": "INTERNAL",
    },
]


HANA_SCHEDULES = {
    "JDBC4_Sender_DIST_HRD00409": "02:00",
    "JDBC4_Sender_DIST_HRD00510": "03:30",
}
