from gettext import gettext as _
from pathlib import Path

import click

from ..models import Manifest
from ..utils.parsing import Parser
from .utils import add_comment, safe_pass


@click.command(
    "allocate-ids",
    help=_(
        "Assign stable UUIDv4 values for STIX objects that need them.\n\n"
        "Existing registry entries are kept. Missing keys are written to registry/stix-ids.yaml."
    ),
)
@click.argument(
    "paths",
    nargs=-1,
    type=click.Path(exists=True, path_type=Path),
)
@click.option(
    "-R",
    "-r",
    "--recursive",
    is_flag=True,
    help=_("Search recursively in subdirectories"),
)
@safe_pass
def allocate_ids(
    ctx: click.Context,
    paths: list[Path],
    recursive: bool,
    **kwargs,
):
    if not paths:
        ctx.fail(_("At least one path must be provided."))

    parser = Parser(
        Manifest(
            paths,
            recursive,
            lambda path, e: ctx.fail(
                _("{value!r} is not a valid file.").format(value=path.as_posix())
                + add_comment(e)
            ),
        ),
        allocate_ids=True,
    )
    # Touch every exported collection so missing registry keys are assigned.
    collections = (
        parser.stix.marking_definitions,
        parser.stix.identities,
        parser.stix.attack_patterns,
        parser.stix.course_of_actions,
        parser.stix.tools,
        parser.stix.notes,
        parser.stix.groupings,
        parser.stix.relationships,
        parser.stix.mitre_data_components,
        parser.stix.mitre_data_sources,
        parser.stix.mitre_tactics,
        parser.stix.mitre_matrix,
        parser.stix.DEFAULT_AUTHOR,
    )
    if not collections:
        ctx.fail(_("No STIX objects were produced."))
    parser.stix.registry.save_if_needed()
    click.echo(
        _("Wrote {count} STIX ID registry entries to {path!r}").format(
            count=len(parser.stix.registry.ids),
            path=parser.stix.registry.path.as_posix(),
        )
    )
