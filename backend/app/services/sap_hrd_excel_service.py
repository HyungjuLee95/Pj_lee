from __future__ import annotations

from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill


class SapHrdExcelService:
    headers = ["I/F ID", "DIST I/F ID", "Table", "Batch", "Company", "DIST Count", "Match Type", "SID"]

    def generate_excel(self, data: list[dict]) -> bytes:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "HRD Interfaces"
        sheet.append(self.headers)
        for cell in sheet[1]:
            cell.fill = PatternFill("solid", fgColor="3972F6")
            cell.font = Font(color="FFFFFF", bold=True)
            cell.alignment = Alignment(horizontal="center")

        for item in data:
            sheet.append(
                [
                    item["if_id"],
                    item["dist_if_id"],
                    item["table_name"],
                    item["batch_tm"],
                    ", ".join(item["company_cd"]),
                    item["dist_cnt"],
                    item["match_type"],
                    item["sid"],
                ]
            )
        for column in sheet.columns:
            width = max(len(str(cell.value or "")) for cell in column) + 3
            sheet.column_dimensions[column[0].column_letter].width = min(width, 42)
        stream = BytesIO()
        workbook.save(stream)
        return stream.getvalue()
