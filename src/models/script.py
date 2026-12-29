import re
from gettext import gettext as _
from typing import Annotated, ClassVar

from pydantic import Field, StringConstraints

from .category import Category
from .technique import Technique
from .utils.base import Base, duplicate_validator
from .utils.item_group import Item


class ScriptStage(Item, title=_("script stage").title()):
    """One ordered stage in a fraud script."""

    title: Annotated[
        str,
        Field(
            title=_("title").title(),
            min_length=1,
            max_length=100,
        ),
    ]
    title_en: Annotated[
        str,
        Field(
            title=_("english title").title(),
            min_length=1,
            max_length=100,
        ),
    ]
    techniques: Annotated[
        list[
            Annotated[
                str,
                StringConstraints(
                    to_upper=True,
                    pattern=re.compile(Technique._pattern, re.IGNORECASE),
                ),
            ]
        ],
        Field(
            title=_("technique").title(),
            default_factory=list,
            max_length=100,
        ),
        duplicate_validator,
    ]


class Script(Base, title=_("script").title()):
    """A staged fraud playbook mapped to techniques and categories."""

    _pattern: ClassVar = r"^S[0-9]{4}$"

    family_id: Annotated[
        str,
        Field(
            title=_("family id").title(),
            min_length=1,
            max_length=100,
        ),
    ]
    family_name: Annotated[
        str,
        Field(
            title=_("family name").title(),
            min_length=1,
            max_length=100,
        ),
    ]
    family_name_en: Annotated[
        str,
        Field(
            title=_("english family name").title(),
            min_length=1,
            max_length=100,
        ),
    ]
    category_id: Annotated[
        str,
        StringConstraints(
            to_upper=True,
            pattern=re.compile(Category._pattern, re.IGNORECASE),
        ),
        Field(title=_("category id").title()),
    ]
    category_secondary: Annotated[
        str | None,
        StringConstraints(
            to_upper=True,
            pattern=re.compile(Category._pattern, re.IGNORECASE),
        ),
        Field(
            title=_("secondary category").title(),
            default=None,
        ),
    ]
    case_types: Annotated[
        list[str],
        Field(
            title=_("case type").title(),
            default_factory=list,
            max_length=100,
        ),
        duplicate_validator,
    ]
    case_types_en: Annotated[
        list[str],
        Field(
            title=_("english case type").title(),
            default_factory=list,
            max_length=100,
        ),
        duplicate_validator,
    ]
    stages: Annotated[
        list[ScriptStage],
        Field(
            title=_("stage").title(),
            min_length=1,
            max_length=100,
        ),
    ]
    revision_note: Annotated[
        str | None,
        Field(
            title=_("revision note").title(),
            default=None,
            max_length=1000,
            json_schema_extra={"multiline": True},
        ),
    ]
    revision_note_en: Annotated[
        str | None,
        Field(
            title=_("english revision note").title(),
            default=None,
            max_length=1000,
            json_schema_extra={"multiline": True},
        ),
    ]
    revision_summary: Annotated[
        str | None,
        Field(
            title=_("revision summary").title(),
            default=None,
            max_length=4000,
            json_schema_extra={"multiline": True},
        ),
    ]
    revision_summary_en: Annotated[
        str | None,
        Field(
            title=_("english revision summary").title(),
            default=None,
            max_length=4000,
            json_schema_extra={"multiline": True},
        ),
    ]
