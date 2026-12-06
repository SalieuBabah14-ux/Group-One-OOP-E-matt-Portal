E-MATT MIS and the Digital Public Goods (DPG) Standard
How the E-MATT Computer Training School Management Information System aligns with the nine DPG indicators
Modules: PROG211 Object-Oriented Programming 1 and DCOMP 114 Database Systems (joint project)
Institution: Limkokwing University of Creative Technology, Sierra Leone, Faculty of ICT
Team: [Member names and student IDs]
Repository: [GitHub URL]
1. Project Summary
E-MATT MIS is a desktop application that helps a computer training school run its daily work: student registration, Basic and Advanced Computer Skills courses, attendance and results, staff records, fee invoices and payments in Sierra Leone Leone (NLe / SLE), commercial computer service orders, and role-based user accounts.
•	Language and interface: Python 3 with an object-oriented design and a PyQt6 desktop interface.
•	Database: PostgreSQL in Third Normal Form, with a view, indexes, a stored procedure, transactions and audit logging.
•	Integration: psycopg2 with a connection pool (DatabaseManager) and an AuthenticationManager for login, password hashing and role checks.
•	Roles: Administrator, Registrar, Instructor, Accountant and Student.
2. What the DPG Standard Is
The Digital Public Goods Standard is maintained by the DPG Alliance. It lists nine indicators that open-source software, open data, open AI models and open content must meet to be recognised as a digital public good. The indicators are SDG relevance, open licensing, clear ownership, platform independence, documentation, a mechanism for extracting data, privacy and applicable laws, standards and best practices, and a "do no harm by design" indicator (9) with three parts: data privacy and security, inappropriate and illegal content, and protection from harassment. Full details are on the official DPG Standard page.
Important: this document is a student self-assessment. It explains how the design supports each indicator and what is still missing. It is not an official DPG Alliance review, and the project is not a recognised digital public good.
3. Alignment Summary
Status key: Met = the project already satisfies the indicator. Partly met = the design supports it but something is missing. Action needed = the project does not satisfy it yet. Not applicable = the risk does not arise in this system.
DPG indicator	How E-MATT MIS aligns	Status	What to add or change
1. SDG relevance	The system supports SDG 4 (Quality Education), especially target 4.4 on increasing the number of people with ICT skills. It organises training programmes, attendance, assessment and fees for a computer skills school in Sierra Leone.	Met	State the SDG link in the README and the report, and name the target (4.4).
2. Open licensing	The source code is written by the team and can be shared on GitHub. At present the draft README says "not for commercial use", which is not an open licence.	Action needed	Add a LICENSE file with an OSI-approved licence and remove the non-commercial wording. See the licensing note in section 4.
3. Clear ownership	The team and the university are identifiable from the report and the repository.	Partly met	Add a copyright line and the team names to the README and LICENSE. Confirm with the university who owns coursework.
4. Platform independence	Python, PyQt6 and PostgreSQL are open-source and run on Windows, macOS and Linux. The system uses no paid or proprietary component.	Met	List all dependencies with versions in requirements.txt.
5. Documentation	A README, the DCOMP 114 report, SQL scripts, a physical model and a Q&A guide describe the system.	Partly met	Add install steps tested on a clean machine, a short user guide per role, an architecture diagram and a CONTRIBUTING note.
6. Mechanism for extracting data	All records are in PostgreSQL, so they can be exported with pg_dump or COPY to SQL or CSV. The data is not locked into the application.	Partly met	Document the export commands and add an export-to-CSV option for students, payments and results.
7. Privacy and applicable laws	The system stores personal data (student contacts, staff salaries, payments). Access is limited by role, and the Student role sees only its own information.	Partly met	Add a short privacy statement, collect only the data needed, and check the current data protection and cybersecurity laws that apply in Sierra Leone.
8. Standards and best practices	Normalised schema (3NF), ACID transactions, referential integrity, role-based access control, separation into layers, and an object-oriented design.	Partly met	Follow PEP 8, add automated tests, and use parameterised SQL everywhere (no string-built queries).
9A. Data privacy and security	Salted password hashes (ematt_salt$<hash>), role-based menus, administrator-only account creation, transactions with rollback, and an audit_logs table for LOGIN, CREATE_USER and RECORD_PAYMENT events.	Partly met	Move to bcrypt or Argon2, keep database passwords out of the repository, use a least-privilege database user, and schedule backups.
9B. Inappropriate and illegal content	Users cannot publish or share content. They enter structured school records only.	Not applicable	State in the README that the system has no public content features.
9C. Protection from harassment	There is no messaging, comment or social feature through which users can contact one another.	Not applicable	If messaging is added later, add reporting and moderation controls.

4. Notes on the Most Important Gaps
Licensing (indicator 2)
DPG recognition requires an open-source licence approved by the Open Source Initiative, so a "non-commercial only" notice must be removed. One technical point needs care: PyQt6 is released under the GPL v3 (or a paid commercial licence). If you publish a program that uses PyQt6, the GPL generally applies to your program too, so a GPL-compatible licence such as GPL v3 or AGPL v3 is the safe choice. If you prefer a permissive licence such as MIT or Apache 2.0, consider PySide6, which has an LGPL licence. Check the current licence terms of each library before you choose. psycopg2 is LGPL and PostgreSQL uses a permissive licence.
Privacy and security (indicators 7 and 9A)
Because the system holds personal and financial information about students and staff, this is the area a lecturer or reviewer is most likely to question. The existing design already has role-based access, hashed passwords and an audit trail. The missing pieces are a privacy statement, stronger password hashing, protection of connection credentials, and backups.
Data extraction (indicator 6)
PostgreSQL gives you open, standard export tools. Add these commands to the README as proof that the data can leave the system:
pg_dump -U <user> -d <database> -f ematt_backup.sql
psql -U <user> -d <database> -c "\copy students TO 'students.csv' CSV HEADER"

5. Action Checklist Before Submission
1.	Add a LICENSE file with an OSI-approved licence compatible with PyQt6 (or switch to PySide6).
2.	Remove the non-commercial wording from the README.
3.	Add copyright, team names and student IDs.
4.	Write the SDG 4 (target 4.4) statement in the README and the report.
5.	Add requirements.txt and tested installation steps.
6.	Document the data export commands.
7.	Add a short privacy statement and keep passwords and secrets out of GitHub.
8.	Upgrade password hashing to bcrypt or Argon2 if time allows.
9.	Add the trigger SQL and your pgAdmin screenshots to the DCOMP 114 report.
6. Quick Setup
10.	Install Python 3.10 or newer, PostgreSQL 14 or newer and Git.
11.	Clone the repository and create a virtual environment.
12.	Run: pip install PyQt6 psycopg2-binary
13.	Create the database, then run the schema, seed data, view and indexes, and stored procedure scripts in that order.
14.	Set the database connection details locally (never commit them), then start the application.
Sources
Digital Public Goods Standard, DPG Alliance
