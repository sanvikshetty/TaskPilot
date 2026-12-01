# URL Shortener — System Design

## Request flow
1. Client sends POST /api/urls with a validated HTTP or HTTPS URL.
2. API checks quota, generates a unique code and stores the mapping.
3. API returns the short URL.
4. A redirect request checks Redis first, then the relational database.
5. The service returns a redirect and sends click analytics to a queue.

## Components
- Load balancer distributes traffic across stateless API instances.
- API service validates URLs, creates codes and handles redirects.
- Relational database stores code, destination, owner and creation time.
- Redis caches popular code-to-URL mappings with a TTL.
- Queue and worker process click analytics outside the redirect path.

## API contract
- POST /api/urls — create a short link; body: {"url":"https://example.com/article"}.
- GET /{code} — redirect to the original URL.
- GET /api/urls/{code}/stats — return click count for the authorised owner.

## Scaling and trade-offs
Use random URL-safe codes and a unique database constraint; retry collisions. Cache hot mappings and invalidate them on deletion. Partition analytics by time as volume grows. A relational database is a good starting point because uniqueness and ownership matter. Analytics can be eventually consistent because click counts should not slow redirects.
