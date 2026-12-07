from http import HTTPStatus
from pathlib import Path

from dmr import APIError

from .models import DeadlineAttachment

ALLOWED_EXTENSIONS = frozenset(
    """
    .pdf .doc .docx .xls .xlsx .ppt .pptx .odt .ods .odp .rtf .txt .csv .md
    .jpg .jpeg .png .gif .webp .bmp .tif .tiff .heic .heif .avif
    .zip .rar .7z
    """.split()
)
MAX_FILES = 5
MAX_FILE_SIZE = 20 * 1024 * 1024


def validate_attachments(attachments):
    if len(attachments) > MAX_FILES:
        raise APIError(
            {"detail": "Передайте до 5 файлов в поле attachments"},
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
        )
    for attachment in attachments:
        extension = Path(attachment.name).suffix.lower()
        if (
            extension not in ALLOWED_EXTENSIONS
            or attachment.content_type.lower().startswith("video/")
        ):
            raise APIError(
                {"detail": "Этот тип файла не поддерживается"},
                status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
            )
        if attachment.size > MAX_FILE_SIZE:
            raise APIError(
                {"detail": "Размер файла превышает 20 МиБ"},
                status_code=HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
            )
    return attachments


def save_attachments(deadline, attachments):
    for item in attachments:
        DeadlineAttachment.objects.create(
            deadline=deadline,
            telegram_file_id=item.file_id,
            unique_id=item.unique_id,
            content_type=item.content_type,
            media_type=item.media_type,
            name=item.name,
            size=item.size,
        )
