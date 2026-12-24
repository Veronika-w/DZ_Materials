import re

from rest_framework.exceptions import ValidationError


class UrlValidator:
    """Валидатор проверяющий поле ссылки на урок."""

    def __init__(self, field):
        self.field = field

    def __call__(self, value):
        reg = re.compile(r"^(https?://)?(www\.)?youtube\.com/watch\?v=.*$")
        tmp_val = value
        if not bool(reg.match(tmp_val)):
            raise ValidationError(
                "Ссылка недействительна. Разрешены только ссылки на youtube.com."
            )
