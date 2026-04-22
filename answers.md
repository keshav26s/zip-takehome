## 1) What assumptions and design choices did you make? Why? What are the trade-offs?

This implementation assumes that each customer endpoint can present and validate X.509 certificates. I chose a private-PKI mTLS with a dedicated Acme CA, set explicit TLS context creation in code for enforcing client-side TLS, and mandatory certificate verification . I also chose short-lived certificates and strict local file checks for CA/client cert/key paths to reduce accidental errors. Since this is a UAT/DEV environment, I had to create my own CA cert for testing purposes. And to keep things simple for this implementation I have created only 1 CA cert for both client and server. This would not be the case in a real-world implementation which would require the clients to manage and maintain their own certificates. I also constrained transport security by enforcing TLS 1.2+ and restricting TLS 1.2 cipher suites to modern forward-secrecy preserving options (ECDHE with AES-GCM/CHACHA20), while disabling weaker legacy algorithms.

The trade-off is operational overhead: certificate issuance, rotation, revocation, and incident handling are more complex than token-only approaches. mTLS also introduces integration friction for customers who do not already run TLS termination infrastructure with client-certificate validation. Tight TLS constraints can additionally reduce compatibility with older runtimes, legacy proxies, or customers that still depend on deprecated cipher support.

## 2) How would you productionize this implementation?

I would automate certificate issuance and rotation, and remove manual certificate generation from day-to-day operations. I would also keep private keys in managed secret stores or HSM/KMS-backed systems, enforce least privilege, and require auditable approval for sensitive CA operations.  
I would add production level controls around identity and resilience: per-tenant certificates, revocation/short-lived cert strategy, webhook signing, and robust observability for handshake failures. I would maintain clear runbooks for CA rollover, certificate compromise, customer misconfiguration, and emergency key rotation.

## 3) Write instructions/documentation for other security engineers at Acme Co to manage/maintain this implementation.

Keep a source-of-truth inventory for every certificate used by Webbhook delivery, subject/SAN, customer mapping, environment, issue/expiry dates, and current status. Rotate leaf certificates on a fixed cadence with overlap windows, and verify that customer trust stores are updated before cutover.  
Protect CA and client private keys with centralized secret controls and dual-approval workflows for privileged actions. Monitor mTLS telemetry continuously (failed handshakes, invalid chains, unexpected cert identities), and follow an incident runbook that covers revoke/reissue, trust-bundle updates, and post-incident validation testing.

## 4) Write instructions for the end customer to validate that the new Webhooks sent from Acme’s SaaS have mTLS.

Configure your HTTPS endpoint to require client certificates and trust only the Acme-issued CA bundle provided for your environment. Validate with negative and positive tests: Webhook delivery should fail when no valid client certificate is presented and succeed only when the Acme client certificate chains to your trusted Acme CA.  
At your edge or application layer, confirm the certificate chain, identity fields (subject/SAN or agreed identifier), and `clientAuth` EKU for accepted calls. Keep handshake logs or trace evidence for audits, and periodically re-run validation after certificate rotations.

## 5) What other security mechanisms can be used instead of mTLS? Why would customers ask for mTLS vs the other mechanisms?
Alternative mechanisms include API keys, HMAC-signed payloads, OAuth/JWT bearer tokens, JWS detached signatures, and IP allowlisting. These all operate at the message or network layer — they authenticate the request, not the connecting peer itself, leaving them vulnerable to token theft, replay attacks, or brittle network assumptions like IP spoofing.
Customers request mTLS when they need mutual cryptographic identity at the transport layer — both parties prove private key possession during the TLS handshake, before any application data is exchanged, making it impossible to bypass at the application level. This also gives compliance-heavy environments (PCI-DSS, HIPAA, FedRAMP) an auditable, centrally revocable trust model that regulators distinguish from bearer-style controls. The tradeoff is operational overhead — PKI infrastructure and certificate lifecycle management are non-trivial, which is why Iaker alternatives are often accepted unless compliance explicitly mandates otherwise.

