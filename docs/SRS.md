# Software Requirements Specification - IRO (Issues Reporting Outlet)

CSC426 Weekend Dev - Weekend 3
By: Whitewolf

## 1. Introduction

IRO is a web app built to help report and manage issues between AAUA students and indigenes of the surrounding communities - Akungba, Iwaro, Etioro, and Ayegunle. Right now most of these disputes go unreported or get handled informally, which causes them to drag on or get worse. This system gives people a simple way to submit a report, follow up on it, and see when it's resolved.

The idea came out of a feasibility study for a firm looking to build this as a real product, but for this submission the focus is a working mini version that covers the core flow: report an issue, admin reviews it, issue gets resolved.

## 2. What the system does

There are 3 types of users:
- **Students** - can report issues involving indigenes, track their reports
- **Indigenes** - same thing but from their side (issues involving students/the school)
- **Admin** - reviews everything that comes in, verifies it, escalates if needed, and closes it out

Basic flow: user logs in -> submits a report (can choose to stay anonymous) -> admin sees it in a queue -> admin checks it out, sorts it into a category, and either resolves it or pushes it up to whoever needs to handle it -> user gets notified when there's an update on their report.

## 3. Functional Requirements

- Users can register/login (student, indigene, or admin account)
- Users can submit an issue report, with an option to attach a short description/photo
- Users can choose to report anonymously - if they do, their identity isn't tied to the report
- Users can check the status of a report they submitted (pending / reviewing / escalated / resolved)
- Admin can view all incoming reports
- Admin can verify and categorize a report
- Admin can escalate a report that needs outside intervention
- Admin can close/resolve a report
- Admin can manage accounts if needed
- System notifies the user when their report status changes

## 4. Non-functional requirements

- Should be usable by people who aren't very tech-savvy - some indigenes may not be used to web apps, so keep it simple
- Should work fine on low-end phones / slow internet since not everyone has great connectivity
- Passwords must be hashed, not stored as plain text
- Anonymous reports genuinely shouldn't store who sent them
- Should load fast enough that people don't give up on submitting (aim under a few seconds)
- Code should be organized well enough that more features can be added later without breaking things
- Currently using SQLite but structured so it can move to something like PostgreSQL later if this actually scales

## 5. How the parts talk to each other

Frontend (plain HTML/CSS/JS) sends requests to the FastAPI backend for things like login, submitting a report, or checking status. The backend talks to an SQLite database to store/retrieve users and reports. When an admin changes a report's status, the backend handles sending that update back to the user. Admin actions go through the same backend but with extra permission checks since they can see/do more than a regular user.

Diagrams for how users interact with the system are in `docs/usecase.png`. The root-cause breakdown of why this problem exists in the first place is in `docs/ishikawa.png`, done with Ishikawa/fishbone analysis - that's what shaped a lot of these requirements (e.g. the accessibility one came directly from the "limited smartphone access" cause under Technology).

## 6. Other docs in this repo

- `docs/questionnaire.md` - link to the Google Form sent out to gather info from students/indigenes
- `docs/ishikawa.png` - fishbone diagram
- `docs/usecase.png` - use case diagram
