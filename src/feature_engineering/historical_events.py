"""Point-in-Time Historical Event Store builder for Seller & Route history (TASK 04.12)."""

from __future__ import annotations

import pandas as pd


def build_historical_event_store(
    clean_orders: pd.DataFrame,
    seller_bridge: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Construct seller-level and route-level historical event tables with exact Available_At timestamps.

    Event types:
      - ORDER_APPROVED: order confirmed at T1 (order_approved_at). Available_At = order_approved_at.
      - DELIVERY_OUTCOME: delivery completed & KPI outcome observed at T3 (order_delivered_customer_date).
        Available_At = order_delivered_customer_date.
    Note: Review events are intentionally excluded from Feature Set B history per Section 14.2.
    """
    orders_sub = clean_orders[
        [
            "order_id",
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_customer_date",
            "eligible_for_delivery_kpi",
            "is_late",
            "delivery_delay_days",
            "total_delivery_time_hours",
            "primary_seller_state",
            "customer_state_clean",
            "has_items",
        ]
    ].copy()
    orders_sub["route_pair"] = (
        orders_sub["primary_seller_state"].astype("string").fillna("UNKNOWN")
        + " -> "
        + orders_sub["customer_state_clean"].astype("string").fillna("UNKNOWN")
    )

    # ------------------------------------------------------------------
    # 1. Seller-level events (using unique (order_id, seller_id) bridge -> zero item double-counting)
    # ------------------------------------------------------------------
    sb = seller_bridge[["order_id", "seller_id"]].merge(
        orders_sub, on="order_id", how="inner", validate="many_to_one"
    )

    s_app = sb[sb["order_approved_at"].notna() & sb["order_purchase_timestamp"].notna() & (sb["order_approved_at"] >= sb["order_purchase_timestamp"])].copy()
    seller_app_events = pd.DataFrame(
        {
            "Order_ID": s_app["order_id"].astype(str),
            "Entity_ID": s_app["seller_id"].astype(str),
            "Entity_Type": "SELLER",
            "Event_Type": "ORDER_APPROVED",
            "Event_Timestamp": s_app["order_approved_at"],
            "Available_At": s_app["order_approved_at"],
            "Observed_Late": 0.0,
            "Observed_Delay_Days": 0.0,
            "Observed_Delivery_Hours": 0.0,
        }
    )

    # Delivery outcome events: only orders with completed delivery outcome and valid KPI timestamp ordering
    s_del = sb[sb["eligible_for_delivery_kpi"] & sb["order_delivered_customer_date"].notna()].copy()
    seller_del_events = pd.DataFrame(
        {
            "Order_ID": s_del["order_id"].astype(str),
            "Entity_ID": s_del["seller_id"].astype(str),
            "Entity_Type": "SELLER",
            "Event_Type": "DELIVERY_OUTCOME",
            "Event_Timestamp": s_del["order_delivered_customer_date"],
            "Available_At": s_del["order_delivered_customer_date"],
            "Observed_Late": s_del["is_late"].astype(float),
            "Observed_Delay_Days": s_del["delivery_delay_days"].astype(float),
            "Observed_Delivery_Hours": s_del["total_delivery_time_hours"].astype(float),
        }
    )

    # ------------------------------------------------------------------
    # 2. Route-level events (Order-level Primary Seller State -> Customer State)
    # ------------------------------------------------------------------
    r_base = orders_sub[orders_sub["has_items"]].copy()

    r_app = r_base[r_base["order_approved_at"].notna() & r_base["order_purchase_timestamp"].notna() & (r_base["order_approved_at"] >= r_base["order_purchase_timestamp"])].copy()
    route_app_events = pd.DataFrame(
        {
            "Order_ID": r_app["order_id"].astype(str),
            "Entity_ID": r_app["route_pair"].astype(str),
            "Entity_Type": "ROUTE",
            "Event_Type": "ORDER_APPROVED",
            "Event_Timestamp": r_app["order_approved_at"],
            "Available_At": r_app["order_approved_at"],
            "Observed_Late": 0.0,
            "Observed_Delay_Days": 0.0,
            "Observed_Delivery_Hours": 0.0,
        }
    )

    r_del = r_base[r_base["eligible_for_delivery_kpi"] & r_base["order_delivered_customer_date"].notna()].copy()
    route_del_events = pd.DataFrame(
        {
            "Order_ID": r_del["order_id"].astype(str),
            "Entity_ID": r_del["route_pair"].astype(str),
            "Entity_Type": "ROUTE",
            "Event_Type": "DELIVERY_OUTCOME",
            "Event_Timestamp": r_del["order_delivered_customer_date"],
            "Available_At": r_del["order_delivered_customer_date"],
            "Observed_Late": r_del["is_late"].astype(float),
            "Observed_Delay_Days": r_del["delivery_delay_days"].astype(float),
            "Observed_Delivery_Hours": r_del["total_delivery_time_hours"].astype(float),
        }
    )

    return {
        "seller_approval_events": seller_app_events.sort_values(["Entity_ID", "Available_At", "Order_ID"]).reset_index(drop=True),
        "seller_delivery_events": seller_del_events.sort_values(["Entity_ID", "Available_At", "Order_ID"]).reset_index(drop=True),
        "route_approval_events": route_app_events.sort_values(["Entity_ID", "Available_At", "Order_ID"]).reset_index(drop=True),
        "route_delivery_events": route_del_events.sort_values(["Entity_ID", "Available_At", "Order_ID"]).reset_index(drop=True),
    }
