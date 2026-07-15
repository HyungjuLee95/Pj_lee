import base64

from app.services.sap_directory_service import SapDirectoryService


def test_directory_password_decrypts_java_compatible_payload() -> None:
    plain = "secret123"
    encrypted_bytes = bytes(value ^ 0x74 for value in plain.encode("utf-8")[::-1])
    encrypted = base64.b64encode(encrypted_bytes).decode("ascii")
    xml = f"<Channel><dbpassword>{encrypted}</dbpassword></Channel>"
    assert SapDirectoryService().extract_and_decrypt_password(xml) == plain
