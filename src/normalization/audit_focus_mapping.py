"""Simple validation & AWS EC2 vs Azure VM audit helper for FinOpsFlow."""

from src.normalization.focus_schema import (
    AWS_TO_FOCUS_MAP,
    AZURE_TO_FOCUS_MAP,
    FOCUS_1_0_COLUMNS,
    validate_focus_record,
)


def run_sample_audit() -> dict[str, list[str]]:
    sample_aws_ec2 = {
        "BillingPeriodStart": "2026-12-01",
        "BillingPeriodEnd": "2026-12-02",
        "ProviderName": "AWS",
        "ServiceCategory": "Compute",
        "SkuId": "BoxUsage:t3.medium",
        "EffectiveCost": 1.28,
        "BillingCurrency": "USD",
    }
    sample_azure_vm = {
        "BillingPeriodStart": "2026-12-01",
        "BillingPeriodEnd": "2026-12-02",
        "ProviderName": "Azure",
        "ServiceCategory": "Compute",
        "SkuId": "D2s_v5",
        "EffectiveCost": 1.31,
        "BillingCurrency": "USD",
    }
    return {
        "aws_missing": validate_focus_record(sample_aws_ec2),
        "azure_missing": validate_focus_record(sample_azure_vm),
        "mapped_targets": sorted(
            set(AWS_TO_FOCUS_MAP.values()) | set(AZURE_TO_FOCUS_MAP.values())
        ),
        "expected_columns": FOCUS_1_0_COLUMNS,
    }
