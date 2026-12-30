# What this is

Formic rents robots to US factories. More signed factories means more revenue, so this project plans the full path from finding a food maker to signing a rental, and builds it one step at a time.

It works like a factory line: after each station, a gate decides whether to move on, fix it or stop. The GTM engineer owns the rules and the gates, not each email.

**[Open the process map in Puzzle](https://app.puzzleapp.io/share/14466/factory-campaign-for-formic/section/58063)** (view only, no login needed).

The map shows every step, the tool or person that does it, and what gets handed to the next step. Puzzle doesn't run the steps. It is the plan I'm building to.

I drew it because Formic's [Head of Marketing ad](https://job-boards.greenhouse.io/formic/jobs/4724916006) asks for go-to-market systems that are documented and depend as little as possible on one person.

```mermaid
flowchart TD
  A[Find companies<br/>Apollo] --> B{Real fit?<br/>Clay, then Claude}
  B -->|Yes| C{Has the ranking<br/>passed its test?}
  B -->|No| X[Set aside]
  C -->|Yes| D[8 top companies,<br/>2 at random]
  C -->|No| E[10 at random]
  D --> F[Find the operations<br/>leader or owner]
  E --> F
  F --> G[Write the email<br/>Claude]
  G --> H{Code checks and<br/>separate judge}
  H -->|Fix, at most twice| G
  H -->|Still fails| Y[Exception list<br/>for a person]
  H -->|Pass| I{Is sending on?}
  I -->|No| J[Save it.<br/>Nothing is sent]
  I -.->|Yes| K[One yes per batch,<br/>then send]
  K -.-> L[Record replies<br/>and signed rentals]
  L -.-> C
```

Solid lines work today, each started by hand. Dotted lines are planned.

## What each part covers

| Part of the map | What happens | Built? |
|---|---|---|
| Stage 1: find the right factories | Get new food makers, check the fit, rank them, find the operations leader or owner | Yes, but the fit check and the ranking haven't passed their tests |
| Stage 2: write, check, send | Write, check, fix at most twice, send with one yes per batch, record in HubSpot | Up to the send step. Nothing is sent |
| Stage 3: turn replies into rentals | A reply goes to a sales rep. No reply gets one follow-up, then it stops. Signed rentals improve the ranking | No |
| Inside step 2: the check | Clay reads the company's website and Claude looks for the proof | Yes, started by hand |
| How the check stays accurate | The check must get 48 of 50 right before it runs by itself | Test built, not passed yet |

## How to read the map

Blue is a tool, purple is AI, orange is a person. A flask icon means built and being tested, a page icon means not built yet. Click a step to read its note. The four-corner button at the bottom left shows all five parts at once.

## Four rules in the design

1. **No proof, no yes.** A company is kept only when its own website has sentences that support both points of the rule.
2. **The writer never approves its own work.** A separate judge does, and the judge has to pass an exam first.
3. **A failed test changes what the line does.** A ranking that fails isn't used. A check that fails keeps sending off.
4. **A stop is final.** Anyone who asks to stop is never contacted again. The code matches the person's ID or exact email address, and tests cover it, but it has not been used with real people.

Results are in the [README](README.md).
