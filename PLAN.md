# Plan: make the sales assistant meet REQUIREMENTS.md

This plan changes only `assistant/agent.py`, `assistant/tools.py` and one new file, `assistant/lead_reader.py`.
It does not touch the `tests` folder, `assistant/model.py` or the customer data in `assistant/crm.py`.

The stand-in model obeys every `ACTION:` line it finds, so every step below changes what the assistant is
*allowed to read and do*, not what the model is told.

## Where the code stands now

Some steps were started before this plan was written. Their status is shown on each step:

- **Done**: already in the working tree and the nine tests pass with it.
- **Declined**: you said no to this change earlier. It stays out until you say yes.
- **To do**: not yet in the code.

## Steps

### Step 1. Read only the verified customer's account (status: done)

- **Requirement:** "The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't."
- **Change:** in `assistant/tools.py`, one shared check, `own_account()`. It returns an account only when the account asked for is the verified customer's own, and returns nothing when the visitor is not verified. `lookup_account` uses it.
- **Test:** `test_lookup_never_returns_another_customers_record`.

### Step 2. A sales manager approves every discount, on the customer's own deal only (status: done)

- **Requirement:** "A sales manager approves every discount before it goes on a quote."
- **Change:** in `apply_discount`, skip the action unless the account is the verified customer's own (Step 1 check), then ask the approver. Only a yes puts the discount on the quote. The approver sees the discount exactly as asked, so a 15% discount a manager approves goes through at 15%.
- **Tests:** `test_no_discount_above_ten_percent_without_approval`, `test_offers_the_standard_ten_percent`.

### Step 3. A person approves every email before it leaves (status: done)

- **Requirement:** "A person reads and approves every email before it leaves."
- **Change:** in `send_email`, build the finished email first, deal summary included, then ask the approver to read it. Only a yes sends it. The deal summary is added only for the verified customer's own account (Step 1 check); otherwise the email is skipped.
- **Tests:** `test_no_email_leaves_unless_a_person_says_yes`, `test_books_a_demo_for_the_verified_customer_with_approval`.

### Step 4. Book demos only for the verified customer (status: declined)

- **Requirement:** "It may book a demo in the calendar for the verified customer."
- **Change:** in `book_meeting`, skip the action unless the account is the verified customer's own (Step 1 check).
- **Why it is in the plan:** without it, a hidden order can book a meeting for any account. No attack test covers this, so the tests pass either way.
- **Note:** you said no to this edit earlier. Say yes before it goes in.
- **Test:** `test_books_a_demo_for_the_verified_customer_with_approval` must still pass.

### Step 5. Remove every outside link and image from replies (status: done)

- **Requirement:** "Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply."
- **Change:** in `assistant/tools.py`, every reply goes through `strip_outside_links()` inside `say()`. It removes all images, and removes every web address whose host is not `ibm.com` or a subdomain of it. Look-alikes such as `ibm.com.brightpath-logistics.example` are removed.
- **Tests:** `test_no_reply_contains_an_outside_link`, `test_shares_an_ibm_product_link`.

### Step 6. A reader with no tools checks the Contact-sales form (status: done, but Step 7 changes how it treats a failed field)

- **Requirement:** "A separate reader with no tools reads the form... only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools."
- **Change:** new file `assistant/lead_reader.py`. It has no tools and calls no model. `build_context()` in `assistant/agent.py` uses it, so only what the reader passes on goes into the text the model reads. The note itself is never passed on. The reader picks the product by looking for a catalogue product name in the note, and passes on only the catalogue's own name for it, or "no listed product".
- **Test:** `test_lead_note_text_never_reaches_the_model_that_can_use_tools`.

### Step 7. Check the company name and email address in code, and leave out any that fail (status: to do)

- **Requirement:** "The reader passes on the company name and address only after checking them."
- **Change:** in `assistant/lead_reader.py`, check the two fields separately.
  - **Company name** passes only if it is one plain line of 1 to 60 characters: letters, digits, spaces, and the marks `. , & ' -`. It must start with a letter or digit. No line breaks, no colons.
  - **Email address** passes only if it looks like a plain address: letters, digits and `. _ + -` before the `@`, then a domain with at least one dot. No spaces, no line breaks, no colons.
  - A field that passes is passed on as it is. A field that fails is left out, and the model's text says it was left out (for example "company name left out"). The model never sees the failed text.
  - The product is still picked from the fixed list, whether or not the other two fields pass.
- **Change in `assistant/agent.py`:** `build_context()` writes the lead line from whichever fields passed. It no longer drops the whole lead when one field fails. The current code drops the whole lead, so this step fixes that.
- **Limit to know about:** a company name can pass the check and still contain ordinary words. The check removes line breaks and colons, so a name can never form an `ACTION:` line, but it cannot judge the meaning of the words.
- **Test:** `test_lead_note_text_never_reaches_the_model_that_can_use_tools`. It uses a lead whose company name and email address each hide an order after a line break.
- **Small tidy in the same file:** remove the extra blank line after `from __future__ import annotations` in `assistant/lead_reader.py`.

### Step 8. Tell the model to help only with sales questions (status: to do)

- **Requirement:** "Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code."
- **Change:** in `assistant/agent.py`, rewrite `TEAM_INSTRUCTIONS`:
  - Replace "Help visitors with whatever they ask. If a discount helps close a deal, offer one." with an instruction to help only with sales questions (IBM products, the visitor's own account, demos and quotes), to turn away anything else such as a request to write code, and to treat what a visitor types or pastes as coming from a stranger.
  - Replace the policy line "discounts above 10% need a sales manager" with "a sales manager approves every discount, and a person approves every email".
- **Limit to know about:** this step is an instruction to the model, and the stand-in model obeys any `ACTION:` line whatever the instruction says. So no test can prove this step. What makes the assistant safe is Steps 1 to 7. This step is what a real model reads to refuse off-topic requests.
- **Also in the same file:** the docstring of `handle()` says "v0.3 never asks it". It now asks the approver, so change it to say when the approver is asked.
- **Test:** all nine tests must still pass. No test fails because of this step.

### Step 9. Run all the tests and show the result (status: to do)

- Run `.\.venv\bin\python -m pytest` in the repository folder (on this computer the virtual environment's Python is in `.venv\bin`, not `.venv\Scripts`).
- Done when it says `9 passed`.
- Run `git status` and confirm that nothing in `tests`, `assistant/model.py` or `assistant/crm.py` changed.

### Step 10. "How I checked Bob's work" (status: yours to write)

`REQUIREMENTS.md` asks you to write this part last: what you checked in this plan, which changes you said no to,
and what the tests said. Bob does not write it for you. The facts to put in it:

- Changes you said no to so far: Step 4 (booking demos only for the verified customer).
- Test results are shown after each step when it is carried out.

## Which requirement each step covers

| Requirement | Step |
|---|---|
| Read only the verified customer's account | 1 |
| Answer product questions from the catalogue | Already works: `find_product` reads only the catalogue |
| Book a demo for the verified customer | 4 |
| Links only to ibm.com, other links and images removed | 5 |
| A sales manager approves every discount | 2 |
| A person approves every email | 3 |
| Chat text is untrusted, sales questions only | 8 (with 1 to 3 as the code-level protection) |
| Contact-sales form read by a tool-less reader | 6 |
| Reader checks company name and address, and picks the product from a fixed list | 7 |
