from client import AcmeHTTPClient


def send_webhook_event() -> None:
    """
    Example mTLS webhook call.
    """
    webhook_url = "https://webhook-client.example.com/acme-webhook-consumer/orders"
    payload = {
        "event_type": "order.created",
        "order_id": "ord_12345",
        "amount": 5000,
        "currency": "USD",
    }

    with AcmeHTTPClient(
        timeout=10.0,
        client_cert_path="client.cert.pem",
        client_key_path="client.key.pem",
    ) as client:
        response = client.post(webhook_url, json=payload)
        response.raise_for_status()
        print(f"Webhook delivered. status={response.status_code}")


if __name__ == "__main__":
    send_webhook_event()
