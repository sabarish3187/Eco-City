# EcoQuestra architecture

```text
React + TypeScript + Leaflet
          |
          | REST / multipart
          v
Spring Boot API (JWT, validation, role checks)
   |          |             |
   |          |             +--> Local uploads directory
   |          +--> FastAPI AI image validation
   +--> Spring Data JPA --> H2 file database
```

## Domain model
- AppUser: CITIZEN, AUTHORITY, TEAM
- PollutionReport: reporter, description, GPS, image path, status, severity, priority and timestamps
- CleanupTask: report and assigned TEAM user

## Priority model
`score = severity*0.40 + nearbyIndependent*0.25 + age*0.20 + recurrence*0.15`
Each factor is normalised to 0–100. Current starter uses conservative default MODERATE severity and zero nearby/recurrence signals; therefore scores are provisional. Independent reports must be deduplicated by citizen and spatial/time window before production use.

## Security boundaries
- Passwords stored with BCrypt.
- JWT stateless authentication.
- CITIZEN registration only; authority/team accounts seeded for local demo.
- Upload allow-list and size limit.
- No arbitrary URL fetching.
- AI path endpoint only resolves a basename within the configured upload folder.
- Local demo credentials and JWT fallback must be changed before deployment.

## Future extensions
Add report-history audit events, notification persistence, cleanup evidence entity and image, independent-report aggregation, geospatial indexes, rate limiting, refresh-token/session revocation, actual face/plate redaction, trained model evaluation, and PostgreSQL migration.
