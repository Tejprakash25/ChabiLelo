from decimal import Decimal, ROUND_HALF_UP


def calculate_platform_share(
    gross_fee_excl_gst: Decimal,
    discount_amount: Decimal = Decimal("0.00"),
    share_percent: Decimal = Decimal("20.00"),
    gst_rate_percent: Decimal = Decimal("18.00"),
) -> dict[str, Decimal]:
    """
    Calculates compulsory 20% platform revenue share on net membership fee excluding GST (notes.md Section 5.5-5.6).
    All fees are strictly exclusive of GST and other government taxes.
    """
    net_fee = max(gross_fee_excl_gst - discount_amount, Decimal("0.00"))
    member_gst = (net_fee * gst_rate_percent / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    share_excl_gst = (net_fee * share_percent / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    share_gst = (share_excl_gst * gst_rate_percent / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return {
        "net_consideration_excl_gst": net_fee,
        "member_gst": member_gst,
        "platform_share_excl_gst": share_excl_gst,
        "platform_share_gst": share_gst,
    }
