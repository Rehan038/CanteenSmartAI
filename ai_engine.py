"""
Canteen Rush AI - Prediction Engine
Rush hour detection and wait time calculation.
"""

from datetime import datetime, timedelta
import database as db


def calculate_wait_time(item_prep_time: int) -> dict:
    """
    Calculate estimated wait time based on queue load and item prep time.
    
    Formula: Total_Wait = (active_orders * 2 * congestion_multiplier) + item_prep_time + 2
    
    Returns:
        dict with 'formatted_time' (str), 'is_rush_hour' (bool), 'minutes' (int)
    """
    active_orders_count = db.get_active_orders_count()
    
    # Rush Hour Detection: >20 active orders = congestion
    is_rush_hour = active_orders_count > 20
    congestion_multiplier = 1.5 if is_rush_hour else 1.0
    
    # Calculate total wait time in minutes
    queue_time = active_orders_count * 2 * congestion_multiplier
    walking_buffer = 2
    total_wait_minutes = int(queue_time + item_prep_time + walking_buffer)
    
    # Calculate pickup time
    now = datetime.now()
    pickup_time = now + timedelta(minutes=total_wait_minutes)
    formatted_time = pickup_time.strftime("%I:%M %p")
    
    return {
        "formatted_time": formatted_time,
        "is_rush_hour": is_rush_hour,
        "minutes": total_wait_minutes,
        "active_orders": active_orders_count
    }


def get_queue_stats() -> dict:
    """Get current queue statistics for dashboard."""
    active_orders = db.get_active_orders_count()
    
    # Estimate average wait based on current load
    is_rush = active_orders > 20
    multiplier = 1.5 if is_rush else 1.0
    avg_wait = int((active_orders * 2 * multiplier) + 5)  # 5 min avg prep
    
    return {
        "queue_load": active_orders,
        "avg_wait_minutes": avg_wait,
        "is_rush_hour": is_rush
    }
