import os

from flask import Flask, jsonify, render_template
from redis import Redis
from redis.exceptions import RedisError


app = Flask(__name__)

redis_client = Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", "6379")),
    decode_responses=True,
)


@app.route("/")
def home():
    """Display the website and update its visit counter."""

    try:
        visit_count = redis_client.incr("website_visits")
        redis_status = "Connected"
    except RedisError:
        visit_count = "Unavailable"
        redis_status = "Disconnected"

    menu_items = [
        {
            "name": "Cloud Latte",
            "description": "Smooth espresso with steamed milk.",
            "price": "$5.50",
        },
        {
            "name": "Docker Mocha",
            "description": "Chocolate, espresso and fresh milk.",
            "price": "$6.00",
        },
        {
            "name": "Python Cheesecake",
            "description": "Creamy cheesecake with berry topping.",
            "price": "$7.50",
        },
    ]

    return render_template(
        "index.html",
        visit_count=visit_count,
        redis_status=redis_status,
        menu_items=menu_items,
    )


@app.route("/health")
def health():
    """Return the health status of the web application."""

    try:
        redis_client.ping()

        return jsonify(
            status="healthy",
            redis="connected",
        ), 200

    except RedisError:
        return jsonify(
            status="degraded",
            redis="disconnected",
        ), 503


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=os.getenv("FLASK_DEBUG", "0") == "1",
    )