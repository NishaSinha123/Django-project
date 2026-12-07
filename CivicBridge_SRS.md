# CivicBridge — Software Requirements Specification

| Cover information | Details |
|---|---|
| Project name | CivicBridge |
| Course code | [Enter course code] |
| Course name | [Enter course name] |
| Student names | [Enter student names] |
| Student registration numbers | [Enter registration numbers] |
| Prepared for | Continuous Assessment 3 |
| Semester | Autumn 2026 |
| Document version | 1.0 |
| Date | 30 November 2026 |

> **Before submission:** Replace the bracketed course and student fields in this document and add the actual GitHub repository URL in Section 5. CivicBridge has not been publicly deployed; Section 6 states this explicitly.

## Revision History

| Version | Date | Description | Author |
|---|---|---|---|
| 1.0 | 30 November 2026 | Initial Software Requirements Specification | [Enter author/team] |

## Table of Contents

In Microsoft Word, apply Heading styles to the section headings and insert an automatic Table of Contents here.

1. Introduction
   1.1 Purpose
   1.2 Scope
   1.3 Definitions, Acronyms, and Abbreviations
   1.4 References
   1.5 Overview
2. General Description
   2.1 Product Perspective
   2.2 Product Functions
   2.3 User Characteristics
   2.4 General Constraints
   2.5 Assumptions and Dependencies
3. Specific Requirements
   3.1 External Interface Requirements
   3.2 Functional Requirements
   3.5 Non-Functional Requirements
   3.7 Design Constraints
   3.9 Other Requirements
4. Analysis Models
   4.1 Data Flow Diagrams
5. GitHub Link
6. Deployed Link

# 1. Introduction

CivicBridge is a web platform for bringing community members, universities, and industry organizations together to address societal challenges. Citizens can submit and support challenges. University and industry users can propose solutions, and challenge owners or moderators can accept proposals to create collaborative projects. Projects support team membership, milestones, progress updates, industry partnership requests, and completion tracking.

This Software Requirements Specification (SRS) describes CivicBridge’s purpose, scope, user roles, interfaces, functional requirements, non-functional targets, constraints, and analysis models. It is intended to guide the development, testing, demonstration, and evaluation of the system.

## 1.1 Purpose

The purpose of this SRS is to describe the requirements for CivicBridge in a clear, testable, and traceable form. It is intended for:

- Course assessors evaluating the software project.
- Developers implementing or maintaining the platform.
- Testers verifying that the application’s workflows and access rules behave as expected.
- Demonstrators and stakeholders reviewing the platform’s scope and limitations.

The requirements describe current system behavior where it has been confirmed from the project source. Performance and availability requirements are stated as target acceptance criteria; they have not been established by production monitoring or load testing.

## 1.2 Scope

The software product is **CivicBridge**, a Django-based web application for crowdsourcing societal challenges and coordinating collaborative responses.

CivicBridge provides:

- Account registration with role selection for citizens, universities, and industry users.
- User profiles and organization profiles, including moderator-controlled organization verification.
- Challenge submission, review, browsing, searching, filtering, comments, and upvotes.
- Solution proposals from university and industry users.
- Proposal decisions by challenge owners or moderators.
- Automatic project creation when a proposal is accepted.
- Project membership, milestones, progress updates, and industry partnership requests.
- In-app notifications for selected workflow events.
- Role-based dashboards and summary analytics.
- JSON API endpoints for challenges, proposals, and projects.
- Django admin tools for managing users, reviewing challenges, and verifying organizations.

The current implementation is a web application and API, not a deployed public service. The application is configured for SQLite by default and can use PostgreSQL through environment variables. Production hosting, operational support, monitoring, and service-level guarantees are outside the current confirmed scope.

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
|---|---|
| API | Application Programming Interface; endpoints that exchange structured data, such as JSON. |
| Citizen | A registered user who can submit and support challenges and participate in comments. |
| Challenge | A community-reported societal issue requiring attention or a solution. |
| DRF | Django REST Framework, used to provide JSON API endpoints. |
| Industry user | A registered industry-role user associated with an organization. |
| Milestone | A dated or undated project objective that can be marked complete. |
| Moderator | A user with the moderator role or Django staff privileges who can review challenges and organizations. |
| Organization | An entity linked to a university- or industry-role user, with type, description, website, logo, and verification state. |
| Proposal | A university or industry user’s suggested approach to an approved challenge. |
| Project | A collaborative effort created when a proposal is accepted. |
| SRS | Software Requirements Specification. |
| University user | A registered university-role user associated with an organization. |
| Upvote | A logged-in user’s support for a challenge. A user can toggle their vote on or off. |

## 1.4 References

1. **CivicBridge README**, project setup, feature summary, demo account information, and API overview. Repository file: `README.md`.
2. **CivicBridge source code**, including Django settings, models, forms, views, URL configurations, templates, migrations, tests, and the `seed_demo_data` management command.
3. **Django documentation**, https://docs.djangoproject.com/
4. **Django REST Framework documentation**, https://www.django-rest-framework.org/
5. **Bootstrap documentation**, https://getbootstrap.com/docs/
6. **Software Requirements Specification format** supplied for Continuous Assessment 3.

## 1.5 Overview

Section 2 describes the product context, major functions, users, constraints, and assumptions. Section 3 specifies external interfaces, functional requirements, non-functional targets, design constraints, and other requirements. Section 4 describes the main data-flow models. Sections 5 and 6 identify the repository and deployment links.

# 2. General Description

This section provides background to help readers understand the detailed requirements. The specific, testable requirements are listed in Section 3.

## 2.1 Product Perspective

CivicBridge is a browser-based application built with Django. It uses Django templates for its user interface and Bootstrap 5 styling loaded from a CDN. Django REST Framework provides JSON endpoints for selected resources.

The system is organized into Django applications:

| Application | Responsibility |
|---|---|
| `accounts` | Custom user model, roles, profiles, organizations, notifications, registration, login, and profile editing. |
| `challenges` | Challenge categories, challenge submission and moderation, comments, and upvotes. |
| `collaboration` | Proposals, projects, milestones, project updates, partnership requests, and related workflows. |
| `dashboard` | Home page statistics and role-specific dashboards. |
| `api` | Serializers, viewsets, and API permissions for challenges, proposals, and projects. |
| `civicbridge` | Project settings and root URL, ASGI, and WSGI configuration. |

SQLite is the default database. PostgreSQL can be configured through environment variables. Uploaded media is stored under the configured media location; a persistent production media-storage service has not been configured or verified.

## 2.2 Product Functions

CivicBridge supports the following major functions:

1. Register and authenticate users with an eligible role.
2. Maintain user profiles and organization information.
3. Submit challenges for moderator review.
4. Approve or reject challenges.
5. Search and filter publicly visible challenges.
6. Comment on challenges, including one-level replies.
7. Toggle a support vote on an approved challenge.
8. Submit proposals to approved challenges as a university or industry user with an organization profile.
9. Allow the challenge owner or a moderator to accept or reject a proposal.
10. Create a project when a proposal is accepted and move its challenge to In Progress.
11. Manage project members, milestones, progress posts, and partnership requests.
12. Mark a project complete and its associated challenge Solved.
13. Notify relevant users of selected events.
14. Display role-based dashboards and summary analytics.
15. Provide JSON API endpoints for challenges, proposals, and projects.
16. Provide administration tools for challenge moderation and organization verification.

## 2.3 User Characteristics

| User type | General characteristics and system use |
|---|---|
| Citizen | Uses the site to raise issues, support visible challenges, and contribute comments. |
| University user | Represents a university organization, submits solution proposals, and participates in projects. |
| Industry user | Represents an industry organization, submits proposals, and may offer project resources or partnerships. |
| Moderator / administrator | Reviews challenges and organizations and may manage the site through moderator actions or Django admin. |
| Visitor | Can view public pages and publicly visible challenges without logging in. |

The interface is intended for users with a standard modern web browser and basic web literacy. The implementation uses responsive Bootstrap styling; accessibility compliance has not been formally audited.

## 2.4 General Constraints

- The application uses Django 5.x and Python 3.11 or newer, as specified by its dependencies and project documentation.
- The custom user model is `accounts.User`. It must be configured before the project’s initial migrations are applied.
- SQLite is the local default database. PostgreSQL requires appropriate environment variables and a PostgreSQL service.
- The interface uses Django templates and Bootstrap 5 from a CDN; it does not use a separate frontend framework.
- Users must be authenticated for actions such as submitting challenges, commenting, upvoting, and using project collaboration actions.
- University and industry users need an organization profile to submit proposals.
- The application’s default settings are for local development. They are not sufficient by themselves as a production security configuration.

## 2.5 Assumptions and Dependencies

- Users have access to an internet-connected device and a modern browser.
- The application server can reach its configured database.
- Bootstrap styling is available from the configured CDN when the client has internet access.
- Users can access the application’s media storage to view uploaded images and attachments.
- Moderators are available to review challenge submissions and organization details.
- Production use will provide a secure secret key, appropriate allowed hosts, HTTPS, a persistent database, and persistent media storage.
- The demo seed command is for development demonstration; its sample credentials must not be used in a production environment.

# 3. Specific Requirements

Requirements in this section have unique IDs. “Must” requirements describe required system behavior. Non-functional measurements are stated as proposed acceptance targets and require further verification before they can be claimed as achieved.

## 3.1 External Interface Requirements

### 3.1.1 User Interfaces

The system shall provide responsive, browser-based pages using Django templates and Bootstrap 5.

The user interface shall include:

- A shared base layout with navigation, role-aware links, feedback messages, and footer.
- Home and challenge listing pages.
- Challenge detail, submission, and moderation controls.
- Registration, login, profile, and notification pages.
- Proposal submission and detail pages.
- Project detail pages with team, milestones, updates, and partnership-request information.
- Role-based dashboards for citizens, university users, industry users, and moderators.
- Form validation feedback and visible error messages.

The interface shall adapt its layout for common desktop and mobile screen sizes. Formal accessibility certification is not part of the current implementation.

### 3.1.2 Hardware Interfaces

CivicBridge has no direct hardware interface requirements. Users access the application using a computer, tablet, or smartphone capable of running a supported web browser. The server requires resources sufficient to run Python, Django, the configured database, and media handling.

### 3.1.3 Software Interfaces

| Interface | Requirement |
|---|---|
| Web framework | The server application shall use Django 5.x. |
| Database | The application shall support SQLite as its default local database and PostgreSQL through environment-based configuration. |
| JSON API | The system shall expose API endpoints using Django REST Framework. |
| Forms | The site shall use Django forms and model forms, with crispy forms and the Bootstrap 5 template pack. |
| Image handling | The application shall use Pillow for image uploads. |
| Configuration | Environment-specific settings shall be configurable using environment variables and a `.env` file for local development. |
| Browser styling | Bootstrap 5 styling shall be loaded from a CDN. |

### 3.1.4 Communications Interfaces

- Browser-to-server communication shall use HTTP during local development.
- A production deployment shall use HTTPS for browser and API traffic.
- API clients shall communicate using HTTP methods and JSON representations supported by the REST API.
- Session-based authentication and HTTP Basic authentication are configured for the API.
- Production email delivery is not included in the currently confirmed requirements.

## 3.2 Functional Requirements

### 3.2.1 FR-01: Account Registration, Authentication, and Profiles

**Priority:** High

#### 3.2.1.1 Introduction

The system shall allow users to register, log in, log out, and maintain personal profile information. Registration offers Citizen, University, and Industry roles. Moderator access is not available through public registration.

#### 3.2.1.2 Inputs

- Username, email address, first name, and last name.
- Password and password confirmation.
- Requested eligible user role.
- Profile biography and location.
- For university and industry users: organization name, type, description, website, and optional logo.

#### 3.2.1.3 Processing

- The system shall validate required registration fields and password rules.
- The system shall create the account with the selected eligible role.
- A profile shall be created for the new user.
- University and industry users shall be able to submit organization information for moderator review.
- Organization verification status shall only be changed through authorized moderation/admin actions.

#### 3.2.1.4 Outputs

- A registered user shall be logged in and directed to the dashboard.
- The user shall be able to view and edit their personal and eligible organization profile.
- Organization verification status shall be shown to the organization owner.

#### 3.2.1.5 Error Handling

- Invalid or missing form data shall be redisplayed with validation errors.
- A duplicate username or invalid email shall not create a new account.
- Unauthorized attempts to access restricted pages shall be denied or redirected to login.

### 3.2.2 FR-02: Challenge Submission and Moderation

**Priority:** High

#### 3.2.2.1 Introduction

The system shall allow logged-in users to submit societal challenges. New challenges shall be created with Pending status and shall require moderator approval before public display.

#### 3.2.2.2 Inputs

- Challenge title and description.
- Category: Health, Education, Environment, Agriculture, Infrastructure, Governance, or Other.
- Location and impact level: Low, Medium, or High.
- Optional challenge image.

#### 3.2.2.3 Processing

- The system shall associate a submitted challenge with its creator and submission time.
- The system shall assign Pending status to a new challenge.
- A moderator or staff administrator shall be able to approve or reject a pending challenge.
- Approval shall make the challenge publicly visible and notify the challenge creator.
- Rejection shall prevent the challenge from appearing in the public challenge list.

#### 3.2.2.4 Outputs

- The submitter shall receive a confirmation that the challenge is awaiting review.
- Moderators shall be able to find pending submissions.
- Approved challenges shall appear in public challenge browsing.
- The challenge owner shall receive an in-app notification when the challenge is approved.

#### 3.2.2.5 Error Handling

- Required fields shall be validated before saving.
- A user who is not authorized to moderate shall not be able to approve or reject a challenge.
- A challenge that is not pending shall not be changed through the moderation action.

### 3.2.3 FR-03: Challenge Discovery, Comments, and Upvotes

**Priority:** High

#### 3.2.3.1 Introduction

The system shall allow users to browse public challenges, search and filter the challenge list, support challenges, and participate in discussions.

#### 3.2.3.2 Inputs

- Search text.
- Optional category, status, impact level, and location filters.
- Sort preference: newest or most upvoted.
- Upvote toggle request.
- Comment text and, optionally, the ID of a top-level comment to reply to.

#### 3.2.3.3 Processing

- Public challenge listings shall exclude Pending and Rejected challenges.
- The list shall support pagination.
- Logged-in users shall be able to toggle their own upvote on an eligible challenge.
- Logged-in users shall be able to comment.
- Replies shall be limited to one level beneath a top-level comment.

#### 3.2.3.4 Outputs

- The system shall display matching challenges and their support counts.
- Upvote actions shall return an updated vote state and count.
- Comments and one-level replies shall be displayed on the challenge detail page.

#### 3.2.3.5 Error Handling

- An unauthenticated user attempting to upvote or comment shall be directed to authentication.
- Invalid comment input shall be redisplayed with validation feedback.
- Upvote requests against Pending or Rejected challenges shall not be accepted.
- Search or filter parameters that match no challenges shall display an empty-result message.

### 3.2.4 FR-04: Proposal Submission and Decision

**Priority:** High

#### 3.2.4.1 Introduction

University and industry users shall be able to propose solutions to approved challenges. The challenge owner or a moderator shall be able to accept or reject submitted proposals.

#### 3.2.4.2 Inputs

- Approved challenge identifier.
- Proposal summary, approach, timeline, and optional resources required.
- Decision action: accept or reject.

#### 3.2.4.3 Processing

- Only University and Industry users shall be allowed to submit proposals.
- A proposer shall have an organization profile.
- Proposals shall be associated with the proposer and challenge and start with Submitted status.
- A new proposal shall notify the challenge owner.
- Only the challenge owner or a moderator/staff administrator shall be able to decide on a proposal.
- On acceptance, the system shall create a project, associate it with the proposal and challenge, add the proposer and challenge owner as project members, set the proposal to Accepted, and set the challenge to In Progress.
- On rejection, the proposal shall be set to Rejected.
- Acceptance shall only be possible while the challenge is Approved.

#### 3.2.4.4 Outputs

- The proposer and challenge owner shall be able to view proposal details.
- The proposer shall receive an in-app notification when their proposal is accepted.
- An accepted proposal shall have a corresponding project page.

#### 3.2.4.5 Error Handling

- Citizens and users without an organization profile shall not be able to submit proposals.
- Proposals to challenges that are not Approved or In Progress shall not be accepted for submission.
- A user who is neither the challenge owner nor a moderator shall not decide a proposal.
- An acceptance attempt for a non-Approved challenge shall be rejected with feedback.

### 3.2.5 FR-05: Project Collaboration and Completion

**Priority:** High

#### 3.2.5.1 Introduction

The system shall provide project pages for accepted proposals. Project participants and the lead organization shall be able to follow progress, while the lead organization shall manage project milestones and lifecycle actions.

#### 3.2.5.2 Inputs

- Project membership request.
- Milestone title and optional due date.
- Milestone completion toggle.
- Project update text and optional attachment.
- Project lifecycle action: activate or complete.

#### 3.2.5.3 Processing

- The project shall be linked to its challenge, accepted proposal, and lead organization.
- Project members shall be stored as project participants.
- Authenticated users shall be able to join a project through its join action.
- The project lead or a staff administrator shall be able to add and update milestones.
- Project members and the lead shall be able to post project updates.
- The project lead or a staff administrator shall be able to activate or complete a project.
- Completing a project shall set its associated challenge to Solved.
- The project page shall display milestone completion progress.

#### 3.2.5.4 Outputs

- The project page shall display its status, lead organization, team, partners, milestones, progress, and updates.
- Project completion shall be reflected in the challenge status.

#### 3.2.5.5 Error Handling

- Users who are not project members or the lead shall not be allowed to post project updates.
- Users who are not the lead or a staff administrator shall not be allowed to manage milestones or complete a project.
- Invalid milestone and update input shall be rejected and shown to the user.

### 3.2.6 FR-06: Industry Partnership Requests

**Priority:** Medium

#### 3.2.6.1 Introduction

Industry organizations shall be able to offer resources or other support to a project by submitting a partnership request. The project lead shall be able to accept or decline that request.

#### 3.2.6.2 Inputs

- Project identifier.
- Partnership message.
- Optional description of resources offered.
- Lead decision: accept or decline.

#### 3.2.6.3 Processing

- A user shall have an Industry organization profile to submit a request.
- The system shall associate each request with a project and organization.
- The system shall prevent duplicate requests for the same project and organization.
- A new request shall notify the project lead.
- When the lead accepts a request, the organization shall be added to the project’s partners.

#### 3.2.6.4 Outputs

- The project lead shall be able to review requests.
- The requesting organization and project team shall be able to see accepted project partners.

#### 3.2.6.5 Error Handling

- Users without an Industry organization profile shall not be allowed to submit partnership requests.
- Duplicate requests shall not create duplicate records.
- Only the project lead or a staff administrator shall be able to accept or decline a request.

### 3.2.7 FR-07: Notifications and Dashboards

**Priority:** Medium

#### 3.2.7.1 Introduction

The system shall provide in-app notifications for selected events and display relevant information on role-based dashboards.

#### 3.2.7.2 Inputs

- Workflow events: challenge approval, new proposal, proposal acceptance, and new partnership request.
- Authenticated user requesting their dashboard or notification list.

#### 3.2.7.3 Processing

- The system shall create an in-app notification for the user associated with each supported event.
- The notification list shall show notifications for the current user and mark them read when viewed.
- The dashboard shall show role-specific information and aggregate challenge/project analytics.

#### 3.2.7.4 Outputs

- Users shall see their notifications and related links.
- Dashboards shall show applicable user items and counts, including category/status counts, top-supported challenges, projects, and partners.

#### 3.2.7.5 Error Handling

- An unauthenticated user shall not access a personal dashboard or notification list.
- A user shall not see another user’s notifications.

### 3.2.8 FR-08: JSON API

**Priority:** Medium

#### 3.2.8.1 Introduction

The system shall provide JSON API endpoints for challenges, proposals, and projects.

#### 3.2.8.2 Inputs

- HTTP requests using supported methods and valid serialized data.
- Authenticated session or HTTP Basic credentials for write operations.

#### 3.2.8.3 Processing

- Public read requests shall be available for the API resources.
- Challenge creation shall assign the authenticated user as creator and set the challenge to Pending.
- Proposal creation shall be limited to University or Industry users with an organization profile and an eligible challenge.
- Project creation shall require an accepted proposal and shall be limited to the proposal owner or a moderator.
- API updates and deletions shall enforce ownership or moderator checks as implemented by the endpoint.

#### 3.2.8.4 Outputs

- Successful requests shall return serialized JSON data and an appropriate HTTP status.
- Invalid or unauthorized requests shall return an API error response.

#### 3.2.8.5 Error Handling

- Unauthenticated write requests shall be rejected.
- Invalid data shall return validation errors.
- Unauthorized object modifications shall be rejected.
- API list visibility and proposal/project read permissions should be reviewed before production use.

## 3.5 Non-Functional Requirements

The measurable values below are **proposed acceptance targets**, not verified performance or production guarantees. They should be tested in the intended deployment environment.

### 3.5.1 Performance

- **NFR-PERF-01:** Under a test load of 50 concurrent users and a representative dataset of 10,000 challenges, 95% of ordinary page and API read requests should complete within 2 seconds, excluding external CDN and media download time.
- **NFR-PERF-02:** A challenge search/filter request under the same test conditions should return a response within 3 seconds for at least 95% of requests.
- **Verification:** Run a documented load test against the deployed configuration and report the dataset, environment, request mix, and results.

### 3.5.2 Reliability

- **NFR-REL-01:** For valid workflow actions, the application shall either complete the database operation or return an error without leaving partially saved workflow records.
- **NFR-REL-02:** The challenge-approval, proposal-acceptance, and project-completion workflows shall have automated tests covering their primary success paths and permission failures.
- **Verification:** Run the automated tests and review database behavior for failure cases.

### 3.5.3 Availability

- **NFR-AVAIL-01:** Once deployed with monitoring and an operational database, the service should target at least 99% monthly availability, excluding planned maintenance.
- **NFR-AVAIL-02:** The deployment shall provide a documented backup and recovery process for the production database.
- **Current status:** CivicBridge has not been deployed publicly; availability and recovery targets are not yet verified.

### 3.5.4 Security

- **NFR-SEC-01:** Production shall run with `DEBUG=False`, a unique secret key supplied through environment configuration, and an explicit production `ALLOWED_HOSTS` list.
- **NFR-SEC-02:** Production browser and API traffic shall use HTTPS.
- **NFR-SEC-03:** Every state-changing operation shall require authentication and enforce the appropriate role or ownership permission.
- **NFR-SEC-04:** CSRF protection shall remain enabled for browser form submissions.
- **NFR-SEC-05:** Uploaded files shall have validated type and size limits and shall be stored using persistent media storage in production.
- **NFR-SEC-06:** Public API access to proposal and project data shall be reviewed and restricted where data is not intended to be public.
- **Current status:** Local development settings are not production hardened. The project includes role checks and Django CSRF middleware, but security review and production configuration remain necessary.

### 3.5.5 Maintainability

- **NFR-MAINT-01:** Domain functionality shall remain separated into Django applications for accounts, challenges, collaboration, dashboards, and API.
- **NFR-MAINT-02:** Database schema changes shall be represented by Django migrations.
- **NFR-MAINT-03:** Changes to core workflows shall be covered by automated tests.
- **NFR-MAINT-04:** The project shall pass Django’s system check and migration consistency check before release.
- **Current status:** The project has app-level migrations and tests; additional tests and code review are recommended as functionality expands.

### 3.5.6 Portability

- **NFR-PORT-01:** The application shall run on Python 3.11 or later with a supported Django 5.x release, subject to dependency compatibility.
- **NFR-PORT-02:** A developer shall be able to install the project from `requirements.txt`, configure environment values, migrate the database, and start the application using the documented commands.
- **NFR-PORT-03:** The application shall support the default SQLite development database and configurable PostgreSQL deployment.
- **NFR-PORT-04:** Browser pages shall remain usable on common desktop and mobile viewport sizes.

## 3.7 Design Constraints

- The application shall use Django and Django templates.
- The user interface shall use Bootstrap 5 from a CDN and shall not require a separate frontend framework.
- The project shall use the custom `accounts.User` model, configured before initial migrations.
- SQLite shall remain the default local database; PostgreSQL configuration shall use environment settings.
- API endpoints shall use Django REST Framework.
- Uploaded media shall use Django’s configured media storage interface.
- The public registration form shall not allow users to self-assign the moderator role.
- The system shall use the role and workflow status values defined by the application models.

## 3.9 Other Requirements

- The `seed_demo_data` management command shall create repeatable sample users, categories, challenges, proposals, and a project for local demonstration.
- Demo credentials shall only be used in a local development environment and must be changed or removed before production.
- The Django admin shall provide challenge review actions and organization verification actions.
- The system shall include an installation and run guide in `README.md`.
- Before production deployment, the application shall use a persistent database and persistent storage for uploaded files.
- Challenge images, organization logos, and project attachments shall be handled as user uploads. A production file-size limit and upload-security policy should be defined before public deployment.

# 4. Analysis Models

## 4.1 Data Flow Diagrams (DFD)

The following diagrams describe the principal information flows. They are logical models of the CivicBridge workflows.

### 4.1.1 DFD Level 0 — Context Diagram

```text
+------------------+       challenge, comments, votes       +----------------------+
| Citizen          | --------------------------------------> |                      |
|                  | <-------------------------------------- |                      |
+------------------+    status, challenge, notifications     |                      |
                                                              |     CIVICBRIDGE      |
+------------------+       proposals, project activity        |                      |
| University User  | --------------------------------------> |                      |
|                  | <-------------------------------------- |                      |
+------------------+       decisions, project information     |                      |
                                                              |                      |
+------------------+       proposals, partnership offers      |                      |
| Industry User    | --------------------------------------> |                      |
|                  | <-------------------------------------- |                      |
+------------------+       project status, decisions          |                      |
                                                              |                      |
+------------------+       moderation, verification actions   |                      |
| Moderator        | --------------------------------------> |                      |
|                  | <-------------------------------------- |                      |
+------------------+       pending records, review outcomes   +----------------------+
```

**Narrative:** Citizens, university users, industry users, and moderators interact with CivicBridge through its web interface or API. CivicBridge stores the resulting user, challenge, proposal, project, partnership, and notification records and returns pages or API responses to the users.

### 4.1.2 DFD Level 1 — Core Challenge-to-Project Flow

```text
[Citizen]
    |
    | challenge submission
    v
(1.0 Submit Challenge) -------> || D1: Users and Profiles ||
    |
    | pending challenge
    v
|| D2: Challenges and Comments ||
    |
    | pending review
    v
[Moderator] ---> (2.0 Review Challenge)
                         |
             approve / reject
                         v
              || D2: Challenges ||
                         |
          approved challenge visible
                         v
                 [Public Users]
                         |
                         | proposal
                         v
              (3.0 Submit Proposal) <------ [University / Industry]
                         |
                         v
                 || D3: Proposals ||
                         |
                         | owner/moderator decision
                         v
               (4.0 Decide Proposal)
                         |
                   accepted proposal
                         v
                 (5.0 Create Project)
                         |
                         v
      || D4: Projects, Members, Milestones, Updates ||
                         ^
                         |
         partnership request / project activity
                         |
                [Industry / Project Team]
                         |
                         v
           (6.0 Complete Project)
                         |
                         v
             || D2: Challenge marked Solved ||
```

**Narrative:** A citizen submits a challenge, which is stored as Pending. A moderator reviews it and approves or rejects it. A university or industry user can submit a proposal to an approved challenge. The challenge owner or a moderator decides the proposal. Accepting a proposal creates a project and updates the challenge to In Progress. Project members can post updates; industry organizations can request partnerships; the project lead can manage project progress and mark the project complete. Completing the project marks its challenge Solved.

### 4.1.3 Data Stores

| Data store | Information stored |
|---|---|
| D1: Users and Profiles | Custom user accounts, roles, profile information, and organization records. |
| D2: Challenges and Comments | Challenge details, category, location, impact, status, upvotes, and threaded comments. |
| D3: Proposals | Proposal details, proposer, challenge association, and decision status. |
| D4: Projects and Activity | Projects, members, partner organizations, milestones, updates, and partnership requests. |
| D5: Notifications | User-targeted event messages, links, and read state. |

# 5. GitHub Link

**GitHub repository:** [Insert the CivicBridge repository URL]

The repository URL was not provided with the project materials. Insert the actual accessible GitHub URL before submitting the report.

# 6. Deployed Link

**Deployed application:** Not deployed publicly as of 30 November 2026.

**Local development address:** http://127.0.0.1:8000/

The local address is only available when the Django development server is running on the developer’s machine; it is not a public deployment URL. Add a public deployment URL here after deployment.
