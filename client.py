# http_client.py
import httpx
import ssl
from pathlib import Path
from typing import Optional, Dict, Any
class AcmeHTTPClient:
    """
    A synchronous base client for making HTTP requests using httpx.
    This client instantiates and manages an internal httpx.Client
    and provides synchronous wrapper methods for common HTTP verbs.
    It uses a custom 'AcmeHTTPClient' User-Agent.
    """
    USER_AGENT = "AcmeHTTPClient/1.0"
    DEFAULT_CA_FILE = "ca.cert.pem"
    DEFAULT_TLS12_CIPHERS = (
        "ECDHE+AESGCM:"
        "ECDHE+CHACHA20:"
        "!aNULL:!eNULL:!MD5:!RC4:!DES:!3DES:!SHA1:!PSK:!SRP:!DSS"
        "!EXPORT:"
        "!LOW:"
        "!kRSA:"
    )
    def __init__(
        self,
        base_url: Optional[str] = None,
        timeout: Optional[float] = 10.0,
        headers: Optional[Dict[str, str]] = None,
        follow_redirects: bool = False,
        ca_file_path: Optional[str] = None,
        client_cert_path: Optional[str] = None,
        client_key_path: Optional[str] = None,
        tls12_cipher_suites: Optional[str] = None,
    ):
        """
        Initializes and instantiates a synchronous client.
        Args:
        base_url: The base URL for the client (e.g.,
        'https://api.example.com').
        timeout: The default timeout in seconds for requests.
        headers: Additional headers to include in requests.
        follow_redirects: Whether to follow redirects automatically.
        ca_file_path: Optional custom CA bundle/PEM file path.
            If omitted, defaults to `ca.cert.pem`.
        client_cert_path: Path to client certificate PEM for mTLS.
        client_key_path: Path to client private key PEM for mTLS.
        tls12_cipher_suites: Optional OpenSSL cipher string for TLS 1.2.
            If omitted, a hardened default is used.
        """

        default_headers = {"User-Agent": self.USER_AGENT}
        if headers:
            default_headers.update(headers)

        if client_cert_path and client_key_path:
            cert_path = Path(client_cert_path)
            key_path = Path(client_key_path)
            if not cert_path.is_file():
                raise FileNotFoundError(
                    f"Client certificate file not found: {client_cert_path}"
                )
            if not key_path.is_file():
                raise FileNotFoundError(
                    f"Client private key file not found: {client_key_path}"
                )
        elif client_cert_path or client_key_path:
            raise ValueError(
                "Both client_cert_path and client_key_path must be provided together for mTLS."
            )

        resolved_ca_file = ca_file_path or self.DEFAULT_CA_FILE
        if not Path(resolved_ca_file).is_file():
            raise FileNotFoundError(
                f"CA file not found: {resolved_ca_file}. "
                f"Provide ca_file_path or ensure default exists at {self.DEFAULT_CA_FILE}."
            )

        ssl_context = ssl.create_default_context(cafile=resolved_ca_file)
        ssl_context.minimum_version = ssl.TLSVersion.TLSv1_2
        ssl_context.maximum_version = ssl.TLSVersion.MAXIMUM_SUPPORTED
        ssl_context.options |= ssl.OP_NO_COMPRESSION
        if hasattr(ssl, "OP_NO_RENEGOTIATION"):
            ssl_context.options |= ssl.OP_NO_RENEGOTIATION

        cipher_string = tls12_cipher_suites or self.DEFAULT_TLS12_CIPHERS
        try:
            ssl_context.set_ciphers(cipher_string)
        except ssl.SSLError as exc:
            raise ValueError(
                f"Invalid or unsupported TLS 1.2 cipher suite string: {cipher_string}"
            ) from exc

        if client_cert_path and client_key_path:
            ssl_context.load_cert_chain(certfile=client_cert_path, keyfile=client_key_path)

        self._client: httpx.Client = httpx.Client(
            base_url=base_url,
            timeout=timeout,
            headers=default_headers,
            follow_redirects=follow_redirects,
            verify=ssl_context,
        )
    def close(self):
        """
        Closes the underlying httpx.Client connection pool.
        Should be called when the client is no longer needed.
        """
        self._client.close()
    # Context manager implementation for cleaner resource management
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def get(self, url: str, **kwargs: Any) -> httpx.Response:
        """
        Makes a synchronous GET request.
        """
        return self._client.get(url, **kwargs)

    def post(self, url: str, **kwargs: Any) -> httpx.Response:
        """
        Makes a synchronous POST request.
        """
        return self._client.post(url, **kwargs)

    def put(self, url: str, **kwargs: Any) -> httpx.Response:
        """
        Makes a synchronous PUT request.
        """
        return self._client.put(url, **kwargs)
        
    def patch(self, url: str, **kwargs: Any) -> httpx.Response:
        """
        Makes a synchronous PATCH request.
        """
        return self._client.patch(url, **kwargs)

    def delete(self, url: str, **kwargs: Any) -> httpx.Response:
        """
        Makes a synchronous DELETE request.
        """
        return self._client.delete(url, **kwargs)