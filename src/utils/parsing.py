import json
import re
from collections import defaultdict
from datetime import datetime
from functools import cache, cached_property
from operator import itemgetter
from pathlib import Path
from typing import cast

from stix2 import (
    TLP_WHITE,
    AttackPattern,
    Bundle,
    CourseOfAction,
    Grouping,
    Identity,
    MarkingDefinition,
    Note,
    Relationship,
    StatementMarking,
    Tool,
)

from ..models import Category, Individual, Manifest, Organization
from .config import VERSION, get_settings
from .functions import to_kebab_case
from .sdo import MitreDataComponent, MitreDataSource, MitreMatrix, MitreTactic
from .stix_ids import IdRegistry, attack_pattern_id, course_of_action_id
from .vocabularies import IDENTITY_CLASS_ORGANIZATION

# STIX 2.1 external-reference allows only these properties.
_STIX_EXTERNAL_REFERENCE_FIELDS = (
    "source_name",
    "description",
    "url",
    "hashes",
    "external_id",
)


class Stix:

    def __init__(self, manifest: Manifest, *, allocate_ids: bool = False):
        self.manifest = manifest
        self.registry = IdRegistry(allocate=allocate_ids)
        self._id_map: dict[str, str] = {}
        author_alias = get_settings().author.alias or "NICS"
        self.DEFAULT_AUTHOR = Identity(
            id=self.registry.stix_id("identity", f"identity:{author_alias}"),
            name=get_settings().author.name,
            contact_information=get_settings().author.email,
            identity_class=IDENTITY_CLASS_ORGANIZATION,
            confidence=100,
            created=self.manifest.created,
            modified=self.manifest.modified,
        )
        self._id_map[author_alias] = self.DEFAULT_AUTHOR["id"]

    def _remember(self, framework_id: str, stix_id: str) -> str:
        self._id_map[framework_id] = stix_id
        return stix_id

    def _stix_external_references(self, item) -> list[dict]:
        """Return STIX 2.1 external references without framework-only fields.

        English descriptions stay in YAML and site JSON. They are omitted from
        the bundle because `description_en` is not a STIX 2.1 property.
        """
        refs = item.model_dump(mode="json", include=(field := "external_references"))[
            field
        ]
        cleaned = []
        for ref in refs:
            cleaned.append(
                {
                    key: value
                    for key, value in ref.items()
                    if key in _STIX_EXTERNAL_REFERENCE_FIELDS and value is not None
                }
            )
        return cleaned

    @cached_property
    def marking_definitions(self):
        """Custom Marking references, including TLP and our Copyright."""
        now_year = datetime.now().year
        start_year = min(
            (
                ts.year
                for ts in {
                    self.manifest.created,
                    self.manifest.modified,
                }
                if ts
            ),
            default=now_year,
        )
        end_year = max(
            (
                ts.year
                for ts in {
                    self.manifest.created,
                    self.manifest.modified,
                }
                if ts
            ),
            default=now_year,
        )
        return [
            # [TRAFFIC LIGHT PROTOCOL (TLP)](https://www.first.org/tlp)
            # TLP:WHITE and TLP:CLEAR share this STIX 2.1 marking id.
            TLP_WHITE,
            # Copyright / License
            MarkingDefinition(
                id=self.registry.stix_id(
                    "marking-definition", "marking-definition:copyright"
                ),
                definition=StatementMarking(
                    statement=(
                        f"Copyright © {start_year if start_year == end_year else f"{start_year}-{end_year}"}"
                        f" {self.DEFAULT_AUTHOR["name"]}"
                    )
                ),
                definition_type="statement",
                # Do not use `self._get_created_by_ref` which will cause an infinite loop.
                created_by_ref=self.DEFAULT_AUTHOR["id"],
                created=self.manifest.created,
            ),
        ]

    @cached_property
    def identities(self):
        """Individual and organizational contributors' identities."""
        return [
            Identity(
                id=self._remember(
                    contributor.id,
                    self.registry.stix_id("identity", f"identity:{contributor.id}"),
                ),
                name=contributor.name,
                description=contributor.description,
                external_references=self._stix_external_references(contributor),
                identity_class=contributor.identity_class,
                roles=contributor.roles,
                sectors=contributor.sectors,
                contact_information=contributor.contact_information,
                object_marking_refs=self.marking_definitions,
                # Do not use `self._get_created_by_ref` which will cause an infinite loop.
                created_by_ref=self.DEFAULT_AUTHOR["id"],
                created=contributor.created,
                modified=contributor.modified,
                revoked=contributor.revoked,
                confidence=100,
                custom_properties={
                    "x_opencti_aliases": [contributor.id],
                    **(
                        {
                            "x_opencti_firstname": contributor.firstname,
                            "x_opencti_lastname": contributor.lastname,
                        }
                        if isinstance(contributor, Individual)
                        else {"x_opencti_reliability": contributor.organization_type}
                    ),
                    "x_opencti_reliability": contributor.reliability,
                },
            )
            for contributor in self.manifest.contributors
        ]

    @cached_property
    def attack_patterns(self):
        kill_chain_name = to_kebab_case(get_settings().project_name)
        return [
            AttackPattern(
                allow_custom=True,
                id=self._remember(
                    technique.id,
                    attack_pattern_id(
                        get_settings().kill_chain_name,
                        technique.id,
                    ),
                ),
                name=f"[{technique.id}] {technique.name}",
                description=technique.description,
                external_references=self._stix_external_references(technique),
                aliases=[technique.id],
                object_marking_refs=self.marking_definitions,
                created_by_ref=self._get_created_by_ref(*technique.contributors),
                created=technique.created,
                modified=technique.modified,
                confidence=100,
                kill_chain_phases=[
                    {
                        "kill_chain_name": kill_chain_name,
                        "phase_name": (
                            to_kebab_case(tactic.name_en or tactic.name)
                            if (tactic := self.manifest.get_tactic(technique.tactic_id))
                            else technique.tactic_id
                        ),
                        "x_opencti_order": tactic.order,
                    }
                ],
                revoked=technique.revoked,
                custom_properties={
                    "x_mitre_contributors": list(
                        set(
                            self._get_contributor_name(contributor)
                            for contributor in technique.external_contributors
                        )
                    ),
                    "x_mitre_detection": technique.detection.description,
                    "x_mitre_is_subtechnique": bool(technique.parent_id),
                    "x_mitre_permissions_required": technique.permissions,
                    "x_mitre_platforms": technique.platforms,
                },
            )
            for technique in self.manifest.techniques
        ]

    @cached_property
    def course_of_actions(self):
        return [
            CourseOfAction(
                id=self._remember(
                    mitigation.id,
                    course_of_action_id(name=mitigation.name),
                ),
                name=mitigation.name,
                description=mitigation.description,
                external_references=self._stix_external_references(mitigation),
                object_marking_refs=self.marking_definitions,
                confidence=100,
                created_by_ref=self._get_created_by_ref(*mitigation.contributors),
                created=mitigation.created,
                modified=mitigation.modified,
                revoked=mitigation.revoked,
                custom_properties={
                    "x_mitre_contributors": list(
                        set(
                            self._get_contributor_name(contributor)
                            for contributor in mitigation.external_contributors
                        )
                    ),
                },
            )
            for mitigation in self.manifest.mitigations
        ]

    @cached_property
    def tools(self):
        kill_chain_name = to_kebab_case(get_settings().project_name)
        return [
            Tool(
                allow_custom=True,
                id=self._remember(
                    tool.id,
                    self.registry.stix_id("tool", f"tool:{tool.id}"),
                ),
                name=tool.name,
                description=tool.description,
                external_references=self._stix_external_references(tool),
                object_marking_refs=self.marking_definitions,
                confidence=100,
                created_by_ref=self._get_created_by_ref(*tool.contributors),
                created=tool.created,
                modified=tool.modified,
                tool_types=tool.tool_types,
                tool_version=tool.tool_version,
                kill_chain_phases=[
                    {
                        "kill_chain_name": kill_chain_name,
                        "phase_name": (
                            to_kebab_case(tactic.name_en or tactic.name)
                            if (tactic := self.manifest.get_tactic(technique.tactic_id))
                            else technique.tactic_id
                        ),
                        "x_opencti_order": tactic.order,
                    }
                    for technique in self.manifest.get_techniques(
                        tool_id=tool.id, include_meta=False
                    )
                ],
                revoked=tool.revoked,
                custom_properties={
                    "x_mitre_contributors": list(
                        set(
                            self._get_contributor_name(contributor)
                            for contributor in tool.external_contributors
                        )
                    ),
                    "x_mitre_platforms": tool.platforms,
                },
            )
            for tool in self.manifest.tools
        ]

    @cached_property
    def notes(self):
        return [
            Note(
                allow_custom=True,
                id=self._remember(
                    note.id,
                    self.registry.stix_id("note", f"note:{note.id}"),
                ),
                abstract=note.name,
                content=note.description,
                note_types=note.note_types,
                authors=[
                    author_ref
                    for contributor in note.contributors
                    if (author_ref := self._get_contributor_ref(contributor))
                ],
                object_refs=[
                    object_ref
                    for related_id in note.related_ids
                    if (object_ref := self._get_object_ref(related_id))
                ],
                external_references=self._stix_external_references(note),
                object_marking_refs=self.marking_definitions,
                confidence=100,
                created_by_ref=self._get_created_by_ref(*note.contributors),
                created=note.created,
                modified=note.modified,
                revoked=note.revoked,
                custom_properties={
                    "x_mitre_contributors": list(
                        set(
                            self._get_contributor_name(contributor)
                            for contributor in note.external_contributors
                        )
                    ),
                },
            )
            for note in self.manifest.notes
        ]

    def _script_grouping_description(self, script) -> str:
        """Build a Chinese grouping description that preserves stage order."""
        parts: list[str] = []
        if script.description:
            parts.append(script.description.strip())
        parts.append("階段：")
        for index, stage in enumerate(script.stages, start=1):
            parts.append(f"{index}. {stage.title}")
            if stage.description:
                parts.append(stage.description.strip())
            technique_ids = ", ".join(stage.techniques) if stage.techniques else "無"
            parts.append(f"手法：{technique_ids}")
        return "\n".join(parts)

    def _script_labels(self, script) -> list[str]:
        labels = [
            f"category:{script.category_id}",
            f"family:{script.family_id}",
        ]
        if script.category_secondary:
            labels.append(f"category-secondary:{script.category_secondary}")
        return sorted(labels)

    @cached_property
    def groupings(self):
        """Export scripts and fraud types as STIX grouping objects.

        Stage order is recovered from the numbered description. Spec relationship
        tables do not define grouping-to-attack-pattern links, and STIX 2.1 has
        no standard stage-order property, so this trial export does not add
        those relationships.
        """
        objects: list[Grouping] = []
        scripts = sorted(self.manifest.scripts, key=lambda item: item.id)
        for script in scripts:
            technique_ids: list[str] = []
            seen: set[str] = set()
            for stage in script.stages:
                for technique_id in stage.techniques:
                    if technique_id not in seen:
                        seen.add(technique_id)
                        technique_ids.append(technique_id)
            object_refs = [
                ref
                for technique_id in sorted(technique_ids)
                if (ref := self._get_technique_ref(technique_id))
            ]
            if not object_refs:
                continue
            objects.append(
                Grouping(
                    id=self._remember(
                        script.id,
                        self.registry.stix_id("grouping", f"grouping:{script.id}"),
                    ),
                    name=f"[{script.id}] {script.name}",
                    description=self._script_grouping_description(script),
                    context="unspecified",
                    object_refs=object_refs,
                    labels=self._script_labels(script),
                    external_references=self._stix_external_references(script),
                    object_marking_refs=self.marking_definitions,
                    confidence=100,
                    created_by_ref=self._get_created_by_ref(*script.contributors),
                    created=script.created,
                    modified=script.modified,
                    revoked=script.revoked,
                )
            )

        script_refs = {
            script.id: self._id_map[script.id]
            for script in scripts
            if script.id in self._id_map
        }
        categories = {category.id: category for category in self.manifest.categories}
        for category_id in Category._IDS:
            category = categories.get(category_id)
            if category is None:
                continue
            member_ids = sorted(
                script.id
                for script in scripts
                if script.category_id == category_id
                or script.category_secondary == category_id
            )
            object_refs = [
                script_refs[script_id]
                for script_id in member_ids
                if script_id in script_refs
            ]
            if not object_refs:
                continue
            objects.append(
                Grouping(
                    id=self._remember(
                        category.id,
                        self.registry.stix_id("grouping", f"grouping:{category.id}"),
                    ),
                    name=f"[{category.id}] {category.name}",
                    description=category.description,
                    context="unspecified",
                    object_refs=object_refs,
                    labels=[f"category:{category.id}"],
                    external_references=self._stix_external_references(category),
                    object_marking_refs=self.marking_definitions,
                    confidence=100,
                    created_by_ref=self._get_created_by_ref(*category.contributors),
                    created=category.created,
                    modified=category.modified,
                    revoked=category.revoked,
                )
            )
        return objects

    @cached_property
    def mitre_data_components(self):
        return [
            MitreDataComponent(
                id=self._remember(
                    component.id,
                    self.registry.stix_id(
                        "x-mitre-data-component",
                        f"x-mitre-data-component:{component.id}",
                    ),
                ),
                name=component.name,
                description=component.description,
                external_references=self._stix_external_references(component),
                object_marking_refs=self.marking_definitions,
                confidence=100,
                created_by_ref=self._get_created_by_ref(*component.contributors),
                created=component.created,
                modified=component.modified,
                revoked=component.revoked,
                custom_properties={
                    "x_mitre_contributors": list(
                        set(
                            self._get_contributor_name(contributor)
                            for contributor in component.external_contributors
                        )
                    ),
                    "x_mitre_data_source_ref": self._get_source_ref(
                        component.parent_id
                    ),
                },
            )
            for component in self.manifest.detection_components
        ]

    @cached_property
    def mitre_data_sources(self):
        return [
            MitreDataSource(
                id=self._remember(
                    source.id,
                    self.registry.stix_id(
                        "x-mitre-data-source", f"x-mitre-data-source:{source.id}"
                    ),
                ),
                name=source.name,
                description=source.description,
                external_references=self._stix_external_references(source),
                object_marking_refs=self.marking_definitions,
                confidence=100,
                created_by_ref=self._get_created_by_ref(*source.contributors),
                created=source.created,
                modified=source.modified,
                revoked=source.revoked,
                custom_properties={
                    "x_mitre_collection_layers": source.collection_layers,
                    "x_mitre_contributors": list(
                        set(
                            self._get_contributor_name(contributor)
                            for contributor in source.external_contributors
                        )
                    ),
                    "x_mitre_platforms": source.platforms,
                },
            )
            for source in self.manifest.detection_sources
        ]

    @cached_property
    def mitre_tactics(self):
        return [
            MitreTactic(
                id=self._remember(
                    tactic.id,
                    self.registry.stix_id(
                        "x-mitre-tactic", f"x-mitre-tactic:{tactic.id}"
                    ),
                ),
                name=tactic.name,
                description=tactic.description,
                external_references=self._stix_external_references(tactic),
                object_marking_refs=self.marking_definitions,
                confidence=100,
                created_by_ref=self._get_created_by_ref(*tactic.contributors),
                created=tactic.created,
                modified=tactic.modified,
                revoked=tactic.revoked,
                custom_properties={
                    "x_mitre_contributors": list(
                        set(
                            self._get_contributor_name(contributor)
                            for contributor in tactic.external_contributors
                        )
                    ),
                    "x_mitre_shortname": to_kebab_case(tactic.name_en or tactic.name),
                },
            )
            for tactic in self.manifest.tactics
        ]

    @cached_property
    def mitre_matrix(self):
        kill_chain_name = to_kebab_case(get_settings().project_name)
        return [
            MitreMatrix(
                allow_custom=True,
                id=self._remember(
                    kill_chain_name,
                    self.registry.stix_id(
                        "x-mitre-matrix", f"x-mitre-matrix:{kill_chain_name}"
                    ),
                ),
                name=get_settings().project_name,
                description=self.manifest.description,
                tactic_refs=self.mitre_tactics,
                object_marking_refs=self.marking_definitions,
                confidence=100,
                # Do not use `self._get_created_by_ref` which will cause an infinite loop.
                created_by_ref=self.DEFAULT_AUTHOR["id"],
                created=self.manifest.created,
                modified=self.manifest.modified,
                custom_properties={},
            )
        ] + [
            MitreMatrix(
                allow_custom=True,
                id=self._remember(
                    phase.id,
                    self.registry.stix_id(
                        "x-mitre-matrix", f"x-mitre-matrix:{phase.id}"
                    ),
                ),
                name=phase.name,
                description=phase.description,
                tactic_refs=[
                    tactic_ref
                    for tactic in self.manifest.get_tactics(phase.id)
                    if (tactic_ref := self._get_tactic_ref(tactic.id))
                ],
                object_marking_refs=self.marking_definitions,
                confidence=100,
                created_by_ref=self._get_created_by_ref(*phase.contributors),
                created=phase.created,
                modified=phase.modified,
                custom_properties={
                    "x_mitre_contributors": list(
                        set(
                            self._get_contributor_name(contributor)
                            for contributor in phase.external_contributors
                        )
                    ),
                },
            )
            for phase in self.manifest.phases
        ]

    @cached_property
    def relationships(self):
        relationships: list[Relationship] = []  # type: ignore[annotation-unchecked]
        for technique in self.manifest.techniques:
            if attack_pattern_ref := self._get_technique_ref(technique.id):
                relationships.extend(
                    Relationship(
                        id=self.registry.stix_id(
                            "relationship",
                            f"relationship:{(relationship_type := 'uses')}:{e.id}:{technique.id}",
                        ),
                        source_ref=tool_id,
                        target_ref=attack_pattern_ref,
                        description=e.description,
                        relationship_type=relationship_type,
                        created_by_ref=self._get_created_by_ref(
                            *technique.contributors
                        ),
                        created=technique.created,
                        modified=technique.modified,
                        revoked=technique.revoked,
                        object_marking_refs=self.marking_definitions,
                    )
                    for e in technique.tools
                    if (tool_id := self._get_tool_ref(e.id))
                )
                relationships.extend(
                    Relationship(
                        id=self.registry.stix_id(
                            "relationship",
                            f"relationship:{(relationship_type := 'mitigates')}:{e.id}:{technique.id}",
                        ),
                        source_ref=course_of_action_ref,
                        target_ref=attack_pattern_ref,
                        description=e.description,
                        relationship_type=relationship_type,
                        created_by_ref=self._get_created_by_ref(
                            *technique.contributors
                        ),
                        created=technique.created,
                        modified=technique.modified,
                        revoked=technique.revoked,
                        object_marking_refs=self.marking_definitions,
                    )
                    for e in technique.mitigations
                    if (course_of_action_ref := self._get_mitigation_ref(e.id))
                )
                if technique.detection:
                    relationships.extend(
                        Relationship(
                            allow_custom=True,
                            id=self.registry.stix_id(
                                "relationship",
                                f"relationship:{(relationship_type := 'detects')}:{e.id}:{technique.id}",
                            ),
                            source_ref=data_component_ref,
                            target_ref=attack_pattern_ref,
                            relationship_type=relationship_type,
                            description=e.description,
                            created_by_ref=self._get_created_by_ref(
                                *technique.contributors
                            ),
                            created=technique.created,
                            modified=technique.modified,
                            revoked=technique.revoked,
                            object_marking_refs=self.marking_definitions,
                        )
                        for e in technique.detection.items
                        if (data_component_ref := self._get_component_ref(e.id))
                    )
                if technique.parent_id and (
                    parent_attack_pattern_ref := self._get_technique_ref(
                        technique.parent_id
                    )
                ):
                    relationships.append(
                        Relationship(
                            id=self.registry.stix_id(
                                "relationship",
                                "relationship:"
                                f"{(relationship_type := 'subtechnique-of')}:"
                                f"{technique.id}:{technique.parent_id}",
                            ),
                            source_ref=attack_pattern_ref,
                            target_ref=parent_attack_pattern_ref,
                            relationship_type=relationship_type,
                            created_by_ref=self._get_created_by_ref(
                                *technique.contributors
                            ),
                            created=technique.created,
                            modified=technique.modified,
                            revoked=technique.revoked,
                            object_marking_refs=self.marking_definitions,
                        )
                    )

        return relationships

    @cache
    def _get_component_ref(self, object_id: str):
        _ = self.mitre_data_components
        return self._id_map.get(object_id)

    @cache
    def _get_contributor_name(self, contributor: str):
        """Returns the first matching identity name.

        If not found return the original input.
        """
        _ = self.identities
        if contributor in self._id_map:
            for identity in self.identities:
                if identity["id"] == self._id_map[contributor]:
                    return cast(str, identity["name"])
        return next(
            (
                cast(str, identity["name"])
                for identity in self.identities
                if contributor == identity["name"]
            ),
            contributor,
        )

    @cache
    def _get_contributor_ref(self, object_id: str):
        _ = self.identities
        return self._id_map.get(object_id)

    @cache
    def _get_created_by_ref(self, *contributors: str):
        """Returns the first matching contributors as the author.

        If not found return the default value.
        """
        _ = self.identities
        return next(
            (
                identity["id"]
                for contributor in contributors
                for identity in self.identities
                if contributor == identity["name"]
                or self._id_map.get(contributor) == identity["id"]
            ),
            self.DEFAULT_AUTHOR["id"],
        )

    @cache
    def _get_mitigation_ref(self, object_id: str):
        _ = self.course_of_actions
        return self._id_map.get(object_id)

    @cache
    def _get_object_ref(self, object_id: str):
        patterns, funcs = [], {}
        for t in self.manifest.mapping().values():
            if callable(func := getattr(self, f"_get_{t._type}_ref", None)):
                patterns.append(rf"(?P<{t._type}>{t._pattern})")
                funcs[t._type] = func
        else:
            return (
                next(
                    (funcs[k](object_id) for k, v in m.groupdict().items() if v),
                    None,
                )
                if patterns and (m := re.search("|".join(patterns), object_id))
                else None
            )

    @cache
    def _get_source_ref(self, object_id: str):
        _ = self.mitre_data_sources
        return self._id_map.get(object_id)

    @cache
    def _get_phase_ref(self, object_id: str):
        _ = self.mitre_matrix
        return self._id_map.get(object_id)

    @cache
    def _get_tactic_ref(self, object_id: str):
        _ = self.mitre_tactics
        return self._id_map.get(object_id)

    @cache
    def _get_technique_ref(self, object_id: str):
        _ = self.attack_patterns
        return self._id_map.get(object_id)

    @cache
    def _get_tool_ref(self, object_id: str):
        _ = self.tools
        return self._id_map.get(object_id)

    @cache
    def _get_script_ref(self, object_id: str):
        _ = self.groupings
        return self._id_map.get(object_id)

    @cache
    def _get_category_ref(self, object_id: str):
        _ = self.groupings
        return self._id_map.get(object_id)


class Parser:

    def __init__(self, manifest: Manifest, *, allocate_ids: bool = False):
        self.manifest = manifest
        self.stix = Stix(self.manifest, allocate_ids=allocate_ids)

    def to_stix(self) -> str:
        """Fetch JSON-formatted SITX bundle objects file.

        :returns: Path of bundle file.
        """
        bundle = Bundle(
            *self.stix.marking_definitions,
            *self.stix.identities,
            *self.stix.attack_patterns,
            *self.stix.course_of_actions,
            *self.stix.tools,
            *self.stix.notes,
            *self.stix.groupings,
            *self.stix.relationships,
            *self.stix.mitre_data_components,
            *self.stix.mitre_data_sources,
            *self.stix.mitre_tactics,
            *self.stix.mitre_matrix,
            *(
                []
                if any(
                    identity["id"] == self.stix.DEFAULT_AUTHOR["id"]
                    for identity in self.stix.identities
                )
                else [self.stix.DEFAULT_AUTHOR]
            ),
            allow_custom=True,
        )

        self.stix.registry.save_if_needed()
        self.stix.registry.raise_if_missing()

        filepath = get_settings().artifact_path
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(bundle.serialize(pretty=False, ensure_ascii=False, indent=4))

        return filepath

    def to_json(self):  # type: ignore[annotation-unchecked]
        """Fetch Markdown-formatted documents of the framework according to the bundle data.

        :returns: Storage path and content of each file.
        """
        grouped: defaultdict[str, list] = defaultdict(list)
        for k, v in Manifest.mapping().items():
            is_identity = v._group in (Individual._group, Organization._group)
            grouped[v._group].extend(
                {"type": v._type}
                | e.model_dump(
                    mode="json",
                    by_alias=True,
                    context={"as_relative_url": True, "exclude_self": True},
                )
                for e in cast(list, getattr(self.manifest, k))
                if isinstance(e, v)
                and (e.id != get_settings().author.alias if is_identity else True)
            )

        for group, items in grouped.items():
            filepath = get_settings().get_file_path(f"{group}.json")
            filepath.parent.mkdir(parents=True, exist_ok=True)
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(
                    sorted(items, key=itemgetter("id")), f, ensure_ascii=False, indent=4
                )

        version_path = get_settings().get_file_path("version.json")
        version_path.parent.mkdir(parents=True, exist_ok=True)
        with open(version_path, "w", encoding="utf-8") as f:
            json.dump({"version": VERSION}, f, ensure_ascii=False, indent=4)

        evidence_src = (
            Path(__file__).resolve().parents[2] / "evidence" / "165-2026" / "site.json"
        )
        if evidence_src.exists():
            evidence_path = get_settings().get_file_path("evidence.json")
            evidence_path.write_text(
                evidence_src.read_text(encoding="utf-8"), encoding="utf-8"
            )

        return get_settings().get_file_path()
