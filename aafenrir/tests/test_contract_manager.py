"""Tests for the contract manager."""

# Standard Library
import json
from datetime import timedelta
from unittest.mock import patch

# Third Party
import pook

# Django
from django.db import IntegrityError
from django.test import TestCase
from django.utils import timezone

# Alliance Auth
from esi.models import Token

# Alliance Auth (External Libs)
from evesde_factory.allianceauth import EveCharacterFactory, EveCorporationInfoFactory

# AA Fenrir
from aafenrir.helpers.choice import Status
from aafenrir.models import Contract, ContractCustomerNotification, ContractHandler
from aafenrir.providers import logger, spec_file
from aafenrir.tests import AuthTestCase
from aafenrir.tests.testdata.factory import UserMainFactory
from aafenrir.tests.testdata.fenrir import ContractHandlerFactory, LocationFactory

MODEL_PATH = "aafenrir.models.fenrir"
ESI_URL = "https://esi.evetech.net"
ESI_DATE_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
ESI_STATUS = json.loads(spec_file.read_text(encoding="utf-8"))["components"]["schemas"][
    "CorporationsCorporationIdContractsGet"
]["items"]["properties"]["status"]["enum"]


class TestStatusChoices(TestCase):
    def test_should_match_status_values_of_esi(self):
        self.assertCountEqual(Status.values, ESI_STATUS)


class TestUpdateCorporationContract(AuthTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        handler_user = UserMainFactory(scopes=ContractHandler.get_esi_scopes())
        cls.handler = ContractHandlerFactory(
            character=handler_user.character_ownerships.get()
        )
        cls.issuer = cls.user.profile.main_character
        cls.location = LocationFactory()

    def setUp(self):
        self.addCleanup(pook.reset)

    def _esi_contract(self, status: str, contract_id: int = 1, **kwargs) -> dict:
        """Return a contract as ESI reports it."""
        date_issued = timezone.now()
        return {
            "acceptor_id": 0,
            "assignee_id": self.handler.organization.eve_id,
            "availability": "personal",
            "collateral": 1_000_000_000.0,
            "contract_id": contract_id,
            "date_expired": (date_issued + timedelta(days=7)).strftime(ESI_DATE_FORMAT),
            "date_issued": date_issued.strftime(ESI_DATE_FORMAT),
            "days_to_complete": 3,
            "end_location_id": self.location.id,
            "for_corporation": False,
            "issuer_corporation_id": self.issuer.corporation_id,
            "issuer_id": self.issuer.character_id,
            "reward": 50_000_000.0,
            "start_location_id": self.location.id,
            "status": status,
            "title": "",
            "type": "courier",
            "volume": 100_000.0,
            **kwargs,
        }

    def _update_contracts(self, *contracts: dict) -> None:
        """Update the contracts of the handler, with ESI reporting the given ones."""
        corporation_id = self.handler.organization.eve_id
        pook.get(
            f"{ESI_URL}/corporations/{corporation_id}/contracts",
            reply=200,
            response_json=list(contracts),
        )
        ContractHandler.objects.update_corporation_contract(corporation_id)

    @pook.on
    def test_should_store_every_status_from_esi(self):
        # Test Action
        self._update_contracts(
            *(
                self._esi_contract(status, contract_id)
                for contract_id, status in enumerate(ESI_STATUS, start=1)
            )
        )

        # Expected Result
        for contract_id, status in enumerate(ESI_STATUS, start=1):
            with self.subTest(status=status):
                contract = Contract.objects.get(contract_id=contract_id)
                self.assertEqual(contract.status, status)
                self.assertTrue(contract.get_status_display())

    @pook.on
    def test_should_count_outstanding_contract_as_pending(self):
        # Test Action
        self._update_contracts(self._esi_contract("outstanding"))

        # Expected Result
        self.assertEqual(Contract.objects.get().status, Status.OUTSTANDING)
        self.assertEqual(Contract.objects.pending_count(), 1)

    @pook.on
    def test_should_count_cancelled_contract_as_completed(self):
        # Test Action
        self._update_contracts(self._esi_contract("cancelled"))

        # Expected Result
        contract = Contract.objects.get()
        self.assertEqual(contract.status, Status.CANCELLED)
        self.assertTrue(contract.is_completed)
        self.assertFalse(Contract.objects.filter_not_completed().exists())

    @pook.on
    def test_should_move_stored_contract_on_to_in_progress(self):
        # Test Data
        acceptor = EveCharacterFactory()
        pook.post(
            f"{ESI_URL}/universe/names",
            reply=200,
            response_json=[
                {
                    "category": "character",
                    "id": acceptor.character_id,
                    "name": acceptor.character_name,
                }
            ],
        )
        self._update_contracts(self._esi_contract("outstanding"))

        # Test Action
        self._update_contracts(
            self._esi_contract("in_progress", acceptor_id=acceptor.character_id)
        )

        # Expected Result
        contract = Contract.objects.get()
        self.assertEqual(contract.status, Status.IN_PROGRESS)
        self.assertEqual(contract.acceptor, acceptor)
        self.assertEqual(
            contract.acceptor_corporation.corporation_id, acceptor.corporation_id
        )

    @pook.on
    def test_should_store_corporation_as_acceptor(self):
        # Test Data
        acceptor_corporation = EveCorporationInfoFactory()
        pook.post(
            f"{ESI_URL}/universe/names",
            reply=200,
            response_json=[
                {
                    "category": "corporation",
                    "id": acceptor_corporation.corporation_id,
                    "name": acceptor_corporation.corporation_name,
                }
            ],
        )

        # Test Action
        self._update_contracts(
            self._esi_contract(
                "in_progress", acceptor_id=acceptor_corporation.corporation_id
            )
        )

        # Expected Result
        contract = Contract.objects.get()
        self.assertEqual(contract.status, Status.IN_PROGRESS)
        self.assertIsNone(contract.acceptor)
        self.assertEqual(contract.acceptor_corporation, acceptor_corporation)

    @pook.on
    @patch(f"{MODEL_PATH}.send_user_notification")
    def test_should_notify_pilots_and_customer_about_new_outstanding_contract(
        self, mock_notification
    ):
        # Test Data
        self._update_contracts(self._esi_contract("outstanding"))

        # Test Action
        Contract.objects.send_notifications(rate_limited=False)

        # Expected Result
        notified_users = [
            call.kwargs["user_id"] for call in mock_notification.delay.call_args_list
        ]
        self.assertCountEqual(notified_users, [self.superuser.id, self.user.id])
        for call in mock_notification.delay.call_args_list:
            self.assertIsInstance(call.kwargs["title"], str)
        contract = Contract.objects.get()
        self.assertIsNotNone(contract.date_notified)
        self.assertTrue(
            ContractCustomerNotification.objects.filter(
                contract=contract, status=Status.OUTSTANDING
            ).exists()
        )


class TestUpdateCorporationContractWithoutToken(AuthTestCase):
    def setUp(self):
        self.addCleanup(pook.reset)

    @pook.on
    def test_should_skip_update_when_handler_has_no_valid_token(self):
        # Test Data
        handler_user = UserMainFactory(scopes=ContractHandler.get_esi_scopes())
        handler = ContractHandlerFactory(
            character=handler_user.character_ownerships.get()
        )
        # Token without the contract scope, e.g. scope removed on re-login
        for token in Token.objects.filter(user=handler_user):
            token.scopes.clear()
        last_sync = handler.last_sync

        # Test Action
        with self.assertLogs(logger.logger, level="WARNING") as logs:
            ContractHandler.objects.update_corporation_contract(
                handler.organization.eve_id
            )

        # Expected Result
        self.assertIn("No valid token found", logs.output[0])
        handler.refresh_from_db()
        self.assertEqual(handler.last_sync, last_sync)
        self.assertFalse(Contract.objects.exists())

    @pook.on
    def test_should_skip_update_when_handler_has_no_character(self):
        # Test Data
        handler = ContractHandlerFactory()
        last_sync = handler.last_sync

        # Test Action
        with self.assertLogs(logger.logger, level="WARNING") as logs:
            ContractHandler.objects.update_corporation_contract(
                handler.organization.eve_id
            )

        # Expected Result
        self.assertIn("No character set", logs.output[0])
        handler.refresh_from_db()
        self.assertEqual(handler.last_sync, last_sync)

    @pook.on
    @patch(f"{MODEL_PATH}.ContractHandler.get_token")
    def test_should_skip_update_when_invalid_token_cannot_be_deleted(
        self, mock_get_token
    ):
        # Test Data
        handler_user = UserMainFactory(scopes=ContractHandler.get_esi_scopes())
        handler = ContractHandlerFactory(
            character=handler_user.character_ownerships.get()
        )
        mock_get_token.side_effect = IntegrityError("Cannot delete token")

        # Test Action
        with self.assertLogs(logger.logger, level="WARNING") as logs:
            ContractHandler.objects.update_corporation_contract(
                handler.organization.eve_id
            )

        # Expected Result
        self.assertIn("Could not delete invalid token", logs.output[0])
        self.assertFalse(Contract.objects.exists())
