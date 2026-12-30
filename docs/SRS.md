# CHABILELO
## Software Requirements Specification (SRS)

**Document Version:** 1.0  
**Project:** ChabiLelo  
**Reference Documents:** ChabiLelo BRD v1.0 and PRD v1.0  
**Initial Market:** India  
**Product Type:** Holiday Membership and Centralized Hotel Exchange Platform  
**Development Stage:** MVP Prototype  
**Document Status:** Initial Technical Specification

---

# 1. Introduction

## 1.1 Purpose

This document defines the technical requirements, system architecture, database structure, API behaviour, security standards and testing requirements for ChabiLelo.

It serves as the technical reference for developers, testers and system administrators.

## 1.2 System Overview

ChabiLelo is a centralized hotel membership and exchange platform connecting independent hotels across India.

The system consists of three portals:

1. Admin Portal.
2. Hotel Portal.
3. Member Portal.

All portals communicate with a centralized backend and PostgreSQL database.

## 1.3 Scope

The system must support:

- Hotel onboarding and verification.
- Membership registration and management.
- Membership eligibility and entitlement tracking.
- Hotel room and inventory management.
- Destination discovery and search.
- Instant booking and cancellation.
- Contribution and usage monitoring.
- Financial records and commission tracking.
- Notifications, reporting and audit logs.

---

# 2. Technical Architecture

## 2.1 Architecture Pattern

Use a **Modular Monolithic Architecture**.

The application will have one backend application divided into independent business modules.

Microservices are not required for the initial MVP.

## 2.2 Recommended Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React + TypeScript |
| Frontend Build | Vite |
| UI Styling | Tailwind CSS |
| Server State | TanStack Query |
| Backend | Python + FastAPI |
| API Validation | Pydantic v2 |
| ORM | SQLAlchemy 2.x |
| Database | PostgreSQL |
| Database Migrations | Alembic |
| Authentication | Secure session/JWT-based authentication |
| API Documentation | OpenAPI / Swagger |
| Testing | Pytest + Playwright |
| Version Control | Git |
| Containerization | Docker |
| CI/CD | GitHub Actions |
| File Storage | Private object storage |
| Logging | Structured application logs |

Technology versions must be pinned and reviewed before release.

## 2.3 System Architecture

The system must follow this request flow:

**User Interface → API Layer → Authentication and Authorization → Business Services → Database Layer → PostgreSQL**

External services such as email, SMS and file storage must be accessed through controlled service integrations.

## 2.4 Backend Modules

The backend should be divided into:

1. Authentication and Authorization.
2. User and Role Management.
3. Hotel Management.
4. Hotel Verification and Documents.
5. Room and Inventory Management.
6. Membership Management.
7. Entitlement Management.
8. Contribution and Usage Management.
9. Destination Discovery.
10. Booking Management.
11. Cancellation Management.
12. Finance and Commission.
13. Notifications.
14. Reports and Analytics.
15. Audit Logging.
16. System Configuration.

Each module must have clearly separated responsibilities.

---

# 3. System User Roles

The system must support the following roles:

| Role | Access |
|---|---|
| Super Admin | Complete platform access |
| Platform Admin | Assigned administrative functions |
| Finance Reviewer | Financial records and verification |
| Hotel Owner/Admin | Assigned hotel operations |
| Hotel Staff | Permission-based hotel operations |
| Member | Personal membership and booking functions |

## 3.1 Authorization Requirements

- Every API request must verify user authentication.
- Every protected operation must verify role permissions.
- Hotel users must only access their assigned hotel data.
- Members must only access their own membership and bookings.
- Finance users must not receive unrelated administrative permissions.
- Sensitive operations must require backend authorization.
- Changing an object ID must never provide access to another user's records.

---

# 4. Authentication and Session Management

## 4.1 Login

The system must support secure login for all authorized users.

Requirements:

- Validate credentials on the backend.
- Store passwords using a strong password-hashing algorithm.
- Never store plain-text passwords.
- Generate secure session credentials.
- Apply session expiry and logout handling.
- Prevent unauthorized API access.

## 4.2 Session Security

- Use secure, HTTP-only and appropriately configured cookies where cookie-based sessions are used.
- Apply CSRF protection for cookie-authenticated state-changing requests.
- Rotate session credentials after authentication.
- Invalidate sessions after logout.
- Apply inactivity and maximum session lifetime policies.
- Rate-limit repeated login attempts.

## 4.3 Password Management

The system should support:

- Password change.
- Password reset.
- Password strength validation.
- Secure reset-token expiry.
- Account recovery.

## 4.4 Role-Based Access Control

Permissions must be managed centrally.

The backend must enforce permissions independently of frontend visibility.

---

# 5. Admin Portal Technical Requirements

## 5.1 Dashboard

The backend must provide aggregated information for:

- Hotels.
- Applications.
- Memberships.
- Bookings.
- Payments.
- Commission.
- Inventory.
- Contribution and usage.
- Recent activities.

Dashboard values must come from database records.

## 5.2 Hotel Application APIs

The system must support:

- Create application.
- View applications.
- Filter applications.
- Review application.
- Approve application.
- Reject application.
- Request additional documents.
- Update application status.

Application status must be controlled by backend business logic.

## 5.3 Hotel Verification

The system must support verification of:

- Minimum 40 guest rooms.
- Maximum five hotels under the eligible owner/company/group.
- Ownership or operating rights.
- Business documents.
- Statutory documents.
- Authorized representatives.

Approval must require authorized administrative action.

## 5.4 Document APIs

The system must support:

- Secure document upload.
- Document listing.
- Document viewing.
- Document verification.
- Rejection and re-upload.
- Expiry tracking.
- Verification history.

Documents must be stored privately, not in publicly accessible folders.

## 5.5 Hotel Management

Admin must be able to retrieve and manage hotel information, properties, room counts, categories, training status and participation status.

## 5.6 Membership Management

Admin APIs must provide:

- Membership search.
- Membership details.
- Originating hotel.
- Membership plan.
- Validity.
- Annual entitlement.
- Nights used and remaining.
- Exchange access status.
- Payment verification status.

## 5.7 Financial Management

The system must provide:

- Membership payment records.
- Commission calculation.
- Commission due.
- Commission received.
- Payment verification.
- Outstanding balances.
- Adjustments and reversals.

Commission percentages must be stored as configurable values.

## 5.8 Audit Management

Important administrative operations must generate audit records.

Audit records must include:

- User ID.
- Action.
- Entity type.
- Entity ID.
- Timestamp.
- Relevant change information.

Audit records must not be editable through ordinary user operations.

---

# 6. Hotel Portal Technical Requirements

## 6.1 Hotel Dashboard

The backend must provide hotel-specific dashboard information.

All results must be restricted to the authenticated hotel.

## 6.2 Hotel Profile

The system must support:

- Profile creation.
- Profile viewing.
- Authorized updates.
- Ownership information.
- Contact information.
- Property details.
- Room counts.
- Facilities.
- Categories.

Changes to verified information may require admin approval.

## 6.3 Room Management

The system must support:

- Room type creation.
- Room type updates.
- Capacity management.
- Room quantity management.
- Room facility information.
- Inventory retrieval.

## 6.4 Availability Management

The system must support:

- Date-based inventory.
- Room-type selection.
- Available room quantity.
- Availability publication.
- Availability updates.
- Booked and reserved dates.
- Restricted dates.

The backend must prevent inventory from exceeding actual room capacity.

## 6.5 Membership Registration

Hotel users must be able to register memberships.

The backend must validate:

- Required member information.
- Membership plan.
- Guest composition.
- Agreement information.
- Start date.
- Payment information.
- Duplicate membership records.

A unique membership ID must be generated.

## 6.6 Hotel Membership Management

Hotel users must be able to retrieve:

- Registered members.
- Membership details.
- Membership validity.
- Annual entitlement.
- Used and remaining nights.
- Exchange access status.
- Booking history.

## 6.7 Booking and Stay Management

Hotel users must be able to:

- View incoming bookings.
- View guest information.
- View room details.
- View booking status.
- Record check-in.
- Record stay completion.
- View cancellation information.

---

# 7. Member Portal Technical Requirements

## 7.1 Member Dashboard

The backend must return:

- Membership details.
- Membership validity.
- Annual entitlement.
- Nights used.
- Nights remaining.
- Exchange access status.
- Waiting-period information.
- Upcoming bookings.
- Previous bookings.
- Applicable charges.

## 7.2 Membership Profile

Members must only retrieve their own membership information.

Sensitive changes must follow the applicable verification process.

## 7.3 Destination Discovery

The system must provide:

- Participating properties.
- Property details.
- Destination categories.
- Room information.
- Facilities.
- Accommodation conditions.
- Relevant restrictions.

## 7.4 Search and Filtering

Search must support:

- Country, state and city.
- Locality.
- Property type.
- Destination category.
- Room type.
- Occupancy.
- Facilities.
- Surroundings and views.
- Check-in and check-out dates.
- Availability.
- Restricted dates.
- Additional charges.

Search results must exclude ineligible properties and unavailable inventory.

## 7.5 Property Details

Property APIs must return accurate hotel information, room types, occupancy, facilities, availability, restrictions and applicable charges.

---

# 8. Membership Business Logic

## 8.1 Standard Membership

The system must support:

- Duration: 10 years.
- Annual entitlement: 10 nights.
- Total entitlement: 100 nights.
- Multiple stays within the available annual entitlement.
- No automatic carry-forward of unused nights.

## 8.2 Membership Plans

Initial occupancy configurations:

| Plan | Adults | Children |
|---|---:|---:|
| Couple Plan | 2 | 0 |
| Family Plan | 2 | 2 |
| Super Family Plan | 4 | 2 |

The primary member is included in the adult limit.

## 8.3 Occupancy Validation

The backend must:

- Validate adult capacity.
- Validate child capacity.
- Prevent conversion of unused child capacity into adult capacity.
- Require the primary member to be present.
- Prevent independent use by other guests.

## 8.4 Waiting Period

The system must calculate the initial six-month waiting period from the membership agreement signing date.

Exchange access must remain inactive until the eligibility date.

## 8.5 Exchange Access

Exchange access must require:

- Valid membership.
- Completed waiting period.
- Active membership status.
- No applicable access restriction.

The backend must enforce these conditions on every protected exchange operation.

## 8.6 Annual Entitlement

The system must maintain an entitlement record for each membership year.

It must track:

- Allocated nights.
- Consumed nights.
- Remaining nights.
- Membership year.
- Expiry status.

Annual entitlement date calculation remains configurable until approved.

## 8.7 Booking Advance Period

From the second membership year onward, bookings must satisfy the minimum two-month advance requirement.

The first-year booking window remains pending.

## 8.8 Peak Dates

The system must support up to 100 restricted days per year.

Authorized administrators must be able to configure these dates.

Restricted dates must not be available for exchange bookings.

---

# 9. Hotel Inventory and Contribution Management

## 9.1 Contribution Records

Each property must maintain:

- Membership count.
- Contribution requirement.
- Room types.
- Contributed availability.
- Published dates.
- Consumed room-nights.
- Remaining contribution information.

## 9.2 Contribution Calculation

The contribution formula must be configurable.

The system must not hard-code the illustrative 26-membership calculation.

## 9.3 Inventory Validation

Before publishing inventory, the backend must verify:

1. Hotel is approved and active.
2. Room type exists.
3. Quantity is valid.
4. Dates are eligible.
5. Inventory is not already committed.
6. Quantity does not exceed room capacity.
7. Contribution restrictions are satisfied.

## 9.4 Inventory Reservation

Inventory reservation must be handled through database transactions.

The system must:

- Prevent duplicate reservations.
- Prevent overbooking.
- Update inventory consistently.
- Handle concurrent booking requests safely.
- Roll back incomplete operations.

Database-level constraints and appropriate locking must be used where necessary.

## 9.5 Contribution and Usage Ledger

The system must maintain traceable records of:

- Room contribution.
- Published availability.
- Reservations.
- Completed stays.
- Consumed room-nights.
- Adjustments.

Historical records must not be silently overwritten.

## 9.6 Exchange Imbalance

If an exchange cannot be supported, the system may display the property as unavailable or offer separately paid accommodation where permitted.

The member must explicitly accept any separately paid option.

The balancing formula remains configurable.

## 9.7 Hotel-to-Hotel Settlement

The system must not create ordinary hotel-to-hotel accommodation payment transactions.

Contribution and usage must be recorded centrally.

---

# 10. Booking Management

## 10.1 Booking Validation

Every booking request must validate:

- Member authentication.
- Exchange access.
- Membership validity.
- Annual entitlement.
- Guest occupancy.
- Date eligibility.
- Peak restrictions.
- Advance booking requirements.
- Destination hotel status.
- Room availability.
- Applicable charges.

## 10.2 Instant Booking

Bookings against published instant-booking inventory must be confirmed without manual hotel approval.

The system must generate a unique booking reference.

## 10.3 Booking Transaction

Booking creation must be atomic.

The following operations must be handled consistently:

1. Validate membership.
2. Validate entitlement.
3. Validate inventory.
4. Reserve room quantity.
5. Create booking.
6. Record relevant entitlement usage.
7. Generate booking reference.
8. Trigger notifications.

If a critical operation fails, the transaction must roll back.

## 10.4 Duplicate Booking Protection

The system must prevent duplicate or conflicting reservations through:

- Database transactions.
- Appropriate locking or constraints.
- Server-side validation.
- Request idempotency for booking confirmation.

## 10.5 Booking Records

Every booking must store:

- Booking ID.
- Booking reference.
- Membership ID.
- Originating hotel.
- Destination hotel.
- Check-in and check-out.
- Number of nights.
- Room type.
- Guest composition.
- Additional charges.
- Booking status.
- Creation timestamp.
- Cancellation information.

## 10.6 Booking History

Members, hotels and admins must receive only the booking information permitted by their roles.

## 10.7 Entitlement Deduction

The system must maintain an accurate entitlement ledger.

The exact point at which nights become consumed must follow the approved membership policy.

This must not be decided independently by developers.

---

# 11. Booking Cancellation

## 11.1 Member Cancellation

The system must allow cancellation at least seven days before check-in.

Requests within the final seven days must be rejected.

## 11.2 Cancellation Processing

The system must:

- Validate cancellation eligibility.
- Update booking status.
- Release inventory where applicable.
- Record cancellation information.
- Apply the approved entitlement adjustment.
- Notify relevant users.
- Generate an audit record.

## 11.3 Hotel Cancellation

Authorized hotel users must be able to record exceptional cancellations.

The system must capture:

- Booking reference.
- Cancellation reason.
- Supporting information where required.
- Timestamp.
- Admin visibility.
- Member notification.

The hotel remains responsible for its accommodation obligations.

---

# 12. Financial and Commission Management

## 12.1 Membership Payment Records

The system must store:

- Membership ID.
- Member.
- Originating hotel.
- Membership amount, where provided.
- Payment date.
- Payment reference.
- Payment method.
- Verification status.
- Financial remarks.

## 12.2 Commission Calculation

Commission must be calculated using configurable rates.

The system must maintain:

- Applicable percentage.
- Commission amount.
- Amount due.
- Amount received.
- Outstanding balance.
- Payment history.
- Adjustments and reversals.

Financial records must remain separate from membership records.

## 12.3 Simulated Payments

The MVP may use simulated payment verification.

Every simulated transaction must be clearly marked.

It must not be represented as a real payment.

## 12.4 Taxes

Applicable taxes must be stored and displayed separately where required.

Final GST and invoicing logic must follow approved financial guidance.

---

# 13. Notifications

## 13.1 Notification Events

The system must support notifications for:

- Hotel application updates.
- Document requests.
- Hotel approval or rejection.
- Training reminders.
- Membership registration.
- Waiting-period updates.
- Exchange access activation.
- Payment and commission updates.
- Booking confirmation.
- Booking cancellation.
- Check-in reminders.
- Membership expiry.
- Inventory alerts.

## 13.2 Notification Channels

The architecture should support:

- In-app notifications.
- Email.
- SMS.
- WhatsApp.

Providers remain configurable.

## 13.3 Notification Processing

- Notifications must be generated from system events.
- Failed delivery must not reverse successful business transactions.
- Failed notifications should be logged.
- Repeated delivery must be controlled.
- Notification history must be available to authorized users.

---

# 14. Database Requirements

## 14.1 Database Technology

Use PostgreSQL as the primary relational database.

Use SQLAlchemy 2.x for database access and Alembic for schema migrations.

## 14.2 Core Database Entities

The database must include:

1. Users.
2. Roles.
3. Permissions.
4. Hotel Groups.
5. Hotels.
6. Properties.
7. Hotel Documents.
8. Agreements.
9. Training Records.
10. Room Types.
11. Room Inventory.
12. Destination Categories.
13. Property Categories.
14. Membership Plans.
15. Memberships.
16. Members.
17. Registered Guests.
18. Membership Entitlements.
19. Entitlement Ledger.
20. Membership Payments.
21. Commission Records.
22. Contribution Records.
23. Contribution Ledger.
24. Bookings.
25. Booking Guests.
26. Booking Charges.
27. Stay Records.
28. Cancellations.
29. Refunds and Adjustments.
30. Notifications.
31. Audit Logs.
32. System Configurations.

## 14.3 Database Standards

- Use primary keys and foreign keys.
- Use UUID identifiers for externally exposed records where appropriate.
- Use appropriate unique constraints.
- Use indexes on frequently searched fields.
- Use numeric types for monetary values.
- Use date/time types consistently.
- Store timestamps in UTC.
- Store business dates using an explicitly defined timezone policy.
- Use database transactions for critical operations.
- Avoid duplicate data where normalization is appropriate.
- Maintain created and updated timestamps.
- Use soft deletion only where business and audit requirements permit it.

## 14.4 Database Migrations

All schema changes must use version-controlled migrations.

Manual production schema changes must not be the normal deployment process.

---

# 15. API Requirements

## 15.1 API Architecture

Use RESTful APIs with JSON request and response bodies.

All APIs must be versioned.

Recommended base path:

`/api/v1/`

## 15.2 API Modules

The API must provide endpoints for:

- Authentication.
- Users and roles.
- Hotel applications.
- Hotel profiles.
- Documents.
- Properties.
- Room types.
- Inventory.
- Memberships.
- Entitlements.
- Contributions.
- Destination search.
- Bookings.
- Cancellations.
- Stays.
- Payments.
- Commission.
- Notifications.
- Reports.
- Audit logs.
- System configuration.

## 15.3 API Standards

- Use appropriate HTTP methods.
- Validate requests using Pydantic schemas.
- Return consistent JSON responses.
- Use standard HTTP status codes.
- Provide clear validation errors.
- Apply pagination to large lists.
- Support filtering and sorting where required.
- Avoid exposing internal database details.
- Generate OpenAPI documentation.
- Enforce authorization at the API layer.

## 15.4 Standard HTTP Status Codes

| Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Record created |
| 204 | Successful request with no response body |
| 400 | Invalid request |
| 401 | Authentication required |
| 403 | Permission denied |
| 404 | Record not found |
| 409 | Conflict or unavailable inventory |
| 422 | Validation error |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

## 15.5 Error Handling

Errors must return a consistent structure containing:

- Error code.
- Human-readable message.
- Relevant field errors, where applicable.
- Request/correlation ID.

Internal stack traces and sensitive database information must never be exposed to users.

---

# 16. Frontend Requirements

## 16.1 Frontend Architecture

Use React with TypeScript and Vite.

The frontend must be divided into three role-based application areas:

- Admin.
- Hotel.
- Member.

Shared UI components may be reused.

## 16.2 Frontend Standards

- Use reusable components.
- Use typed API interfaces.
- Separate UI components from business logic.
- Keep API calls in dedicated service modules.
- Use TanStack Query for server-state fetching and caching.
- Use controlled forms and schema-based validation.
- Implement protected routes.
- Handle loading, empty and error states.
- Avoid unnecessary global state.
- Do not duplicate backend business rules in frontend code.

## 16.3 Navigation

Users must only see navigation items permitted by their roles.

Frontend route protection is for user experience only. Backend authorization remains mandatory.

## 16.4 Responsive Design

The portals must support:

- Desktop.
- Laptop.
- Tablet.
- Mobile browsers.

## 16.5 Data Tables and Calendars

Tables must support required search, filtering, sorting and pagination.

Calendars must display:

- Available dates.
- Booked dates.
- Restricted dates.
- Room quantities.
- Published inventory.

---

# 17. File and Document Security

The system must:

- Accept only approved file formats.
- Validate file size.
- Validate file content and MIME type.
- Generate safe storage names.
- Store files outside the public web root.
- Restrict access through authorization checks.
- Prevent direct public file access.
- Maintain document metadata.
- Record upload and verification history.
- Scan uploaded files for malware where supported.

---

# 18. Security Requirements

## 18.1 Application Security

The system must follow OWASP application and API security practices.

## 18.2 Access Control

- Enforce role-based access.
- Enforce object-level authorization.
- Enforce hotel-level tenant isolation.
- Enforce member-level data isolation.
- Prevent privilege escalation.
- Validate all sensitive operations on the backend.

## 18.3 Data Protection

- Use HTTPS.
- Hash passwords securely.
- Encrypt sensitive data where appropriate.
- Protect authentication tokens.
- Store secrets in environment or secret-management systems.
- Never commit credentials to Git.
- Restrict database access.

## 18.4 API Protection

- Apply rate limiting.
- Validate all request inputs.
- Prevent mass assignment.
- Prevent unauthorized object access.
- Protect against injection attacks.
- Configure CORS explicitly.
- Apply secure response headers.
- Log suspicious activity.

## 18.5 Audit and Monitoring

Security-sensitive operations must be logged.

Logs must not expose passwords, access tokens or unnecessary personal information.

---

# 19. Non-Functional Requirements

## 19.1 Performance

Initial performance targets:

- Standard API responses: within 500 ms under normal load, excluding external services.
- Search requests: within 1 second under normal load.
- Dashboard loading: within 2 seconds under normal load.
- Booking confirmation: within 2 seconds under normal load, excluding notification delivery.

These are initial engineering targets and must be validated through load testing.

## 19.2 Reliability

The system must:

- Prevent partial booking transactions.
- Maintain inventory consistency.
- Handle database failures safely.
- Log application errors.
- Support database backups.
- Support recovery procedures.

## 19.3 Scalability

The architecture must support increasing numbers of:

- Hotels.
- Properties.
- Members.
- Memberships.
- Inventory records.
- Bookings.
- Users.

## 19.4 Compatibility

Support current stable versions of major browsers.

## 19.5 Maintainability

- Follow consistent naming conventions.
- Use modular code.
- Avoid unnecessary duplication.
- Maintain technical documentation.
- Use automated formatting and linting.
- Keep dependencies updated.
- Review dependency vulnerabilities.

---

# 20. Testing Requirements

## 20.1 Unit Testing

Use Pytest for backend unit tests.

Test:

- Membership calculations.
- Waiting-period calculations.
- Occupancy validation.
- Entitlement calculations.
- Contribution calculations.
- Booking eligibility.
- Cancellation rules.
- Commission calculations.

## 20.2 API Testing

Test:

- Authentication.
- Authorization.
- Hotel data isolation.
- Member data isolation.
- CRUD operations.
- Validation errors.
- Payment verification.
- Booking operations.
- Cancellation operations.

## 20.3 Integration Testing

Test interactions between:

- Backend and PostgreSQL.
- Membership and entitlement modules.
- Inventory and booking modules.
- Booking and notification modules.
- Finance and commission modules.

## 20.4 Frontend Testing

Test:

- Login and logout.
- Role-based navigation.
- Forms.
- Search and filters.
- Dashboards.
- Availability calendar.
- Booking flow.
- Cancellation flow.

## 20.5 End-to-End Testing

Use Playwright for important user journeys.

Test the complete workflows:

1. Hotel application and approval.
2. Membership registration.
3. Waiting-period enforcement.
4. Exchange access activation.
5. Inventory publication.
6. Hotel search.
7. Instant booking.
8. Cancellation.
9. Admin monitoring.

## 20.6 Security Testing

Test:

- Unauthorized API requests.
- Cross-hotel data access.
- Cross-member data access.
- Privilege escalation.
- Invalid tokens.
- File upload validation.
- Rate limiting.
- Session handling.

## 20.7 Concurrency Testing

Test simultaneous booking requests for the same inventory.

The system must never confirm more rooms than are available.

---

# 21. Deployment and DevOps Requirements

## 21.1 Environment Separation

Maintain separate environments:

- Development.
- Testing/Staging.
- Production.

Each environment must use separate configuration and credentials.

## 21.2 Containerization

Use Docker for consistent backend and database environments.

Use Docker Compose for local development where appropriate.

## 21.3 CI/CD

Use GitHub Actions for:

- Automated tests.
- Code quality checks.
- Build validation.
- Dependency checks.
- Deployment workflows.

Production deployment must require successful validation.

## 21.4 Configuration

Use environment variables for:

- Database connection.
- Secret keys.
- Authentication configuration.
- File storage.
- Notification providers.
- External integrations.

Never hard-code secrets.

## 21.5 Backup and Recovery

- Schedule automated database backups.
- Protect backup access.
- Test restoration periodically.
- Define recovery procedures.
- Maintain appropriate retention policies.

## 21.6 Monitoring

Monitor:

- Application errors.
- API response times.
- Database health.
- Failed background tasks.
- Booking failures.
- Notification failures.
- Authentication anomalies.

---

# 22. Recommended Project Structure

## 22.1 Backend

```text
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   ├── core/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── repositories/
│   ├── permissions/
│   ├── modules/
│   ├── integrations/
│   ├── tasks/
│   └── main.py
├── migrations/
├── tests/
├── alembic.ini
├── pyproject.toml
├── Dockerfile
└── .env.example
```

## 22.2 Frontend

```text
frontend/
├── src/
│   ├── app/
│   ├── components/
│   ├── features/
│   │   ├── admin/
│   │   ├── hotel/
│   │   └── member/
│   ├── hooks/
│   ├── services/
│   ├── types/
│   ├── utils/
│   └── main.tsx
├── public/
├── tests/
├── package.json
└── vite.config.ts
```

The structure may be adjusted during implementation while preserving module separation.

---

# 23. Pending Technical Dependencies

The following items require approved business decisions before final implementation:

| ID | Pending Requirement | Technical Handling |
|---|---|---|
| D01 | Commission percentage | Configurable |
| D02 | Payment collection workflow | Pending |
| D03 | Commission settlement schedule | Pending |
| D04 | Commission reversal | Pending |
| D05 | Contribution formula | Configurable |
| D06 | Exchange balancing formula | Configurable |
| D07 | Peak-date calendar | Admin-configurable |
| D08 | Additional payment workflow | Pending |
| D09 | Ownership verification rules | Pending |
| D10 | Training fee | Configurable |
| D11 | Training before sales | Pending |
| D12 | Hotel onboarding fee | Pending |
| D13 | Annual platform fee | Pending |
| D14 | Accommodation checklist | Pending |
| D15 | Accepted identity documents | Pending |
| D16 | Immediate relative definition | Pending |
| D17 | Exceptional cancellation documents | Pending |
| D18 | Hotel exit agreement | Legal approval |
| D19 | GST and invoicing | Professional review |
| D20 | Inflation adjustment | Pending |
| D21 | Notification providers | Configurable |
| D22 | Complaint escalation | Pending |
| D23 | Annual entitlement date calculation | Pending |
| D24 | First-year booking window | Pending |
| D25 | Cancellation entitlement adjustment | Pending |
| D26 | Exact entitlement deduction timing | Pending |

No technical implementation may invent business rules for these items.

---

# 24. Technical Acceptance Criteria

The system will be technically acceptable when:

1. All three portals operate through the centralized backend.
2. Authentication and role-based access work correctly.
3. Hotel-level data isolation is enforced.
4. Member-level data isolation is enforced.
5. Hotel onboarding and approval work end to end.
6. Document uploads are securely handled.
7. Membership registration generates unique records.
8. Membership duration and entitlement are calculated correctly.
9. Waiting-period restrictions are enforced.
10. Occupancy validation works correctly.
11. Inventory publication respects room capacity.
12. Contribution records are maintained.
13. Restricted dates are enforced.
14. Search returns eligible properties.
15. Booking validation works on the backend.
16. Instant bookings are confirmed correctly.
17. Concurrent requests cannot overbook inventory.
18. Booking references are generated.
19. Cancellation restrictions are enforced.
20. Membership entitlement records remain consistent.
21. Financial records are maintained separately.
22. Commission calculations use configurable rates.
23. Notifications are generated for required events.
24. Audit logs record important operations.
25. APIs return consistent responses and errors.
26. Automated tests cover critical business rules.
27. Backup and recovery procedures are available.
28. The complete MVP workflow passes end-to-end testing.

---

# 25. Development Standards

1. Follow the approved BRD, PRD and SRS.
2. Do not change the ChabiLelo business model.
3. Do not invent pending business rules.
4. Keep configurable values out of hard-coded business logic.
5. Enforce critical rules in the backend.
6. Use typed, modular and reusable code.
7. Use database transactions for critical operations.
8. Prevent double booking and inventory inconsistency.
9. Maintain strict tenant isolation.
10. Maintain traceable financial and entitlement ledgers.
11. Use version-controlled database migrations.
12. Write automated tests alongside features.
13. Use code reviews and automated quality checks.
14. Keep secrets and sensitive files out of source control.
15. Avoid unnecessary dependencies and overengineering.
16. Build and test module by module.
17. Maintain documentation for APIs and deployment.
18. Do not introduce features outside the approved MVP without authorization.

---

# 26. Final System Definition

ChabiLelo will operate as a centralized, secure and modular web platform connecting independent hotels and their registered members.

The Admin Portal will manage platform operations, hotel verification, memberships, financial monitoring and reporting.

The Hotel Portal will manage hotel profiles, documents, rooms, inventory, memberships and bookings.

The Member Portal will provide membership information, destination discovery, hotel search and eligible accommodation booking.

The backend will enforce membership eligibility, annual entitlement, occupancy, inventory, contribution and cancellation rules.

PostgreSQL will maintain the platform's transactional records, while FastAPI will provide the centralized business APIs.

The initial release will use a modular monolithic architecture designed for maintainability and future expansion.

**The final objective is a secure, reliable and testable MVP that demonstrates the complete ChabiLelo business workflow.**

**END OF SOFTWARE REQUIREMENTS SPECIFICATION**

