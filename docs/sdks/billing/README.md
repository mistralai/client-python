# Beta.Billing

## Overview

### Available Operations

* [get_subscription](#get_subscription) - Get Subscription
* [get_budget](#get_budget) - Get Budget
* [get_my_spending_limits](#get_my_spending_limits) - Get My Spending Limits

## get_subscription

Return the organization's plan and whether pay-as-you-go is enabled.

### Example Usage

<!-- UsageSnippet language="python" operationID="billing_api_public_get_subscription" method="get" path="/v1/billing/subscription" -->
```python
from mistralai.client import Mistral, models
import os


with Mistral() as mistral:

    res = mistral.beta.billing.get_subscription(security=models.BillingAPIPublicGetSubscriptionSecurity(
        dashboard_context_auth=os.getenv("MISTRAL_DASHBOARD_CONTEXT_AUTH", ""),
    ))

    # Handle response
    print(res)

```

### Parameters

| Parameter                                                                                          | Type                                                                                               | Required                                                                                           | Description                                                                                        |
| -------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| `security`                                                                                         | [models.BillingAPIPublicGetSubscriptionSecurity](../../billingapipublicgetsubscriptionsecurity.md) | :heavy_check_mark:                                                                                 | The security requirements to use for the request.                                                  |
| `retries`                                                                                          | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)                                   | :heavy_minus_sign:                                                                                 | Configuration to override the default retry behavior of the client.                                |

### Response

**[models.GetSubscriptionResponse](../../models/getsubscriptionresponse.md)**

### Errors

| Error Type      | Status Code     | Content Type    |
| --------------- | --------------- | --------------- |
| errors.SDKError | 4XX, 5XX        | \*/\*           |

## get_budget

Return the API and Vibe budgets for the current billing period.

With the `see_org_inference_usage` permission, the organization's budgets. Without it, the user's own on a plan
with seats, once each member's month applies: each budget is their own month while they hold a seat, as on a plan
without seats. A user with no seat, or none to show yet, gets a 403.

### Example Usage

<!-- UsageSnippet language="python" operationID="billing_api_public_get_budget" method="get" path="/v1/billing/budget" -->
```python
from mistralai.client import Mistral, models
import os


with Mistral() as mistral:

    res = mistral.beta.billing.get_budget(security=models.BillingAPIPublicGetBudgetSecurity(
        dashboard_context_auth=os.getenv("MISTRAL_DASHBOARD_CONTEXT_AUTH", ""),
    ))

    # Handle response
    print(res)

```

### Parameters

| Parameter                                                                              | Type                                                                                   | Required                                                                               | Description                                                                            |
| -------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| `security`                                                                             | [models.BillingAPIPublicGetBudgetSecurity](../../billingapipublicgetbudgetsecurity.md) | :heavy_check_mark:                                                                     | The security requirements to use for the request.                                      |
| `retries`                                                                              | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)                       | :heavy_minus_sign:                                                                     | Configuration to override the default retry behavior of the client.                    |

### Response

**[models.GetBudgetResponse](../../models/getbudgetresponse.md)**

### Errors

| Error Type      | Status Code     | Content Type    |
| --------------- | --------------- | --------------- |
| errors.SDKError | 4XX, 5XX        | \*/\*           |

## get_my_spending_limits

Return the spending limits that apply to the caller, with what was spent toward each.

With an API key: the key's limits and its owner's. Not the organization's, workspaces' or user groups' shared
limits, though `blocked` says when one of them refuses requests.

### Example Usage

<!-- UsageSnippet language="python" operationID="billing_api_public_get_my_spending_limits" method="get" path="/v1/billing/spending-limits/me" -->
```python
from mistralai.client import Mistral, models
import os


with Mistral() as mistral:

    res = mistral.beta.billing.get_my_spending_limits(security=models.BillingAPIPublicGetMySpendingLimitsSecurity(
        dashboard_context_auth=os.getenv("MISTRAL_DASHBOARD_CONTEXT_AUTH", ""),
    ))

    # Handle response
    print(res)

```

### Parameters

| Parameter                                                                                                  | Type                                                                                                       | Required                                                                                                   | Description                                                                                                |
| ---------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `security`                                                                                                 | [models.BillingAPIPublicGetMySpendingLimitsSecurity](../../billingapipublicgetmyspendinglimitssecurity.md) | :heavy_check_mark:                                                                                         | The security requirements to use for the request.                                                          |
| `retries`                                                                                                  | [Optional[utils.RetryConfig]](../../models/utils/retryconfig.md)                                           | :heavy_minus_sign:                                                                                         | Configuration to override the default retry behavior of the client.                                        |

### Response

**[models.GetMySpendingLimitsResponse](../../models/getmyspendinglimitsresponse.md)**

### Errors

| Error Type      | Status Code     | Content Type    |
| --------------- | --------------- | --------------- |
| errors.SDKError | 4XX, 5XX        | \*/\*           |