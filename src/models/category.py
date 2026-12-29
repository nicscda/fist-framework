from gettext import gettext as _
from typing import Annotated, ClassVar

from pydantic import ConfigDict, Field

from .utils.base import Base


class Category(Base, title=_("category").title()):
    """Nine-category fraud taxonomy plus OTHER."""

    model_config = ConfigDict(str_max_length=8000)

    _pattern: ClassVar = (
        r"^(CHARITY|INVESTMENT|JOBS_AND_EMPLOYMENT|MONEY_MULES|"
        r"PRODUCT_AND_SERVICE|ROMANCE|UNEXPECTED_MONEY|IMPERSONATION|"
        r"THREAT_AND_EXTORTION|OTHER)$"
    )

    inclusion: Annotated[
        str,
        Field(
            title=_("inclusion").title(),
            min_length=1,
            max_length=4000,
            json_schema_extra={"multiline": True},
        ),
    ]
    inclusion_en: Annotated[
        str,
        Field(
            title=_("english inclusion").title(),
            min_length=1,
            max_length=4000,
            json_schema_extra={"multiline": True},
        ),
    ]
    exclusion: Annotated[
        str,
        Field(
            title=_("exclusion").title(),
            min_length=1,
            max_length=4000,
            json_schema_extra={"multiline": True},
        ),
    ]
    exclusion_en: Annotated[
        str,
        Field(
            title=_("english exclusion").title(),
            min_length=1,
            max_length=4000,
            json_schema_extra={"multiline": True},
        ),
    ]
    judgment_order: Annotated[
        str,
        Field(
            title=_("judgment order").title(),
            min_length=1,
            max_length=8000,
            json_schema_extra={"multiline": True},
        ),
    ]
    judgment_order_en: Annotated[
        str,
        Field(
            title=_("english judgment order").title(),
            min_length=1,
            max_length=8000,
            json_schema_extra={"multiline": True},
        ),
    ]

    _IDS: ClassVar = (
        "CHARITY",
        "INVESTMENT",
        "JOBS_AND_EMPLOYMENT",
        "MONEY_MULES",
        "PRODUCT_AND_SERVICE",
        "ROMANCE",
        "UNEXPECTED_MONEY",
        "IMPERSONATION",
        "THREAT_AND_EXTORTION",
        "OTHER",
    )

    @classmethod
    def auto_id(cls, table: list, **kwargs):
        used = {item.id for item in table if isinstance(item, cls)}
        return next((item_id for item_id in cls._IDS if item_id not in used), "OTHER")


Category._group = "categories"
