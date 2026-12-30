# CHABILELO
## Product Requirements Document (PRD)

**Document Version:** 1.0  
**Project:** ChabiLelo  
**Reference Document:** ChabiLelo BRD v1.0  
**Initial Market:** India  
**Product Type:** Holiday Membership and Centralized Hotel Exchange Platform  
**Development Stage:** MVP Prototype  
**Backend:** Python + FastAPI  
**Database:** PostgreSQL  
**Document Status:** Initial Product Requirements Baseline

---

# 1. Product Overview

## 1.1 Purpose

This document defines the product features, functional requirements, user interactions, system behaviour and acceptance criteria for the ChabiLelo platform.

It translates the approved business requirements into implementable software requirements.

It will guide:

- UI/UX design.
- Frontend development.
- Backend development.
- Database design.
- API development.
- Testing and quality assurance.
- MVP demonstration.

## 1.2 Product Description

ChabiLelo is a centralized platform connecting independently operated hotels across India.

Hotels sell memberships directly to their customers. Registered members use ChabiLelo to discover and book eligible accommodation at other participating hotels.

The product consists of three primary portals:

1. Platform Admin Portal.
2. Hotel Portal.
3. Member Portal.

Each portal provides functionality according to the user's role and permissions.

## 1.3 Main Product Objective

Build a functional platform that manages the complete business workflow:

**Hotel onboarding → Hotel approval → Membership registration → Membership eligibility → Room contribution → Destination discovery → Booking → Stay management → Reporting.**

---

# 2. User Types and Roles

## 2.1 Platform Super Admin

Responsible for complete platform administration.

Permissions include:

- Manage platform users and roles.
- Manage hotels and properties.
- Approve or reject hotel applications.
- Monitor memberships and bookings.
- Manage platform configurations.
- Access reports and audit records.

## 2.2 Platform Administrator

Responsible for day-to-day platform operations.

Permissions depend on assigned administrative access.

## 2.3 Finance/Payment Reviewer

Responsible for reviewing financial records.

Permissions include:

- View membership payment records.
- Review platform commission records.
- Verify submitted payment information.
- Track outstanding and received payments.
- Access relevant financial reports.

## 2.4 Hotel Owner/Admin

Responsible for managing the participating hotel.

Permissions include:

- Manage hotel profile.
- Upload documents.
- Manage rooms and inventory.
- Publish room availability.
- Register memberships.
- View hotel members.
- Manage hotel bookings.
- View financial and operational reports.

## 2.5 Hotel Staff

Responsible for assigned hotel operations.

Access must be limited according to permissions assigned by the hotel administrator.

## 2.6 Member

A customer who has purchased a membership from a participating hotel.

Permissions include:

- View membership information.
- View annual night entitlement.
- Check exchange eligibility.
- Discover participating hotels.
- Search available accommodation.
- Make eligible bookings.
- View booking history.
- Cancel bookings where permitted.

---

# 3. Product Structure

The application will contain three primary portals.

## 3.1 Admin Portal

Centralized platform management.

## 3.2 Hotel Portal

Hotel operations, membership registration and inventory management.

## 3.3 Member Portal

Membership management, hotel discovery and accommodation booking.

Each portal must have separate dashboards, navigation and access permissions.

---

# 4. Admin Portal Requirements

## 4.1 Admin Authentication

The system must provide secure login for authorized platform administrators.

Requirements:

- Login using registered credentials.
- Validate credentials on the backend.
- Prevent unauthorized access.
- Redirect users according to their assigned roles.
- Provide logout functionality.
- Restrict unauthorized API access.

## 4.2 Admin Dashboard

The dashboard should provide an overview of platform operations.

Display:

- Total participating hotels.
- Pending hotel applications.
- Approved hotels.
- Rejected hotels.
- Total memberships sold.
- Active and inactive memberships.
- Total bookings.
- Commission due.
- Commission received.
- Payment verification status.
- Inventory and contribution overview.
- Recent operational activities.

Dashboard figures must be calculated from stored records.

## 4.3 Hotel Application Management

Admin must be able to view and manage hotel applications.

Features:

- View all applications.
- Filter applications by status.
- Open individual applications.
- View submitted hotel information.
- View uploaded documents.
- Check hotel eligibility.
- Identify missing documents.
- Add internal review remarks.
- Approve applications.
- Reject applications.
- Request document re-submission.

Application statuses should distinguish pending review, additional information required, approved and rejected applications.

## 4.4 Hotel Eligibility Verification

The system must support verification of:

- Minimum 40 guest rooms per property.
- Maximum five hotels under the eligible owner/company/group.
- Ownership or operating rights.
- Required business documentation.
- Statutory documents.
- Authorized representative information.

The platform must not automatically approve a hotel merely because its room count satisfies the minimum requirement.

## 4.5 Document Management

Admin must be able to:

- View uploaded documents.
- Download documents where authorized.
- Verify documents.
- Mark documents as missing or invalid.
- Request re-upload.
- Track expiry dates.
- Maintain verification history.

Document actions must be recorded.

## 4.6 Hotel and Property Management

Admin must be able to:

- View approved hotels.
- View individual properties.
- View hotel profiles.
- View ownership information.
- View room counts.
- View room types.
- View destination categories.
- View training status.
- View hotel participation status.

## 4.7 Membership Monitoring

Admin must be able to:

- View all memberships.
- Search memberships.
- Filter by originating hotel.
- View primary member details.
- View membership plan.
- View membership start and end dates.
- View annual entitlement.
- View nights used and remaining.
- View exchange access status.
- View payment verification information.

## 4.8 Commission and Payment Management

The platform must maintain financial records separately from membership records.

Admin/authorized finance users must be able to:

- View membership payment records.
- View applicable commission amounts.
- View payment verification status.
- Record commission payments.
- View outstanding amounts.
- View payment history.
- Track adjustments or reversals where applicable.

Commission percentages must be configurable.

The system must not hard-code the preliminary 18–20% estimate.

## 4.9 Member Access Management

Admin must be able to inspect member exchange access status.

The system must distinguish:

- Membership registered.
- Waiting period in progress.
- Exchange access active.
- Membership expired.
- Membership suspended or otherwise restricted, where applicable.

The exact additional suspension rules must be defined before implementation.

## 4.10 Destination Category Management

Admin must be able to manage the available destination categories.

Initial categories:

- Pilgrimage and spiritual.
- Beach and coastal.
- River and lakeside.
- Jungle, forest and wildlife.
- Himalayan and mountain.
- City and business.
- Heritage and palace.
- Desert.
- Countryside and nature.
- Wellness and spa.
- Adventure.
- Golf and sports.

A property may have multiple categories.

## 4.11 Booking Monitoring

Admin must be able to:

- View all bookings.
- Search by booking reference.
- Filter by hotel.
- Filter by member.
- View booking dates.
- View occupancy.
- View booking status.
- View cancellations.
- View exceptional hotel cancellations.

## 4.12 Contribution and Usage Monitoring

Admin must be able to monitor:

- Memberships sold by each hotel.
- Required room contribution.
- Published inventory.
- Booked room-nights.
- Consumed room-nights.
- Contribution versus usage.

The final contribution calculation formula must remain configurable until approved.

## 4.13 Audit Logs

The platform must record important administrative and business activities.

Examples:

- Hotel approval/rejection.
- Document verification.
- Membership creation or modification.
- Payment verification.
- Access activation.
- Inventory changes.
- Booking creation.
- Booking cancellation.
- Role and permission changes.

Audit records should identify the user, action, relevant record and timestamp.

---

# 5. Hotel Portal Requirements

## 5.1 Hotel Authentication

Hotel users must log in using authorized credentials.

Requirements:

- Secure authentication.
- Role-based access.
- Hotel-level data isolation.
- Logout functionality.
- Access only to the assigned hotel/property records.

## 5.2 Hotel Dashboard

The dashboard should display:

- Hotel profile status.
- Total memberships sold.
- Registered members.
- Active and inactive memberships.
- Room contribution requirement.
- Published room availability.
- Upcoming bookings.
- Current bookings.
- Commission/payment status.
- Training status.
- Recent activities.

## 5.3 Hotel Profile Management

Hotel administrators must be able to view and maintain authorized hotel information.

Fields include:

- Legal business name.
- Hotel/property name.
- Address.
- City and state.
- Owner/company information.
- Authorized representative.
- Contact details.
- Business constitution.
- Guest room count.
- Ownership or operating rights.
- Facilities and amenities.
- Destination categories.

Changes to verified or restricted information may require platform approval.

## 5.4 Document Upload

Hotels must be able to upload the documents required during onboarding.

Features:

- Upload documents.
- View uploaded documents.
- View verification status.
- View missing-document requests.
- Re-upload rejected documents.
- View document expiry information.

Only supported file formats and file sizes should be accepted.

The final permitted formats and limits will be defined during technical design.

## 5.5 Room and Room-Type Management

Hotel administrators must be able to:

- Add room types.
- Edit room information.
- Define room capacity.
- Record room facilities.
- Record room quantities.
- View room inventory.

Room information must accurately reflect the actual accommodation provided.

## 5.6 Destination Category Management

Hotels must be associated with relevant destination categories.

A property can have multiple categories.

Hotels may propose or select applicable categories, subject to platform-controlled category rules.

## 5.7 Room Contribution Management

Hotels must be able to view their contribution requirement.

Features:

- View membership count.
- View applicable contribution requirement.
- View contributed rooms.
- View contribution calendar.
- View consumed room-nights.
- View remaining contribution information.

The final contribution formula will be configurable and must not be assumed by the software.

## 5.8 Availability Calendar

Hotels must be able to manage eligible room availability.

Features:

- Monthly calendar.
- Select dates.
- Publish room availability.
- Define available room quantities.
- Select room types.
- Update future availability.
- View reserved dates.
- View booked dates.
- View restricted dates.

The platform must prevent hotels from publishing inventory beyond the actual available room quantity.

## 5.9 Membership Registration

Hotels must be able to register customers who purchase memberships.

Required information includes:

- Primary member details.
- Contact information.
- Membership plan.
- Membership agreement information.
- Membership start date.
- Applicable membership validity.
- Guest/family composition.
- Identity verification information.
- Payment information and verification status.

After successful registration, the system must generate a unique membership record.

## 5.10 Membership Management

Hotel users must be able to:

- View registered members.
- Search members.
- View membership details.
- View annual entitlement.
- View used and remaining nights.
- View membership validity.
- View exchange access status.
- View booking history associated with members.

Changes to important membership information must be recorded.

## 5.11 Booking Management

Hotels must be able to:

- View incoming bookings.
- View booking references.
- View guest details.
- View check-in and check-out dates.
- View room type.
- View occupancy.
- View booking status.
- View cancellation information.

Bookings made against published instant-booking inventory must not require a separate manual approval.

## 5.12 Guest and Stay Management

Destination hotels must be able to view the information required to host members.

Features:

- View guest composition.
- View primary member details.
- View booking information.
- Record check-in/stay information.
- Maintain stay records.
- View relevant booking history.

## 5.13 Training Records

Hotel administrators must be able to view:

- Nominated representative.
- Training status.
- Training completion information.
- Applicable training fee records.

## 5.14 Hotel Reports

The hotel portal must provide reports for:

- Memberships sold.
- Registered members.
- Membership status.
- Payment records.
- Platform commission payable.
- Room contribution.
- Published availability.
- Bookings received.
- Members hosted.
- Stay records.
- Cancellations.
- Training status.

---

# 6. Member Portal Requirements

## 6.1 Member Authentication

Members must be able to log in using authorized credentials.

The backend must verify membership and access status before providing exchange functionality.

## 6.2 Member Dashboard

The dashboard should display:

- Membership plan.
- Membership validity.
- Membership start and end dates.
- Annual entitlement.
- Nights used.
- Nights remaining.
- Exchange access status.
- Waiting-period information, if applicable.
- Upcoming bookings.
- Previous bookings.
- Applicable charges.

## 6.3 Membership Profile

Members must be able to view:

- Primary member details.
- Originating hotel.
- Membership ID.
- Membership plan.
- Registered guest composition.
- Membership validity.
- Annual entitlement.
- Exchange access status.

Editing sensitive membership information must follow the applicable verification process.

## 6.4 Membership Entitlement Tracking

The platform must maintain annual night entitlements.

Rules:

- Standard entitlement is 10 nights per membership year.
- Membership duration is 10 years.
- Total standard entitlement is 100 nights.
- Nights can be used in one or multiple stays.
- Unused annual nights expire.
- Unused nights do not carry forward automatically.

The dashboard must accurately display:

- Annual allocated nights.
- Nights consumed.
- Remaining nights.
- Membership year.
- Entitlement status.

The system must not deduct nights incorrectly or permit bookings beyond available entitlement.

## 6.5 Exchange Access

The member must not receive exchange access merely because a membership record exists.

The system must check:

- Membership status.
- Six-month initial waiting period.
- Applicable membership validity.
- Other approved access restrictions.

Inactive members must not access destination discovery, hotel search, inventory or booking facilities.

This restriction must be enforced through backend APIs.

## 6.6 Destination Discovery

Eligible members must be able to discover participating hotels.

Features:

- Browse destinations.
- Browse participating properties.
- View property details.
- View categories.
- View facilities.
- View room information.
- View applicable accommodation conditions.

## 6.7 Hotel Search and Filters

Members must be able to search using:

- Country.
- State.
- Region.
- City.
- Locality.
- Property type.
- Destination category.
- Room type.
- Occupancy.
- Facilities.
- Surroundings and views.
- Check-in date.
- Check-out date.
- Availability.
- Restricted dates.
- Additional charges.

Search results must only show eligible participating properties and relevant available inventory.

## 6.8 Property Details

Each property detail page should display:

- Hotel/property name.
- Location.
- Destination categories.
- Property description.
- Available room types.
- Room occupancy.
- Facilities and amenities.
- Accommodation details.
- Available dates.
- Relevant restrictions.
- Applicable additional charges.

The system must not advertise facilities that the property does not provide.

## 6.9 Booking

Members must be able to:

1. Select a property.
2. Select check-in and check-out dates.
3. Select room type.
4. Enter guest composition.
5. Review available inventory.
6. Review membership entitlement.
7. Review restrictions and applicable charges.
8. Confirm the booking.
9. Receive a unique booking reference.

The system must validate all booking conditions before confirmation.

## 6.10 Booking History

Members must be able to view:

- Booking reference.
- Destination hotel.
- Check-in date.
- Check-out date.
- Number of nights.
- Room details.
- Guest information.
- Booking status.
- Applicable charges.
- Cancellation information.

## 6.11 Booking Cancellation

Members may cancel bookings without cancellation charges when cancellation is made at least seven days before check-in.

Cancellation within the final seven days is not permitted under the current policy.

The system must:

- Check the cancellation deadline.
- Allow eligible cancellation requests.
- Reject ineligible requests.
- Update booking status.
- Update inventory and entitlement records correctly.
- Notify relevant parties.

The entitlement adjustment after cancellation must follow the approved membership policy. It must not be invented by the development team.

---

# 7. Membership Business Logic

## 7.1 Membership Configuration

The system must support the standard membership:

- Duration: 10 years.
- Annual entitlement: 10 nights.
- Total entitlement: 100 nights.

Membership plans must store their applicable occupancy configurations.

## 7.2 Occupancy Validation

Initial configurations:

| Membership plan | Adults | Children |
|---|---:|---:|
| Couple Plan | 2 | 0 |
| Family Plan | 2 | 2 |
| Super Family Plan | 4 | 2 |

The primary member is included in the adult capacity.

Validation rules:

- Total adults must not exceed the selected plan.
- Total children must not exceed the selected plan.
- Unused child capacity cannot be converted into adult capacity.
- Primary member must be present.
- Other guests cannot independently use the membership.

## 7.3 Waiting Period

The first exchange access activation must respect the six-month waiting period from membership agreement signing.

The system must calculate the applicable eligibility date and prevent early access.

The exact annual entitlement date calculation must follow the final membership terms.

## 7.4 Booking Advance Period

From the second membership year onward, bookings must be made at least two months before check-in.

The system must enforce this rule.

The first-year booking-window behaviour after the six-month waiting period must follow the approved membership terms. It must not be assumed.

## 7.5 Peak Dates

The system must support up to 100 restricted days per year.

During restricted dates:

- Membership exchange bookings are not allowed.
- Members cannot consume membership nights for an exchange stay.
- The dates must be excluded from eligible exchange inventory.

The calendar must be configurable by authorized administrators.

---

# 8. Hotel Inventory and Contribution Logic

## 8.1 Contribution Records

The system must maintain a contribution record for every participating property.

It should track:

- Hotel/property.
- Membership count.
- Applicable contribution requirement.
- Room types.
- Contributed availability.
- Published dates.
- Consumed room-nights.
- Remaining contribution information.

## 8.2 Contribution Example

The BRD provides this illustration:

For 26 memberships:

- Annual entitlement: 10 nights per membership.
- Total potential annual entitlement: 260 nights.
- One room must be made available for at least 265 eligible days under the discussed model.

This is an illustration, not the finalized calculation formula.

The software must allow the final formula to be configured after business validation.

## 8.3 Inventory Validation

Before publishing availability, the system must validate:

- Property is approved and active.
- Room type exists.
- Room quantity is valid.
- Date is eligible.
- Inventory is not already committed.
- Availability does not exceed actual room capacity.
- Contribution restrictions are satisfied.

## 8.4 Inventory Reservation

When a member confirms a booking:

- The selected inventory must be reserved.
- The available quantity must be updated.
- Duplicate bookings must be prevented.
- The booking and inventory update must be processed consistently.

## 8.5 Exchange Imbalance

When a member's requested exchange stay cannot be supported by the applicable contribution/quota:

The platform may:

- Display an option for a separately paid stay at the prevailing market rate, if permitted by the destination hotel; OR
- Display the property as unavailable.

The system must not automatically convert an exchange booking into a paid booking without the member's explicit acceptance.

The final balancing formula remains pending.

## 8.6 Hotel-to-Hotel Settlement

The system must not introduce ordinary accommodation payments between participating hotels.

Contribution and usage are recorded centrally.

Platform commission is managed separately.

---

# 9. Booking Management Requirements

## 9.1 Booking Validation

Before confirming a booking, the backend must validate:

1. Member authentication.
2. Active exchange access.
3. Membership validity.
4. Available annual nights.
5. Guest occupancy.
6. Eligible booking dates.
7. Peak-date restrictions.
8. Advance booking requirements, where applicable.
9. Destination hotel participation status.
10. Published room availability.
11. Applicable additional charges.

## 9.2 Instant Booking

Bookings against published instant-booking inventory must be confirmed without manual destination hotel approval.

The system must generate a unique booking reference.

## 9.3 Booking Data

Each booking must maintain:

- Booking ID.
- Membership ID.
- Primary member.
- Originating hotel.
- Destination hotel.
- Check-in date.
- Check-out date.
- Number of nights.
- Guest composition.
- Room type.
- Additional charges.
- Booking status.
- Booking timestamp.
- Cancellation conditions.

## 9.4 Booking Notifications

After successful booking:

- Member receives confirmation.
- Destination hotel receives booking information.
- Booking appears in relevant dashboards.
- Inventory is updated.
- Membership entitlement is updated according to the approved usage rules.

---

# 10. Hotel Cancellation and Exceptional Situations

Hotels must honour confirmed bookings.

Exceptional cancellation may be permitted in genuine circumstances such as:

- Natural calamities.
- Riots.
- War.
- Government-declared emergencies.
- Other approved force majeure situations.

The system must support:

- Hotel cancellation request/record.
- Reason entry.
- Supporting information, where required.
- Admin visibility.
- Member notification.
- Booking status update.
- Audit record.

The hotel remains primarily responsible for its contractual accommodation obligations.

---

# 11. Hotel Exit Management

If a hotel exits ChabiLelo:

- The hotel must be identifiable as inactive or exited.
- New exchange inventory must no longer be published by that property.
- Existing records must remain accessible to authorized administrators.
- Existing bookings must remain visible and traceable.
- Membership obligations and refunds remain the responsibility of the originating hotel under the BRD.

The platform must not automatically transfer the hotel's membership liability to ChabiLelo.

The detailed exit workflow and contractual handling remain subject to legal approval.

---

# 12. Accommodation and Additional Charges

## 12.1 Included Accommodation

The platform must display the basic accommodation offered by each property.

The intended standard is broadly equivalent to three-star accommodation in India.

Actual property facilities must be displayed accurately.

## 12.2 Excluded Services

The following are not automatically included:

- Breakfast, lunch and dinner.
- Tea, coffee and beverages.
- Room service.
- Laundry.
- Extra beds.
- Transfers and transport.
- Spa and wellness services.
- Paid recreation.
- Activities and entertainment.
- Premium amenities.
- Other separately chargeable services.

## 12.3 Charge Disclosure

Before confirming a booking, the member must be able to view applicable compulsory and additional charges.

The destination hotel charges members directly for excluded services.

Where separate paid accommodation is offered, the prevailing market rate must be disclosed before acceptance.

---

# 13. Financial and Payment Management

## 13.1 Membership Payment Records

The system must record:

- Membership reference.
- Originating hotel.
- Member.
- Membership amount, where provided.
- Payment date.
- Payment method/reference.
- Payment verification status.
- Relevant financial remarks.

## 13.2 Platform Commission

Commission rates must be configurable.

The system must support:

- Commission calculation.
- Commission records.
- Amount due.
- Amount received.
- Payment verification.
- Outstanding balances.
- Payment history.

The final commission percentage and settlement schedule remain pending.

## 13.3 Simulated Transactions

During MVP development, simulated payment verification may be used.

Simulated records must be clearly identified and must not be presented as real financial transactions.

## 13.4 Taxes

Applicable taxes must be displayed separately where relevant.

Final GST, invoicing and accounting treatment must follow approved business and professional guidance.

---

# 14. Notifications

The platform must support notifications for important business events.

## 14.1 Hotel Notifications

- Application received.
- Missing documents.
- Hotel approval or rejection.
- Training reminders.
- Membership registration.
- Payment/commission status.
- Booking received.
- Booking confirmation.
- Booking cancellation.
- Inventory and contribution alerts.

## 14.2 Member Notifications

- Membership registration.
- Waiting-period information.
- Exchange access activation.
- Booking confirmation.
- Booking details.
- Cancellation information.
- Check-in reminders.
- Membership expiry reminders.

## 14.3 Admin Notifications

Relevant alerts should include:

- New hotel applications.
- Document re-submissions.
- Payment verification requirements.
- Hotel inventory issues.
- Exceptional cancellations.
- Important operational events.

Notification channels may include:

- In-app notifications.
- Email.
- SMS.
- WhatsApp.

The actual providers and integrations remain pending.

---

# 15. Search, Filters and Discovery

## 15.1 Search Requirements

The member must be able to search participating hotels using destination and property information.

## 15.2 Filter Requirements

Filters must support the fields defined in the BRD:

- Location.
- Property type.
- Destination category.
- Room type.
- Occupancy.
- Facilities.
- Surroundings and views.
- Dates.
- Availability.
- Restricted dates.
- Additional charges.

## 15.3 Search Result Behaviour

Search results must:

- Display only participating properties.
- Respect property participation status.
- Respect exchange eligibility.
- Respect selected dates.
- Display relevant room availability.
- Show accurate property information.
- Clearly distinguish unavailable properties.

---

# 16. Reports and Analytics

## 16.1 Admin Reports

- Total hotels.
- Pending applications.
- Approved and rejected hotels.
- Hotel eligibility.
- Memberships sold.
- Active and inactive memberships.
- Commission due and received.
- Payment verification.
- Total bookings.
- Hotel inventory.
- Contribution versus usage.
- Booking cancellations.
- Training completion.
- Operational activity.

## 16.2 Hotel Reports

- Memberships sold.
- Registered members.
- Membership status.
- Payment records.
- Commission payable.
- Room contribution.
- Published availability.
- Bookings received.
- Members hosted.
- Stay records.
- Cancellations.
- Training status.

## 16.3 Member Reports

The member dashboard must display:

- Membership plan.
- Membership validity.
- Annual entitlement.
- Nights used.
- Nights remaining.
- Exchange access status.
- Upcoming bookings.
- Previous bookings.
- Applicable charges.

---

# 17. User Interface and Navigation Requirements

## 17.1 General Design

The application should provide a clean, professional and easy-to-use interface.

The design must prioritize:

- Simple navigation.
- Clear information hierarchy.
- Readable dashboards.
- Consistent layouts.
- Responsive screens.
- Clear form validation.
- Understandable status indicators.
- Consistent date and currency formats.

## 17.2 Portal Separation

Each portal must have its own navigation and dashboard.

Users must not see unrelated functions from other roles.

## 17.3 Forms

All forms must:

- Clearly identify required fields.
- Validate input.
- Display useful error messages.
- Prevent invalid submissions.
- Preserve entered information where practical after validation errors.
- Display success or failure feedback.

## 17.4 Tables and Lists

Administrative and hotel records should support:

- Search.
- Filtering.
- Sorting where useful.
- Pagination.
- Record details.
- Relevant status indicators.

## 17.5 Calendar

Inventory and booking calendars must support:

- Monthly navigation.
- Date selection.
- Restricted-date visibility.
- Available room quantities.
- Booked dates.
- Published availability.

---

# 18. Data and System Requirements

The product must maintain structured records for:

- Users and roles.
- Hotel owners/groups.
- Hotels and properties.
- Documents and licences.
- Agreements.
- Training records.
- Room types.
- Room inventory.
- Exchange contributions.
- Membership plans.
- Memberships.
- Primary members.
- Registered guests.
- Membership payments.
- Platform commission.
- Member access status.
- Destination categories.
- Property category mappings.
- Bookings.
- Booking guests.
- Booking charges.
- Stay records.
- Contribution and usage ledger.
- Cancellations.
- Refunds and adjustments, where applicable.
- Fees.
- Notifications.
- Audit logs.

All important records must have unique identifiers and appropriate relationships.

---

# 19. Non-Functional Requirements

## 19.1 Security

- Secure authentication.
- Role-based access control.
- Backend authorization.
- Hotel-level tenant isolation.
- Member-level data isolation.
- Secure document access.
- Encryption in transit.
- Protection of stored sensitive information.
- Secure payment verification records.

## 19.2 Data Integrity

- Prevent duplicate or invalid records.
- Maintain consistent membership entitlements.
- Prevent double booking.
- Maintain accurate inventory.
- Maintain traceable payment records.
- Maintain booking and cancellation history.

## 19.3 Performance

The platform should provide responsive navigation and reasonable response times for common operations.

Search, dashboards and booking validation should be designed to work efficiently as hotel and membership records increase.

Exact performance targets will be established during technical design and testing.

## 19.4 Reliability

- Database backups.
- Error monitoring.
- Consistent transaction handling.
- Protection against failed or partial booking updates.
- Appropriate recovery procedures.

## 19.5 Scalability

The architecture should support future growth in:

- Participating hotels.
- Properties.
- Members.
- Membership transactions.
- Inventory records.
- Bookings.
- Administrative users.

## 19.6 Auditability

Important changes must be traceable through audit records.

## 19.7 Compatibility

The application should support modern desktop and mobile browsers.

Responsive layouts should be provided for the three portals.

---

# 20. MVP Scope and Priorities

## 20.1 Core MVP Modules

| Module | Priority |
|---|---|
| Authentication and role management | Essential |
| Admin dashboard | Essential |
| Hotel application and approval | Essential |
| Hotel document management | Essential |
| Hotel profile management | Essential |
| Room and room-type management | Essential |
| Membership registration | Essential |
| Membership entitlement tracking | Essential |
| Waiting-period and access control | Essential |
| Room contribution management | Essential |
| Availability calendar | Essential |
| Destination discovery | Essential |
| Hotel search and filters | Essential |
| Instant booking | Essential |
| Booking history | Essential |
| Cancellation enforcement | Essential |
| Contribution and usage monitoring | Essential |
| Basic financial records | Essential |
| Basic reports | Essential |
| Notifications | Basic MVP capability |
| Audit logs | Essential |

## 20.2 Outside Initial MVP

The following should not be treated as mandatory unless separately approved:

- Full payment gateway integration.
- Automated bank reconciliation.
- Advanced accounting software integration.
- Complex hotel revenue settlement.
- Advanced loyalty programmes.
- Native Android/iOS applications.
- AI-based recommendations.
- Dynamic pricing engines.
- Automated legal document generation.
- Advanced marketing automation.

These may be considered in future releases.

---

# 21. Main Product Workflows

## 21.1 Hotel Onboarding

1. Hotel submits application.
2. System records application.
3. Hotel uploads required documents.
4. Admin reviews eligibility and documents.
5. Admin requests missing information if necessary.
6. Hotel submits corrections.
7. Admin approves or rejects application.
8. Approved hotel receives portal access.
9. Hotel completes applicable onboarding requirements.

## 21.2 Membership Registration

1. Hotel logs in.
2. Hotel opens membership registration.
3. Hotel enters primary member information.
4. Hotel selects membership plan.
5. Hotel records guest composition.
6. Hotel records agreement and payment information.
7. System creates membership.
8. System calculates membership validity and waiting period.
9. Member receives registration information.
10. Exchange access remains restricted until eligible.

## 21.3 Member Booking

1. Member logs in.
2. Backend verifies exchange access.
3. Member searches for a destination.
4. Member selects dates and occupancy.
5. System checks membership entitlement.
6. System checks restricted dates.
7. System checks advance booking rules.
8. System checks destination inventory.
9. Available properties are displayed.
10. Member selects a room.
11. System displays relevant conditions and charges.
12. Member confirms booking.
13. System reserves inventory and records entitlement usage.
14. Booking reference is generated.
15. Member and destination hotel receive confirmation.

## 21.4 Booking Cancellation

1. Member opens booking details.
2. Member requests cancellation.
3. System checks the cancellation deadline.
4. If eligible, cancellation is processed.
5. Booking status is updated.
6. Inventory is updated.
7. Entitlement adjustment follows the approved policy.
8. Relevant parties receive notifications.

If cancellation is within the final seven days, the system rejects the request under the current policy.

## 21.5 Inventory Publication

1. Hotel opens availability calendar.
2. Hotel selects a date.
3. Hotel selects room type.
4. Hotel enters available quantity.
5. System validates room capacity and contribution restrictions.
6. Hotel publishes availability.
7. Inventory becomes available for eligible member searches.

---

# 22. Product Acceptance Criteria

The MVP must satisfy the following:

1. Authorized users can log in according to their roles.
2. Admin can review and approve hotel applications.
3. Hotels can submit and maintain required documents.
4. Hotels can maintain their property and room information.
5. Hotels can register memberships.
6. The system correctly records the 10-year membership duration.
7. The system correctly records 10 annual nights.
8. Unused annual nights expire without automatic carry-forward.
9. The six-month waiting period is enforced.
10. Exchange access is restricted for ineligible members.
11. Occupancy rules are enforced.
12. Hotel room contributions can be recorded and monitored.
13. Hotels can publish eligible room availability.
14. Restricted dates are excluded from exchange bookings.
15. Members can search participating hotels.
16. Search results reflect eligible availability.
17. Members can book available inventory instantly.
18. Duplicate bookings are prevented.
19. Booking references are generated.
20. Member and destination hotel can view confirmed bookings.
21. Cancellation rules are enforced.
22. Exceptional hotel cancellations can be recorded.
23. Membership and booking records are maintained accurately.
24. Commission and payment records can be monitored.
25. Hotels cannot access another hotel's confidential information.
26. Members cannot access another member's records.
27. Admin can monitor platform operations.
28. Contribution and usage records can be viewed.
29. Important activities are recorded in audit logs.
30. The complete business workflow can be demonstrated using controlled sample data.

---

# 23. Pending Requirements and Configuration Dependencies

The following BRD decisions must remain configurable or pending until approved:

| ID | Requirement / Decision | Product Handling |
|---|---|---|
| D01 | Platform commission | Configurable percentage |
| D02 | Payment collection | Record preferred hotel collection; final workflow pending |
| D03 | Commission payment schedule | Pending configuration |
| D04 | Commission refund/reversal | Pending |
| D05 | Room contribution formula | Configurable calculation |
| D06 | Exchange balancing formula | Support unavailable or separately paid option |
| D07 | Exact peak-date calendar | Admin-configurable dates |
| D08 | Additional payment collection | Payment workflow pending |
| D09 | Ownership/control definition | Admin verification policy pending |
| D10 | Training fee | Configurable fee |
| D11 | Training before sales | Pending |
| D12 | Hotel onboarding fee | Pending |
| D13 | Annual platform fee | Pending |
| D14 | Accommodation checklist | Pending |
| D15 | Accepted identity documents | Pending |
| D16 | Immediate relative definition | Pending |
| D17 | Exceptional cancellation documentation | Pending |
| D18 | Hotel exit agreement | Legal approval required |
| D19 | GST and invoicing | Professional review required |
| D20 | Inflation adjustment | Pending |
| D21 | Notification providers | Pending |
| D22 | Complaint and support escalation | Pending |
| D23 | Annual entitlement date calculation | Pending |

No software behaviour should be invented for these items.

---

# 24. Development Guidelines

1. Follow the approved BRD and PRD.
2. Do not change the ChabiLelo business model.
3. Do not invent pending business rules.
4. Keep changeable business values configurable.
5. Enforce all critical rules in backend APIs.
6. Maintain strict hotel-level data isolation.
7. Maintain accurate membership entitlement records.
8. Prevent double booking and inventory inconsistency.
9. Keep financial records separate from membership records.
10. Maintain complete booking and cancellation history.
11. Clearly distinguish simulated and real transactions.
12. Build and test modules phase by phase.
13. Avoid unnecessary features outside the MVP.
14. Maintain an architecture that can support future expansion.

---

# 25. Final Product Definition

ChabiLelo will provide three connected portals through one centralized platform.

The Admin Portal manages participating hotels, membership records, financial monitoring, inventory oversight and platform operations.

The Hotel Portal allows participating hotels to manage their properties, register memberships, publish room availability and manage incoming bookings.

The Member Portal allows eligible members to view their membership entitlement, discover participating hotels and book available accommodation across the network.

The platform must enforce the approved membership, occupancy, waiting-period, availability and cancellation rules while maintaining accurate and secure records.

**The immediate product goal is a working MVP that demonstrates the complete ChabiLelo business workflow.**

**END OF PRODUCT REQUIREMENTS DOCUMENT**

