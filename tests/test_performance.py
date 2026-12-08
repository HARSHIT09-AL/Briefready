
import time


def test_health_endpoint_performance(client):
    start = time.perf_counter()

    for _ in range(20):
        response = client.get("/health")
        assert response.status_code == 200

    elapsed = time.perf_counter() - start

    print(f"\n20 health requests completed in {elapsed:.3f} seconds")

    # A generous smoke-test limit, not a production benchmark.
    assert elapsed < 10
