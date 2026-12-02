# Sift Python Bindings

Bindings for Sift's APIs -- including the
[Events](https://developers.sift.com/docs/python/events-api/,
[Labels](https://developers.sift.com/docs/python/labels-api/),
and
[Score](https://developers.sift.com/docs/python/score-api/)
APIs.

## Installation

```sh
# install from PyPi
pip install Sift
```

## Documentation

Please see [here](https://developers.sift.com/docs/python/apis-overview) for the
most up-to-date documentation.

## Changelog

Please see
[the CHANGELOG](https://github.com/SiftScience/sift-python/blob/master/CHANGES.md)
for a history of all changes.

## Usage

Here's an example:

```python

import sift

client = sift.Client(api_key='<your API key here>', account_id='<your account ID here>')

# User ID's may only contain a-z, A-Z, 0-9, =, ., -, _, +, @, :, &, ^, %, !, $
user_id = "23056"

# Track a transaction event -- note this is a blocking call
properties = {
    "$user_id": user_id,
    "$user_email": "buyer@gmail.com",
    "$seller_user_id": "2371",
    "seller_user_email": "seller@gmail.com",
    "$transaction_id": "573050",
    "$payment_method": {
        "$payment_type": "$credit_card",
        "$payment_gateway": "$braintree",
        "$card_bin": "542486",
        "$card_last4": "4444"
    },
    "$currency_code": "USD",
    "$amount": 15230000,
    # Identity / KYC signals
    "$kyc": {
        "$names_match": True,
        "$kyc_level": "$basic",   # "$basic" or "$full"
        "$bin_nationality_match": True,
        "$provider": "lexisnexis",
    },
    # Geo/compliance signals
    "$geo": {
        "$uuid": "gc-abc-123",
        "$provider": "geocomply",
    },
    # Bot detection signals
    "$bot_identification": {
        "$result": "$human",        # "$bot", "$human", or "$suspected"
        "$provider": "datadome",
    },
}

try:
    response = client.track(
        "$transaction",
        properties,
    )
except sift.client.ApiException:
    # request failed
    pass
else:
    if response.is_ok():
        print("Successfully tracked event")


# Track a transaсtion event and receive a score with percentiles in response (sync flow).
# Note: `return_score` or `return_workflow_status` must be set `True`.
properties = {
    "$user_id": user_id,
    "$user_email": "buyer@gmail.com",
    "$seller_user_id": "2371",
    "seller_user_email": "seller@gmail.com",
    "$transaction_id": "573050",
    "$payment_method": {
        "$payment_type": "$credit_card",
        "$payment_gateway": "$braintree",
        "$card_bin": "542486",
        "$card_last4": "4444"
    },
    "$currency_code": "USD",
    "$amount": 15230000,
}

try:
    response = client.track(
        "$transaction",
        properties,
        return_score=True,
        include_score_percentiles=True,
        abuse_types=("promotion_abuse", "content_abuse", "payment_abuse"),
    )
except sift.client.ApiException:
    # request failed
    pass
else:
    if response.is_ok():
        score_response = response.body["score_response"]
        print(score_response)


# In order to include `warnings` field to Events API response via calling
# `track()` method, set it by the `include_warnings` param:
try:
    response = client.track("$transaction", properties, include_warnings=True)
    # ...
except sift.client.ApiException:
    # request failed
    pass

# Request a score for the user with user_id 23056
try:
    response = client.score(user_id)
except sift.client.ApiException:
    # request failed
    pass
else:
    print(response.body)


try:
    # Label the user with user_id 23056 as Bad with all optional fields
    response = client.label(user_id, {
        "$is_bad": True,
        "$abuse_type": "payment_abuse",
        "$description": "Chargeback issued",
        "$source": "Manual Review",
        "$analyst": "analyst.name@your_domain.com"
    })
except sift.client.ApiException:
    # request failed
    pass

# Remove a label from a user with user_id 23056
try:
    response = client.unlabel(user_id, abuse_type='content_abuse')
except sift.client.ApiException:
    # request failed
    pass

# Get the status of a workflow run
try:
    response = client.get_workflow_status('my_run_id')
except sift.client.ApiException:
    # request failed
    pass

# Get the latest decisions for a user
try:
    response = client.get_user_decisions('example_user')
except sift.client.ApiException:
    # request failed
    pass

# Get the latest decisions for an order
try:
    response = client.get_order_decisions('example_order')
except sift.client.ApiException:
    # request failed
    pass

# Get the latest decisions for a session
try:
    response = client.get_session_decisions('example_user', 'example_session')
except sift.client.ApiException:
    # request failed
    pass

# Get the latest decisions for a piece of content
try:
    response = client.get_content_decisions('example_user', 'example_content')
except sift.client.ApiException:
    # request failed
    pass

# The send call triggers the generation of a OTP code that is stored by Sift and email/sms the code to the user.
send_properties = {
	"$user_id": "billy_jones_301",
	"$send_to": "billy_jones_301@gmail.com",
	"$verification_type": "$email",
	"$brand_name": "MyTopBrand",
	"$language": "en",
	"$site_country": "IN",
	"$event": {
		"$session_id": "SOME_SESSION_ID",
		"$verified_event": "$login",
		"$verified_entity_id": "SOME_SESSION_ID",
		"$reason": "$automated_rule",
		"$ip": "192.168.1.1",
		"$browser": {
			"$user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_12_3) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/56.0.2924.87 Safari/537.36"
		}
	}
}

try:
    response = client.verification_send(send_properties)
except sift.client.ApiException:
    # request failed
    pass

# The resend call generates a new OTP and sends it to the original recipient with the same settings.
resend_properties = {
	"$user_id": "billy_jones_301",
	"$verified_event": "$login",
	"$verified_entity_id": "SOME_SESSION_ID"
}
try:
    response = client.verification_resend(resend_properties)
except sift.client.ApiException:
    # request failed
    pass

# The check call is used for verifying the OTP provided by the end user to Sift.
check_properties = {
	"$user_id": "billy_jones_301",
    "$code": 123456,
	"$verified_event": "$login",
	"$verified_entity_id": "SOME_SESSION_ID"
}
try:
    response = client.verification_check(check_properties)
except sift.client.ApiException:
    # request failed
    pass
```

## Return signals

`track()` accepts `return_signals`, a sequence of signal aliases whose values are returned in
`score_response`. Notes:

- It needs a synchronous response: also set `return_score`, `return_action` or
  `return_workflow_status`, otherwise the server ignores it (it is not enabled automatically).
- The server accepts at most 15 aliases per request and rejects the whole request beyond that;
  the client does not check this. The alias list is maintained by Sift; see the Events API
  documentation linked above.
- `signals` maps alias to a string value (even for numeric features) or `None` when the value is
  not available. Aliases that failed are reported in `signal_errors` (alias to error string, e.g.
  `INVALID_SIGNAL`) and do not fail the request. Both keys are absent when `return_signals` is not used.

```python
response = client.track(
    "$create_order",
    properties,
    return_score=True,
    return_signals=["country", "ip_network", "account_age_days"],
)
score_response = response.body["score_response"]
signals = score_response.get("signals", {})
signal_errors = score_response.get("signal_errors", {})
```

## Global Profile API

Requires an API key with the `GLOBAL_PROFILE_API` permission. This is a server-side API:
never use the key in client-side or mobile code.

```python
# Get the Global Profile for a user.
# `global_only` (server default False) excludes your own account's data;
# `include_own_data` (server default True) includes the user's own data.
# Both are sent only when you set them.
try:
    response = client.get_global_profile(
        "billy_jones_301",
        global_only=False,
        include_own_data=True,
    )
    print(response.body["profile_summary"]["identity_found"])
except sift.client.ApiException:
    # request failed
    pass

# Look up a Global Profile by attributes.
# `email` is required (trimmed, at most 320 characters). `phone` is optional and must be E.164:
# a leading "+", then 8 to 15 digits, first digit 1-9, e.g. "+14806918794", "+442071838750",
# "+61291234567". Spaces, hyphens, dots and parentheses are stripped before sending.
# National formats such as "(480) 691-8794" or "001 480 691 8794" are not accepted
# and raise ValueError. Passing only a phone is invalid.
try:
    response = client.get_global_profile_by_attributes(
        email="buyer@example.com",
        phone="+14806918794",
        global_only=False,
    )
except sift.client.ApiException:
    # request failed
    pass
```

A lookup records the supplied email (and phone) in your Sift account as a synthetic user.
Do not call it for data you do not want recorded.

Invalid arguments raise `ValueError` before any request is made. Failed requests raise
`sift.client.ApiException`. Error codes:

| status | error_code | Meaning |
|---|---|---|
| 0 | - | success |
| 51 | INVALID_API_KEY | key malformed or missing |
| 52 | UNAUTHORIZED | key does not belong to `accountId` |
| 53 | PERMISSION_DENIED / ENTITLEMENT_REQUIRED | key lacks GLOBAL_PROFILE_API, or tenant not entitled |
| 55 | INVALID_PARAMETER | bad parameter (blank user id, missing email, etc.) |
| -4 | RATE_LIMIT_EXCEEDED | per-account limit; retry with backoff |
| -1 | SERVER_ERROR | unexpected error |
