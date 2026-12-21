# Job Match Assistant

A personal assistant that finds new job and thesis postings, compares each one with my CV using AI, and tells me which ones are worth my time and why.

**Status: in development.** Sections marked (planned) are not built yet.

## The problem

Looking for a Masterarbeit, a working student job or an internship in a region means doing the same work every day:

- **Postings are spread over many places.** Job boards, company career pages, university boards. Nobody shows everything in one list.
- **Most results do not fit.** A search for "Werkstudent Informatik" returns roles that need a different language level, a different start date, the wrong field, or are far away. Every posting has to be read to find out.
- **Timing matters and is hard to follow.** New postings appear at any hour. Checking by hand once a day is slow, and checking all day is a waste of time.
- **Existing alerts are generic.** A job board can filter by title and place. It cannot read my full CV and tell me that a role needs German at C1 while I have B2, or that the start date is a year too early.
- **There is no memory.** After a few weeks I no longer know which postings I saw, applied to, or rejected.

## What this project does about it

1. **Collects** new postings from public sources on a schedule.
2. **Removes duplicates**, so the same job from two sites is one entry (planned).
3. **Scores** each new posting against my CV and my own rules, with the reasons, the missing skills and the language requirement (planned).
4. **Notifies** me by email: an instant alert for strong matches and a daily summary for the rest (planned).
5. **Tracks** each posting through simple stages: new, interested, applied, rejected (planned).
6. **Drafts** a first version of a cover letter that I then edit myself (planned).

## What it does not do

- It does not apply to jobs for me. I always decide and send applications myself.
- It does not see everything. It only reads sources that allow it. Roles that exist only on a company's own site, are filled through contacts, or are never advertised will not appear. I plan to measure how much of the market it covers and report that number here (planned).
- The AI can be wrong. Every score is shown with its reasons, and no posting is hidden because of a low score. I plan to compare the scores with my own ratings and publish the result (planned).

## Principles

- **My CV is personal data.** It is never stored in this repository. It will live in a private, encrypted storage in my own AWS account, and it will not appear in logs.
- **Single user, built securely.** Login, private storage and least-privilege permissions are part of the design, not a later add-on.
- **Everything as code.** Infrastructure is defined with Terraform. Changes go through pull requests with automatic checks.
- **Cost stays small.** A monthly budget alert is already in place.

## Planned architecture

A scheduled function fetches new postings, a database remembers what was seen, an AI model scores each new posting once, and a small web app shows the results. Details and a diagram will be added when the first parts are built.

## Roadmap

- [x] Repository, CI with secret scanning, protected main branch
- [x] Infrastructure as code with a monthly budget alert
- [ ] First source: fetch and store postings
- [ ] Duplicate detection
- [ ] AI scoring with tests
- [ ] Email alerts and daily summary
- [ ] Login and web app
- [ ] Automatic deployment from GitHub
- [ ] Evaluation: coverage and scoring accuracy