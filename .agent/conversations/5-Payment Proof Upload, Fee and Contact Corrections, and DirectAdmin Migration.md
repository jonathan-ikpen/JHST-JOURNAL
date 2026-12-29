# Chat Conversation

Note: _This is a summary of the chat conversation and the technical actions taken on 29 December 2026 to apply the team's website corrections, build the proof of payment upload, fix CMS text rendering, and deploy to the new DirectAdmin server._

## Quick Reference for Next Time

- **Hosting:** Go54 moved the site from cPanel to HostAfrica DirectAdmin: https://da48.host-ww.net:2222, username `jhstorg`. `jhst.org` points to the same server.
- **SSH:** support gave port 8408, but it still timed out at the end of this conversation. The issue was escalated to Go54 Tier 2 (support@go54.com). The key `jhst_cpanel_deploy` is already authorized in DirectAdmin.
- **Deploying for now:** push to GitHub `main`, then paste the command below into the DirectAdmin Terminal. The leading and trailing `x` absorb stray paste characters, so "x: command not found" is expected.
- **Paths:** project `~/jhst-journal`, Python `~/virtualenv/jhst-journal/3.12/bin/python`, database backups in `~/backups/`. There is no `workon` on the server.
- **Local environment:** `workon jhst-journal`.
- **Never run `populate_pages` on the server.** It overwrites CMS edits. Correct live content with a data migration that replaces only the known old values.

```bash
x; cd ~/jhst-journal && cp -p db.sqlite3 ~/backups/db-before-CHANGE-NAME.sqlite3 && git pull --ff-only origin main && ~/virtualenv/jhst-journal/3.12/bin/python manage.py migrate && ~/virtualenv/jhst-journal/3.12/bin/python manage.py check && touch tmp/restart.txt && echo DEPLOYED; x
```

### User Input

lets continue our conversations and updates on this project. so take into context all we have done here so far first @.agent/

### Planner Response

Read the four conversations, Crossref emails, deploy guide, grammar/similarity workflow and core code. Local `main` matched GitHub. The test suite had 4 failures that predate this conversation: two progress bar width expectations, one test user without a verified email, and the home page test, which needs a local `collectstatic`. Also noted that a DOI deposit accepted by Crossref but rejected later stays "pending" and is never resubmitted. Some housekeeping suggestions were deferred by the user.

### User Input

the team sent this: [change the publication fee from N30,000 to N50,000, add the account details and a way to upload proof of payment; remove the announcement welcoming Dr A. Johnson and Prof Okafor; correct Prof Falode's name; correct the contact details]

### Planner Response

- **Fees:** N50,000 on the Publication Fees and Author Guidelines pages, with the PTI RESEARCH GRANT account and payment confirmation contacts as new CMS fields.
- **Proof of payment:** authors of accepted, unpaid manuscripts upload a PDF, JPG or PNG up to 5 MB. Files go to `private_media/` (outside public media, git-ignored) and are served only to the author, editors and superadmins. Editors get a notification and email, and the CMS payment confirmation address is emailed too. Editors then click Mark as Paid.
- **Contact page:** Dr. Fredrick B. Owoyemi, both PTI emails and +2348033534864.
- **Names:** "Folade" corrected to "Falode". The placeholder announcement was hidden, not deleted, and hidden announcements can no longer be opened by direct link.
- **Migrations:** journal 0023 and 0024, pages 0017 and 0018. Added `PaymentProofTests`.

### User Input

go54 changed their cpanel kinda [DirectAdmin screenshots] ... support says: use SSH port 8408 ... ssh has been re-enabled, try again

### Planner Response

Confirmed the key matched and was authorized, but ports 22 and 8408 both timed out, while port 8408 worked to a neutral test server. Drafted the replies to support and the Tier 2 email. Used the DirectAdmin Terminal for deployment instead. Also found the local virtualenv was missing `requests` (already in requirements.txt) and installed it.

### User Input

okay push

### Planner Response

Pushed `b471033`. The user deployed it through the Terminal: four migrations OK, then DEPLOYED. The host briefly showed a security check page to automated requests, so the user confirmed the public pages in the browser.

### User Input

why is the <p> tags showing in the website home (i think those places were edited via the cms)

### Planner Response

The CMS editor saves HTML, but the home page template escaped it. Rendered the mission, Editor-in-Chief, organogram and JHST Journals text as HTML and added `RichTextRenderingTests`. Pushed `aa9d7a7`, deployed, and verified on the live home page.

### User Input

change it to $40 [the international fee, which was $20 on one page and $100 on another]

### Planner Response

Set $40 on both pages with migration pages 0019. Pushed `73d36d4`, deployed, and verified both live pages.

### User Input

hope the cms still works and that the account number and amounts can be changed via the cms? ... oh we cant change the upload instructions via the cms?

### Planner Response

Tested the admin forms locally: amounts, bank details and contacts save and show on the public pages. The fee is also written as a sentence in Author Guidelines Page, so both places need updating when it changes. The upload instructions were hardcoded, so they became CMS fields under Publication Fees Page, Proof of Payment Instructions (migrations pages 0020 and 0021).

### User Input

okay push and also add this new conversation history to our @.agent/conversations/ folder

### Planner Response

Pushed the CMS instructions change as `84a920c` and exported this conversation. The export itself was pushed as `f824d83`.

### User Input

[pasted the Terminal output of the deployment]

### Planner Response

Migrations pages 0020 and 0021 ran OK and the deployment finished with DEPLOYED. Verified on the live Publication Fees page: the instructions now load from the CMS, and the N50,000 and $40 fees, account number and confirmation phone number still show correctly. All code from this conversation is on both GitHub and the live site. Suggested fixing the DOI retry gap next, before papers from the current call (closing 31 January 2027) are published.

### User Input

update the conversation history

### Planner Response

Updated this file with the final deployment and the current open items.

### User Input

tell me what you intend to do about the retry gap - i still dont understand ... yes go ahead

### Planner Response

Explained it: Crossref answering "received" is not approval. It processes the file later and may reject it, which the site never found out. That is how article 5's missing ISSN went unnoticed. Built:

- `get_deposit_result` reads Crossref's submission log (`/servlet/submissionDownload`, username as `email/role`), looked up by file name. Each upload is now named after its own batch ID. Unclear replies count as "unknown" and leave the article pending.
- New status `rejected` and field `crossref_message`. Editors are told once, by notification and email. `failed` now means only that the upload failed, and it is retried by the 30-minute cron job.
- Fixed the job resending an article that Crossref had already received.
- The lookup URL contains the password, so its exceptions are never logged.

### User Input

only people with admin access? editors cant? ... can the admin or editor fix that reason on the dashboard before clicking on the resubmit button?

### Planner Response

- **Resubmit to Crossref:** for editors on the manuscript's dashboard page, and for superadmins on the Article page and list in the admin. Only for rejected or failed DOIs.
- **Fix DOI details:** editors can correct the title, main author's name, affiliation and ORCID, co-authors, their affiliations and page numbers, then save and resubmit. Changes are recorded in the admin History. The ISSN, volume, issue and publication date stay in the admin because they affect other articles.
- **ORCID:** format and checksum are validated (`journal/orcid.py`), pasted orcid.org links are accepted, superadmins can edit it, and an invalid one is left out of the deposit.

Migrations journal 0025 and 0026. Pushed `d36ee8a`, deployed, and the main pages load normally. A read-only lookup of article 5's submission by batch ID, using the real account, returned "Success / Successfully added" in the layout the code expects.

### User Input

yes [add the DOI work to this file and push it]

### Planner Response

Updated this file.

## Still Open

1. Go54 Tier 2 reply about SSH.
2. How international authors should pay the $40 (dollar account and SWIFT code).
3. Whether `eic@jhst.org` on the Editorial Team page should change.
4. Whether to remove the October 2024 maintenance notice and the call for papers with a March 2025 deadline.
5. Whether to add +2348035502953, shown on the call for papers flyer, to the Contact page.
6. Confirm the Crossref lookup by file name with the first real paper published. If its DOI is still pending after a few hours, switch `get_deposit_result` to `doi_batch_id`, which is known to work.
7. The 4 older test failures.
8. The grammar and similarity checker, not started.
