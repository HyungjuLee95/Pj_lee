from app.services.sap_hrd_service import SapHrdService


def test_hrd_filters_by_company_set_and_table() -> None:
    rows = SapHrdService().get_hrd_interface_list(
        sid="PMP",
        company_codes=["1000", "2000", "3000"],
        table_names=["MDM_IF_FA"],
        search_ifid="HRD00409",
    )
    assert len(rows) == 1
    assert rows[0]["batch_tm"] == "02:00"
    assert rows[0]["dist_cnt"] == 2


def test_query_parser_extracts_table_and_company_codes() -> None:
    table, companies = SapHrdService.parse_query_statement(
        "SELECT * FROM EMPLOYEE_IF WHERE COMPANY_CO IN ('1000', '2000')"
    )
    assert table == "EMPLOYEE_IF"
    assert companies == ["1000", "2000"]
