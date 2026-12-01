from __future__ import annotations

import json
import typing as t
from unittest import TestCase, mock

import sift
from sift.exceptions import ApiException

GET_URL = "https://api.sift.com/v3/accounts/ACCT/global_profile/users/"
LOOKUP_URL = "https://api.sift.com/v3/accounts/ACCT/global_profile/lookup"

FULL_RESPONSE = {
    "status": 0,
    "error_message": "OK",
    "lookback_months": 12,
    "unknown_future_field": 1,
    "profile_summary": {
        "identity_found": True,
        "has_links": True,
        "link_count": 7,
        "linked_accounts_count_per_industry": {"finances": 3, "internet": 4},
    },
    "identity_age": {
        "oldest_account_age_timestamp": 1500000000,
        "newest_account_age_timestamp": 1700000000,
        "average_account_age_timestamp": 1600000000,
    },
    "user_decisions": {
        "total": 5,
        "blocked": 1,
        "watched": 1,
        "accepted": 3,
        "manual": 2,
        "auto": 3,
        "last_type": "ACCEPT",
        "last_timestamp": 1700000001,
    },
    "chargebacks": {
        "total": 2,
        "fraudulent": 1,
        "other": 1,
        "last_timestamp": 1700000002,
        "last_fraudulent_timestamp": 1700000003,
    },
    "orders": {
        "total": 9,
        "blocked": 1,
        "watched": 1,
        "accepted": 7,
        "last_timestamp": 1700000004,
        "last_blocked_timestamp": 1700000005,
    },
    "transactions": {
        "total": 8,
        "failed_fraud": 1,
        "failed_other": 2,
        "successful": 5,
        "last_timestamp": 1700000006,
        "last_failed_fraud_timestamp": 1700000007,
    },
    "locations": {
        "unique_billing_addresses": 2,
        "unique_shipping_addresses": 3,
        "distinct_countries_count": 2,
        "distinct_regions_count": 3,
        "location_connected_accounts": [
            {"city": "Phoenix", "region": "AZ", "country": "US"}
        ],
    },
}

NOT_FOUND_RESPONSE = {
    "status": 0,
    "error_message": "OK",
    "lookback_months": 12,
    "profile_summary": {
        "identity_found": False,
        "has_links": False,
        "link_count": 0,
        "linked_accounts_count_per_industry": {},
    },
    "identity_age": None,
    "user_decisions": None,
    "chargebacks": None,
    "orders": None,
    "transactions": None,
    "locations": None,
}


def mock_http(body: dict[str, t.Any], status_code: int = 200) -> mock.Mock:
    response = mock.Mock()
    response.content = json.dumps(body)
    response.json.return_value = body
    response.status_code = status_code
    response.headers = {"content-type": "application/json; charset=UTF-8"}
    return response


class TestGlobalProfile(TestCase):
    def setUp(self) -> None:
        self.client = sift.Client(
            api_key="a_fake_test_api_key", account_id="ACCT"
        )

    # ---- get_global_profile ----

    def test_get_sends_no_params_by_default(self) -> None:
        with mock.patch.object(self.client.session, "get") as get:
            get.return_value = mock_http(FULL_RESPONSE)
            self.client.get_global_profile("user 1/a", timeout=5)
            get.assert_called_once_with(
                GET_URL + "user%201%2Fa",
                params={},
                headers=mock.ANY,
                auth=mock.ANY,
                timeout=5,
            )

    def test_get_sends_params_when_set(self) -> None:
        with mock.patch.object(self.client.session, "get") as get:
            get.return_value = mock_http(FULL_RESPONSE)
            self.client.get_global_profile(
                "u1", global_only=True, include_own_data=False
            )
            self.assertEqual(
                get.call_args.kwargs["params"],
                {"global_only": "true", "include_own_data": "false"},
            )

    def test_get_sends_only_the_param_that_was_set(self) -> None:
        with mock.patch.object(self.client.session, "get") as get:
            get.return_value = mock_http(FULL_RESPONSE)
            self.client.get_global_profile("u1", global_only=False)
            self.assertEqual(
                get.call_args.kwargs["params"], {"global_only": "false"}
            )

    def test_account_id_is_percent_encoded(self) -> None:
        client = sift.Client(api_key="a_fake_test_api_key", account_id="A/B c")
        with mock.patch.object(client.session, "get") as get:
            get.return_value = mock_http(FULL_RESPONSE)
            client.get_global_profile("u1")
            self.assertEqual(
                get.call_args.args[0],
                "https://api.sift.com/v3/accounts/A%2FB%20c"
                "/global_profile/users/u1",
            )

    def test_get_uses_basic_auth(self) -> None:
        with mock.patch.object(self.client.session, "get") as get:
            get.return_value = mock_http(FULL_RESPONSE)
            self.client.get_global_profile("u1")
            auth = get.call_args.kwargs["auth"]
            self.assertEqual(auth.username, "a_fake_test_api_key")

    def test_get_blank_user_id(self) -> None:
        for bad in ("", "   ", None):
            with self.subTest(user_id=bad):
                with self.assertRaises(ValueError):
                    self.client.get_global_profile(bad)  # type: ignore[arg-type]

    def test_get_full_response(self) -> None:
        with mock.patch.object(self.client.session, "get") as get:
            get.return_value = mock_http(FULL_RESPONSE)
            response = self.client.get_global_profile("u1")
        self.assertIsInstance(response, sift.client.Response)
        self.assertTrue(response.is_ok())
        assert isinstance(response.body, dict)
        self.assertEqual(response.body["orders"]["total"], 9)
        self.assertEqual(
            response.body["locations"]["location_connected_accounts"][0][
                "region"
            ],
            "AZ",
        )

    def test_get_identity_not_found(self) -> None:
        with mock.patch.object(self.client.session, "get") as get:
            get.return_value = mock_http(NOT_FOUND_RESPONSE)
            response = self.client.get_global_profile("u1")
        assert isinstance(response.body, dict)
        self.assertFalse(response.body["profile_summary"]["identity_found"])
        for key in (
            "identity_age",
            "user_decisions",
            "chargebacks",
            "orders",
            "transactions",
            "locations",
        ):
            self.assertIsNone(response.body[key])

    def test_get_error_body(self) -> None:
        body = {
            "status": 53,
            "error_message": "denied",
            "error_code": "PERMISSION_DENIED",
        }
        with mock.patch.object(self.client.session, "get") as get:
            get.return_value = mock_http(body, status_code=400)
            with self.assertRaises(ApiException) as ctx:
                self.client.get_global_profile("u1")
        self.assertEqual(ctx.exception.api_status, 53)

    # ---- get_global_profile_by_attributes ----

    def lookup(self, **kwargs: t.Any) -> mock.Mock:
        with mock.patch.object(self.client.session, "post") as post:
            post.return_value = mock_http(FULL_RESPONSE)
            self.client.get_global_profile_by_attributes(**kwargs)
            return post

    def test_lookup_email_only_omits_phone_and_params(self) -> None:
        post = self.lookup(email="  Buyer@Example.com ", timeout=5)
        post.assert_called_once_with(
            LOOKUP_URL,
            data=json.dumps({"email": "Buyer@Example.com"}),
            params={},
            headers=mock.ANY,
            auth=mock.ANY,
            timeout=5,
        )
        headers = post.call_args.kwargs["headers"]
        self.assertEqual(headers["Content-type"], "application/json")

    def test_lookup_blank_phone_omitted(self) -> None:
        for blank in (None, "", "   "):
            with self.subTest(phone=blank):
                post = self.lookup(email="a@b.com", phone=blank)
                self.assertEqual(
                    json.loads(post.call_args.kwargs["data"]),
                    {"email": "a@b.com"},
                )

    def test_lookup_sends_stripped_e164_phone(self) -> None:
        cases = {
            "+14806918794": "+14806918794",
            "+442071838750": "+442071838750",
            "+61291234567": "+61291234567",
            "+1 (480) 691-8794": "+14806918794",
            "+44.20.7183.8750": "+442071838750",
        }
        for raw, expected in cases.items():
            with self.subTest(phone=raw):
                post = self.lookup(email="a@b.com", phone=raw)
                self.assertEqual(
                    json.loads(post.call_args.kwargs["data"]),
                    {"email": "a@b.com", "phone": expected},
                )

    def test_lookup_global_only(self) -> None:
        post = self.lookup(email="a@b.com", global_only=True)
        self.assertEqual(
            post.call_args.kwargs["params"], {"global_only": "true"}
        )
        post = self.lookup(email="a@b.com", global_only=False)
        self.assertEqual(
            post.call_args.kwargs["params"], {"global_only": "false"}
        )

    def test_lookup_invalid_email(self) -> None:
        for bad in (None, "", "   \t", "a" * 321):
            with self.subTest(email=bad):
                with mock.patch.object(self.client.session, "post") as post:
                    with self.assertRaises(ValueError):
                        self.client.get_global_profile_by_attributes(
                            email=bad  # type: ignore[arg-type]
                        )
                    post.assert_not_called()

    def test_lookup_email_max_length_ok(self) -> None:
        self.lookup(email="a" * 320)

    def test_lookup_phone_only_is_invalid(self) -> None:
        with self.assertRaises(TypeError):
            self.client.get_global_profile_by_attributes(  # type: ignore[call-arg]
                phone="+14806918794"
            )
        with self.assertRaises(ValueError):
            self.client.get_global_profile_by_attributes(
                email="", phone="+14806918794"
            )

    def test_lookup_invalid_phone(self) -> None:
        bad_phones: list[t.Any] = [
            "14806918794",  # no +
            "(480) 691-8794",  # national
            "001 480 691 8794",  # international prefix
            "+1480691",  # too short (6 digits)
            "+1234567",  # 7 digits
            "+1234567890123456",  # 16 digits
            "+0123456789",  # leading +0
            "+1480ABC8794",  # letters
            "+\u0661\u0664\u0668\u0660\u0666\u0669\u0661\u0668\u0667\u0669\u0664",  # non-ASCII digits
            14806918794,  # not a string
        ]
        for bad in bad_phones:
            with self.subTest(phone=bad):
                with mock.patch.object(self.client.session, "post") as post:
                    with self.assertRaises(ValueError) as ctx:
                        self.client.get_global_profile_by_attributes(
                            email="a@b.com", phone=bad
                        )
                    self.assertIn("phone", str(ctx.exception))
                    self.assertIn("+14806918794", str(ctx.exception))
                    post.assert_not_called()

    def test_lookup_phone_length_bounds(self) -> None:
        self.lookup(email="a@b.com", phone="+12345678")  # 8 digits
        self.lookup(email="a@b.com", phone="+123456789012345")  # 15 digits

    def test_lookup_not_found_response(self) -> None:
        with mock.patch.object(self.client.session, "post") as post:
            post.return_value = mock_http(NOT_FOUND_RESPONSE)
            response = self.client.get_global_profile_by_attributes(
                email="a@b.com"
            )
        assert isinstance(response.body, dict)
        self.assertIsNone(response.body["orders"])

    def test_lookup_error_body(self) -> None:
        body = {
            "status": 55,
            "error_message": "bad",
            "error_code": "INVALID_PARAMETER",
        }
        with mock.patch.object(self.client.session, "post") as post:
            post.return_value = mock_http(body, status_code=400)
            with self.assertRaises(ApiException) as ctx:
                self.client.get_global_profile_by_attributes(email="a@b.com")
        self.assertEqual(ctx.exception.api_status, 55)
