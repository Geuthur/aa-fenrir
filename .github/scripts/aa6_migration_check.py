"""
Seed and verify AA Fenrir data across the Alliance Auth 5 -> 6 database upgrade.

Usage (from the repository root, DJANGO_SETTINGS_MODULE must be set):
    python .github/scripts/aa6_migration_check.py seed <snapshot.json>
    python .github/scripts/aa6_migration_check.py verify <snapshot.json>

``seed`` runs under Alliance Auth 5 after ``migrate``: it creates test data and
writes a snapshot of it. ``verify`` runs under Alliance Auth 6 after ``migrate``
and compares the data in the database against that snapshot. Records are keyed
by EVE IDs, not by database IDs, because Alliance Auth 6 switches the primary
key of EveCharacter (and EveCorporationInfo) to the EVE ID.
"""

# Standard Library
import json
import os
import sys
from datetime import datetime, timezone
from decimal import Decimal

# The repository root holds the testauth settings package
sys.path.insert(0, os.getcwd())

# Django
import django  # noqa: E402

django.setup()

# AA Fenrir
from aafenrir.helpers.choice import (  # noqa: E402
    Category,
    DangerLevel,
    ServiceType,
    Status,
)
from aafenrir.models import (  # noqa: E402
    Contract,
    ContractCustomerNotification,
    ContractHandler,
    EveEntity,
    Location,
    RoutePreset,
    RouteSystem,
    UserSettings,
)

CORPORATIONS = [
    # (corporation_id, corporation_name)
    (98000001, "Migration Freight One"),
    (98000002, "Migration Freight Two"),
]
CHARACTERS = [
    # (character_id, character_name, index of the corporation)
    (90000001, "Migration Pilot One", 0),
    (90000002, "Migration Pilot Two", 1),
    (90000003, "Migration Pilot Three", 1),
]
SYSTEMS = [30000001, 30000002, 30000003]
ISSUED = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
EXPIRED = datetime(2026, 1, 8, 12, 0, tzinfo=timezone.utc)
ACCEPTED = datetime(2026, 1, 2, 12, 0, tzinfo=timezone.utc)


def _iso(value):
    return value.astimezone(timezone.utc).isoformat() if value else None


def snapshot() -> dict:
    """Return the app data in the database, keyed by EVE IDs."""
    handlers = []
    for handler in ContractHandler.objects.select_related(
        "organization", "character__character"
    ).order_by("organization__eve_id"):
        handlers.append(
            {
                "organization_id": handler.organization.eve_id,
                "organization_name": handler.organization.name,
                "character_id": (
                    handler.character.character.character_id
                    if handler.character
                    else None
                ),
                "version_hash": handler.version_hash,
            }
        )

    contracts = []
    for contract in Contract.objects.select_related(
        "handler",
        "issuer",
        "issuer_corporation",
        "acceptor",
        "acceptor_corporation",
        "start_location",
        "end_location",
    ).order_by("handler__organization__eve_id", "contract_id"):
        contracts.append(
            {
                "handler": contract.handler.organization_id,
                "contract_id": contract.contract_id,
                "issuer_id": contract.issuer.character_id,
                "issuer_name": contract.issuer.character_name,
                "issuer_corporation_id": contract.issuer_corporation.corporation_id,
                "issuer_corporation_name": (
                    contract.issuer_corporation.corporation_name
                ),
                "acceptor_id": (
                    contract.acceptor.character_id if contract.acceptor else None
                ),
                "acceptor_corporation_id": (
                    contract.acceptor_corporation.corporation_id
                    if contract.acceptor_corporation
                    else None
                ),
                "start_location": [
                    contract.start_location_id,
                    contract.start_location.name,
                ],
                "end_location": [
                    contract.end_location_id,
                    contract.end_location.name,
                ],
                "status": contract.status,
                "title": contract.title,
                "collateral": contract.collateral,
                "reward": contract.reward,
                "volume": contract.volume,
                "for_corporation": contract.for_corporation,
                "days_to_complete": contract.days_to_complete,
                "date_issued": _iso(contract.date_issued),
                "date_expired": _iso(contract.date_expired),
                "date_accepted": _iso(contract.date_accepted),
                "notifications": sorted(
                    ContractCustomerNotification.objects.filter(
                        contract=contract
                    ).values_list("status", flat=True)
                ),
            }
        )

    presets = []
    for preset in RoutePreset.objects.select_related(
        "origin_system", "destination_system", "assign_corp"
    ).order_by("name"):
        presets.append(
            {
                "name": preset.name,
                "origin_system": preset.origin_system_id,
                "destination_system": preset.destination_system_id,
                "cyno_waypoints": sorted(
                    preset.cyno_waypoints.values_list("id", flat=True)
                ),
                "assign_corp": preset.assign_corp_id,
                "service_type": preset.service_type,
                "danger_level": preset.danger_level,
                "is_cyno_route": preset.is_cyno_route,
                "max_volume": preset.max_volume,
                "max_collateral": preset.max_collateral,
                "base_fee": preset.base_fee,
                "fee_per_ly": str(preset.fee_per_ly),
                "collateral_percent": str(preset.collateral_percent),
            }
        )

    data = {
        "handlers": handlers,
        "contracts": contracts,
        "presets": presets,
        "route_systems": sorted(
            RouteSystem.objects.values_list("system_id", flat=True)
        ),
        "user_settings": sorted(
            UserSettings.objects.values_list("user__username", "disable_notifications")
        ),
        "locations": sorted(Location.objects.values_list("id", "name")),
    }
    # JSON round trip, so tuples and lists compare equal
    return json.loads(json.dumps(data))


def seed(path: str) -> None:
    """Create test data under Alliance Auth 5 and write the snapshot."""
    # Alliance Auth (External Libs)
    from evesde_factory.allianceauth import (
        EveCharacterFactory,
        EveCorporationInfoFactory,
        UserFactory,
    )
    from evesde_factory.eve_sde import SolarSystemFactory
    from evesde_factory.utils import add_character_to_user

    corporations = [
        EveCorporationInfoFactory(corporation_id=corp_id, corporation_name=name)
        for corp_id, name in CORPORATIONS
    ]
    characters = [
        EveCharacterFactory(
            character_id=character_id,
            character_name=name,
            corporation=corporations[corp_index],
        )
        for character_id, name, corp_index in CHARACTERS
    ]
    systems = [SolarSystemFactory(id=system_id) for system_id in SYSTEMS]

    # The handler of corporation one syncs with a character ownership
    user = UserFactory(username="migration_user")
    ownership = add_character_to_user(user, characters[0], is_main=True)
    UserSettings.objects.update_or_create(
        user=user, defaults={"disable_notifications": True}
    )

    handlers = []
    for (corp_id, name), corp_index in zip(CORPORATIONS, range(len(CORPORATIONS))):
        organization = EveEntity.objects.create(
            eve_id=corp_id, category="corporation", name=name
        )
        handlers.append(
            ContractHandler.objects.create(
                organization=organization,
                character=ownership if corp_index == 0 else None,
                version_hash=f"hash{corp_index}",
            )
        )

    jita = Location.objects.create(
        id=60003760,
        category_id=Category.STATION_ID,
        name="Migration Station",
        solar_system_id=SYSTEMS[0],
    )
    citadel = Location.objects.create(
        id=1000000000001,
        category_id=Category.STRUCTURE_ID,
        name="Migration Citadel",
        solar_system_id=SYSTEMS[1],
    )

    # Contract 1: outstanding, issued by a character (corporation one)
    # Contract 2: in progress, accepted by a character and a corporation
    # Contract 3: finished for a corporation, without acceptor character
    contract_values = [
        (handlers[0], 5001, Status.OUTSTANDING, 0, None, None, False),
        (
            handlers[0],
            5002,
            Status.IN_PROGRESS,
            1,
            characters[2],
            corporations[1],
            False,
        ),
        (handlers[1], 5003, Status.FINISHED, 2, None, corporations[0], True),
    ]
    contracts = []
    for (
        handler,
        contract_id,
        status,
        index,
        acceptor,
        acceptor_corp,
        for_corp,
    ) in contract_values:
        contracts.append(
            Contract.objects.create(
                handler=handler,
                contract_id=contract_id,
                status=status,
                issuer=characters[index],
                issuer_corporation=corporations[CHARACTERS[index][2]],
                acceptor=acceptor,
                acceptor_corporation=acceptor_corp,
                start_location=jita,
                end_location=citadel,
                collateral=1_000_000_000.0 + index,
                reward=50_000_000.0 + index,
                volume=100_000.0 + index,
                for_corporation=for_corp,
                days_to_complete=3 + index,
                date_issued=ISSUED,
                date_expired=EXPIRED,
                date_accepted=ACCEPTED if acceptor_corp else None,
                title=f"Migration contract {index}",
            )
        )
    ContractCustomerNotification.objects.create(
        contract=contracts[1], status=Status.OUTSTANDING, date_notified=ISSUED
    )
    ContractCustomerNotification.objects.create(
        contract=contracts[1], status=Status.IN_PROGRESS, date_notified=ACCEPTED
    )

    for system in systems:
        RouteSystem.objects.create(system=system)
    preset = RoutePreset.objects.create(
        name="Migration Route",
        origin_system=systems[0],
        destination_system=systems[2],
        service_type=ServiceType.JUMPFREIGHTER,
        danger_level=DangerLevel.SAFE,
        is_cyno_route=True,
        max_volume=360_000,
        max_collateral=5_000_000_000,
        base_fee=7_000_000,
        fee_per_ly=Decimal("1500000"),
        collateral_percent=Decimal("0.0100"),
        assign_corp=handlers[0],
    )
    preset.cyno_waypoints.set([systems[1]])
    RoutePreset.objects.create(
        name="Migration Route Unassigned",
        origin_system=systems[2],
        destination_system=systems[0],
        service_type=ServiceType.FREIGHTER,
        danger_level=DangerLevel.SAFE,
    )

    data = snapshot()
    expected = {
        "handlers": len(CORPORATIONS),
        "contracts": len(contract_values),
        "presets": 2,
        "route_systems": len(SYSTEMS),
        "user_settings": 1,
        "locations": 2,
    }
    counts = {key: len(data[key]) for key in expected}
    if counts != expected:
        sys.exit(f"Seed failed: expected {expected}, got {counts}")
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
    print(f"Seeded {counts}, snapshot written to {path}")


def verify(path: str) -> None:
    """Compare the data under Alliance Auth 6 with the snapshot."""
    with open(path, encoding="utf-8") as file:
        expected = json.load(file)
    actual = snapshot()
    if actual != expected:
        print("Expected:", json.dumps(expected, indent=2))
        print("Actual:", json.dumps(actual, indent=2))
        sys.exit("Data changed during the Alliance Auth 6 migration")

    # Alliance Auth 6 uses the EVE ID as primary key of the eveonline models
    for contract in Contract.objects.select_related("issuer", "issuer_corporation"):
        if contract.issuer.pk != contract.issuer.character_id:
            sys.exit(
                f"EveCharacter {contract.issuer.character_id} has pk "
                f"{contract.issuer.pk}, expected the EVE character ID"
            )
        if contract.issuer_corporation.pk != contract.issuer_corporation.corporation_id:
            sys.exit(
                f"EveCorporationInfo {contract.issuer_corporation.corporation_id} "
                f"has pk {contract.issuer_corporation.pk}, expected the EVE ID"
            )
    print(f"Verified {len(actual['contracts'])} contracts, all data preserved")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("seed", "verify"):
        sys.exit(__doc__)
    {"seed": seed, "verify": verify}[sys.argv[1]](sys.argv[2])
