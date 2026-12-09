# Product backlog (copy these into Jira)
Points use the Fibonacci scale. Priority: M = Must (MVP), S = Stretch.

## Epic 1 - Report a problem
| ID | Story | Pts | P |
|---|---|---|---|
| US-01 | As a reporter, I want to log in so that I can use my own ticket list. | 2 | M |
| US-02 | As a reporter, I want to report a problem with title, category and location so that maintenance knows what to fix. | 3 | M |
| US-03 | As a reporter, I want clear error messages for invalid reports so that I can correct them. | 2 | M |
| US-04 | As a reporter, I want to see only my own tickets so that my list stays relevant. | 2 | M |

## Epic 2 - Track status
| ID | Story | Pts | P |
|---|---|---|---|
| US-05 | As a reporter, I want to open a ticket and see its status so that I know progress. | 3 | M |
| US-06 | As a reporter, I want to see who is assigned so that I know who is fixing it. | 2 | M |
| US-07 | As a reporter, I want my tickets protected from other reporters so that my reports stay private. | 2 | M |
| US-08 | As a reporter, I want to filter my tickets by status so that I find open ones fast. | 3 | S |

## Epic 3 - Assign technicians
| ID | Story | Pts | P |
|---|---|---|---|
| US-09 | As an admin, I want to see all tickets so that I can manage the workload. | 2 | M |
| US-10 | As an admin, I want to assign an Open ticket to a technician so that someone owns it. | 3 | M |
| US-11 | As an admin, I want assignment blocked for non-open tickets so that a ticket never has two owners. | 3 | M |
| US-12 | As an admin, I want to assign only to technicians so that data stays correct. | 2 | M |

## Epic 4 - Fix and close
| ID | Story | Pts | P |
|---|---|---|---|
| US-13 | As a technician, I want to see my assigned tickets so that I know my work. | 2 | M |
| US-14 | As a technician, I want to move my ticket one step forward so that status is accurate. | 3 | M |
| US-15 | As a technician, I want skipping steps blocked so that status is trustworthy. | 3 | M |
| US-16 | As a technician, I want other technicians blocked from changing my ticket so that ownership is respected. | 2 | M |

## Acceptance criteria (Given-When-Then) - examples to copy for every story
- **US-02** Given I am logged in as a reporter, When I submit title "Broken light", category "Electrical" and location "Hall B", Then I see "Ticket created." and the ticket appears in my list.
- **US-03** Given I am a reporter, When I submit the title "Hi", Then I see "Title must be at least 5 characters." and no ticket is saved.
- **US-10** Given an Open ticket and I am the admin, When I assign it to tech_ali, Then its status is Assigned and its technician is tech_ali.
- **US-11** Given a ticket already Assigned, When the admin assigns it again, Then I see "Only Open tickets can be assigned" and the technician does not change.
- **US-14** Given a ticket Assigned to tech_ali, When tech_ali moves it to In Progress, Then its status is In Progress.
- **US-15** Given a ticket Assigned to tech_ali, When tech_ali moves it to Resolved, Then I see "Status cannot jump from Assigned to Resolved." and the status stays Assigned.
- **US-16** Given a ticket assigned to tech_ali, When tech_mona changes the status, Then I see "Only the assigned technician can change the status."
- **Others:** write 1-2 Given-When-Then lines each in Jira (the 8 stories above map to features/ scenarios).
